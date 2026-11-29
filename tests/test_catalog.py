import json
from defensive_intelligence.catalog import asset_rel, match_table, remote_status


def test_asset_lookup():
    manifest = {"matches": {"1925299": {"file": "raw/1925299.jsonl.zip"}},
                "sample": {"match_id": 1925299, "file": "sample.jsonl.gz"}}
    assert asset_rel("1925299", "pose", manifest) == "raw/1925299.jsonl.zip"
    assert asset_rel("1996435", "pose", manifest) is None
    assert asset_rel("1925299", "tracking", manifest).endswith("tracking_extrapolated.jsonl")
    assert asset_rel("1925299", "pose_sample", manifest) == "data/bodypose/sample.jsonl.gz"


def test_status_distinguishes_absent_from_unchecked():
    m = {"matches": {}}
    assert remote_status("1925299", "tracking", m, {}) is None
    assert remote_status("1925299", "tracking", m, {"tree": []}) is False


def test_table(tmp_path):
    matches = [{"id": 1, "date_time": "2025-01-01", "home_team": {"short_name": "A"}, "away_team": {"short_name": "B"}}]
    tree = {"tree": [{"path": "data/matches/1/1_match.json", "type": "blob"}]}
    rows = match_table(matches, {}, tree, tmp_path)
    assert len(rows) == 1
    assert rows[0]["Match metadata"] == "X"
    assert rows[0]["XY tracking"] == ""
