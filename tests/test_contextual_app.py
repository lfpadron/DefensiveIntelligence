"""Offline UI verification with synthetic data and the actual contextual engine."""
import json
from pathlib import Path
from unittest.mock import patch

import streamlit as st
from streamlit.testing.v1 import AppTest

from defensive_intelligence.catalog import write_json_atomic, local_path
from defensive_intelligence.contextual_pipeline import run_contextual, SUMMARIES, TABLES
from test_contextual import contextual_inputs, contextual_metadata
from test_app import button, metric

APP = Path(__file__).resolve().parents[1] / 'app.py'


def select(at, label):
    return next(x for x in at.selectbox if x.label == label)


def test_contextual_analysis_filters_exports_and_other_cwd(contextual_inputs, monkeypatch, tmp_path):
    root, manifest, tree, paths = contextual_inputs
    write_json_atomic(root / 'metadata/catalog.json', {
        'matches': [{'id': 11, 'home_team': {'short_name': 'A'}, 'away_team': {'short_name': 'B'}}],
        'manifest': manifest, 'tree': tree, 'source': tree['_source']})
    monkeypatch.chdir(tmp_path)
    with patch('defensive_intelligence.contextual_ui.run_contextual', wraps=run_contextual) as scans, \
         patch('streamlit.download_button', wraps=st.download_button) as exports:
        at = AppTest.from_file(str(APP), default_timeout=25).run()
        at.selectbox(key='selected_match_id').set_value('11').run()
        assert not at.exception and not at.error and scans.call_count == 0
        button(at, 'Analyze contextual quality').click().run()
        assert not at.exception and not at.error
        assert metric(at, 'Dynamic event records') == '1'
        assert metric(at, 'Phase records') == '1' and scans.call_count == 1
        report = at.session_state['contextual_quality'][1]
        assert report['count_exact'] and report['original_unchanged']
        select(at, 'Contextual bin size (seconds)').set_value(10).run()
        next(x for x in at.slider if x.label.startswith('Contextual time window')).set_value((0.1, 0.4)).run()
        assert scans.call_count == 1
        assert at.session_state['contextual_quality'][1]['configuration']['bin_seconds'] == 5
        latest = {c.args[0]: c for c in exports.call_args_list}
        for name in [*SUMMARIES, *TABLES]:
            assert latest['Export ' + name].args[1]
        data = json.loads(latest['Export contextual-sync-summary.json'].args[1])
        assert data['section_result']['event_match_counts'] == {'EXACT': 1}
        button(at, 'Analyze contextual quality').click().run()
        assert scans.call_count == 2 and not at.exception and not at.error
        assert at.session_state['contextual_quality'][1]['configuration']['bin_seconds'] == 10


def test_contextual_download_requires_explicit_match_and_confirmation(download_catalog, monkeypatch):
    root, snapshot, _ = download_catalog
    monkeypatch.setenv('DI_CONTEXT_MATCH_IDS', '11')
    def download(mid, kind, manifest, cache, **kwargs):
        assert mid == '11' and kind == 'events'
        path = local_path(mid, kind, manifest, cache)
        assert path is not None
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('event_id\ne1\n', encoding='utf-8')
        return path
    with patch('defensive_intelligence.download.download_asset', side_effect=download) as transfer:
        at = AppTest.from_file(str(APP), default_timeout=20).run()
        at.selectbox(key='selected_match_id').set_value('11').run()
        button(at, 'Download contextual events CSV').click().run()
        assert transfer.call_count == 0
        button(at, 'Confirm').click().run()
        assert transfer.call_count == 1 and not at.exception and not at.error
        at.selectbox(key='selected_match_id').set_value('22').run()
        assert button(at, 'Download contextual events CSV').disabled
        assert button(at, 'Analyze contextual quality').disabled


def test_contextual_default_is_no_download(download_catalog, monkeypatch):
    monkeypatch.delenv('DI_CONTEXT_MATCH_IDS', raising=False)
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    at.selectbox(key='selected_match_id').set_value('11').run()
    assert not button(at, 'Download contextual events CSV').disabled
    assert not any(x.label == 'Confirm' for x in at.button)
    assert button(at, 'Analyze contextual quality').disabled
    assert not at.exception and not at.error
