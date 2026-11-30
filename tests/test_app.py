import csv
import io
import json
from pathlib import Path
from unittest.mock import patch

import streamlit as st
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app.py"


def button(at, label):
    if not any(item.label == label for item in at.button):
        target = ('Body Pose Quality' if 'Body Pose' in label else 'Contextual Quality' if 'contextual' in label else
                  'Tracking Quality' if 'XY' in label else 'Data Integrity' if 'quality inspection' in label else 'Data Explorer')
        view(at,target)
    return next(item for item in at.button if item.label == label)


def metric(at, label):
    if not any(item.label == label for item in at.metric):
        target = ('Body Pose Quality' if label.startswith('Body Pose') else 'Contextual Quality' if label.startswith(('Contextual','Dynamic','Phase')) else
                  'Tracking Quality' if label.startswith('Tracking') else 'Data Explorer' if label=='Records' else 'Data Integrity')
        view(at,target)
    return next(item for item in at.metric if item.label == label).value


def view(at, name):
    from defensive_intelligence.app_ui import MAIN_VIEWS, QUALITY_VIEWS
    main = MAIN_VIEWS[0] if name in QUALITY_VIEWS else MAIN_VIEWS[1]
    if at.segmented_control(key='main_view').value != main:
        at.segmented_control(key='main_view').set_value(main).run()
    key = 'quality_view' if name in QUALITY_VIEWS else 'explorer_view'
    if at.segmented_control(key=key).value != name:
        at.segmented_control(key=key).set_value(name).run()
    assert not at.exception
    return at


def test_ui_preview_full_quality_exports_and_cwd(catalog_fixture, tmp_path, monkeypatch):
    other = tmp_path / "other working directory"
    other.mkdir()
    monkeypatch.chdir(other)
    monkeypatch.setenv("DI_ELIGIBILITY_FILE", "config/eligibility.json")
    with patch("streamlit.download_button", wraps=st.download_button) as exports:
        at = AppTest.from_file(str(APP), default_timeout=15).run()
        at.selectbox(key="selected_match_id").set_value("11").run()
        assert not at.exception and not at.error
        assert not at.warning
        assert at.segmented_control(key='main_view').value == 'Data Quality Inspector'
        catalog = next(d.value for d in at.dataframe if "Eligibility" in d.value and "Fecha" in d.value)
        assert set(catalog["Eligibility"]) == {"Unverified"}
        assert catalog.loc[catalog["ID"] == "22", "Metadata anomaly"].item() == "not_started_with_data"
        view(at,'Data Explorer')
        at.selectbox[1].set_value("phases").run()
        button(at, "Inspect selected file").click().run()
        assert metric(at, "Records") == "Not counted (preview)"
        assert at.session_state["profile"][3]["preview"] and len(at.session_state["profile"][3]["preview"]) == 10
        button(at, "Run quality inspection").click().run()
        assert metric(at, "Verified records") == "12"
        assert metric(at, "Quality status") == "PASS"
        latest = {call.args[0]: call for call in exports.call_args_list}
        report = json.loads(latest["Export quality (JSON)"].args[1])
        rows = list(csv.DictReader(io.StringIO(latest["Export quality (CSV)"].args[1].decode("utf-8-sig"))))
        assert report["records"] == 12 and report["count_exact"]
        assert len(rows) == len(report["checks"])
        assert len(list(csv.DictReader(io.StringIO(latest["Export preview (CSV)"].args[1].decode("utf-8-sig"))))) == 10
        assert not at.exception and not at.error


def test_ui_missing_file_and_full_download_guard(catalog_fixture):
    at = AppTest.from_file(str(APP), default_timeout=15).run()
    at.selectbox(key="selected_match_id").set_value("11").run()
    for kind, label in [("tracking", "XY tracking"), ("pose", "Body Pose (full)")]:
        view(at,'Data Explorer')
        at.selectbox[1].set_value(kind).run()
        assert button(at, "Download " + label).disabled
        button(at, "Run quality inspection").click().run()
        assert metric(at, "Quality status") == "NOT_EVALUATED"
        assert metric(at, "Verified records") == "Not verified"
        assert not at.exception and not at.error


def test_ui_null_json_and_invalid_eligibility(catalog_fixture, monkeypatch, tmp_path):
    bad_config = tmp_path / "bad.json"
    bad_config.write_text('{"matches":{"11":{"status":"Confirmed"}}}', encoding="utf-8")
    monkeypatch.setenv("DI_ELIGIBILITY_FILE", str(bad_config))
    at = AppTest.from_file(str(APP), default_timeout=15).run()
    at.selectbox(key="selected_match_id").set_value("11").run()
    assert any("all matches remain Unverified" in warning.value for warning in at.warning)
    button(at, "Inspect selected file").click().run()
    button(at, "Run quality inspection").click().run()
    assert metric(at, "Quality status") == "WARNING"
    assert metric(at, "Verified records") == "3"
    assert not at.exception and not at.error
