import copy
import json

import pytest
from defensive_intelligence.audit import audit_catalog, load_eligibility


@pytest.mark.parametrize("mid", [7, 123456, 999999])
def test_metadata_anomaly_is_data_driven(mid):
    matches = [{"id": mid, "status": "not_started"}]
    original = copy.deepcopy(matches)
    tree = {"tree": [{"path": f"data/matches/{mid}/{mid}_phases_of_play.csv", "type": "blob"}]}
    row = audit_catalog(matches, {}, tree)[0]
    assert row["Anomaly"] == "not_started_with_data" and row["Audit status"] == "WARNING"
    assert row["Eligibility"] == "Unverified"
    assert matches == original


def test_metadata_only_does_not_imply_play_data():
    row = audit_catalog([{"id": 7, "status": "not_started"}], {},
                        {"tree": [{"path": "data/matches/7/7_match.json", "type": "blob"}]})[0]
    assert not row["Anomaly"] and row["Eligibility"] == "Unverified"


@pytest.mark.parametrize("status", ["Confirmed", "Excluded", "Unverified"])
def test_configurable_eligibility(tmp_path, status):
    path = tmp_path / "config with spaces.json"
    path.write_text(json.dumps({"matches": {"7": {"status": status, "evidence": "official statement reference"}}}), encoding="utf-8")
    config = load_eligibility(path)
    rows = audit_catalog([{"id": 7}, {"id": 8}], {}, {}, config)
    assert rows[0]["Eligibility"] == status
    assert rows[1]["Eligibility"] == "Unverified"


@pytest.mark.parametrize("config", [{}, {"matches": []}, {"matches": {"7": {"status": "yes"}}},
                                     {"matches": {"7": {"status": "Confirmed"}}},
                                     {"matches": {"7": {"status": "Excluded", "evidence": " "}}}])
def test_invalid_or_unsupported_eligibility_rejected(tmp_path, config):
    path = tmp_path / "invalid.json"
    path.write_text(json.dumps(config), encoding="utf-8")
    with pytest.raises(ValueError):
        load_eligibility(path)
