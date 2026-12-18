import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import json
import hashlib
import pytest


@pytest.fixture(autouse=True)
def offline_and_external_cache(monkeypatch, tmp_path):
    monkeypatch.setenv("STREAMLIT_BROWSER_GATHER_USAGE_STATS", "false")
    def forbidden(*args, **kwargs):
        raise AssertionError("Offline tests must not contact the network")
    monkeypatch.setattr("urllib.request.urlopen", forbidden)
    monkeypatch.setattr("defensive_intelligence.catalog.urlopen", forbidden)
    monkeypatch.setattr("defensive_intelligence.download.urlopen", forbidden)
    monkeypatch.setattr("defensive_intelligence.tracking_download.urlopen", forbidden)
    monkeypatch.setattr("defensive_intelligence.pose_download.urlopen", forbidden)
    monkeypatch.setenv("DI_DATA_DIR", str(tmp_path / "external cache"))


@pytest.fixture
def catalog_fixture(tmp_path, monkeypatch):
    from defensive_intelligence.catalog import cache_root, write_json_atomic
    root = cache_root()
    matches = [{"id": 11, "date_time": "2025-01-01", "status": "closed",
                "home_team": {"short_name": "A"}, "away_team": {"short_name": "B"}},
               {"id": 22, "date_time": "2025-01-02", "status": "not_started",
                "home_team": {"short_name": "C"}, "away_team": {"short_name": "D"}}]
    manifest = {"matches": {"11": {"file": "raw/11.jsonl.zip"}},
                "sample": {"match_id": 11, "file": "small.jsonl.gz"}}
    contents = {"data/matches/11/11_match.json": b'{"id":11,"name":"fixture","empty":null}',
                "data/matches/11/11_phases_of_play.csv": b"a,b\n" + b"1,x\n" * 12}
    tree = {"sha": "b" * 40, "truncated": False, "tree": [
        {"path": rel, "type": "blob", "size": len(data),
         "sha": hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()}
        for rel, data in contents.items()] + [
        {"path": "data/matches/11/11_tracking_extrapolated.jsonl", "type": "blob"},
        {"path": "data/matches/22/22_phases_of_play.csv", "type": "blob"},
        {"path": "data/bodypose/small.jsonl.gz", "type": "blob"}]}
    snapshot = {"matches": matches, "manifest": manifest, "tree": tree,
                "source": {"repository": "SkillCorner/opendata", "revision": "a" * 40, "revision_type": "commit"}}
    write_json_atomic(root / "metadata" / "catalog.json", snapshot)
    for rel, data in contents.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    eligibility = tmp_path / "eligibility config.json"
    eligibility.write_text(json.dumps({"matches": {}}), encoding="utf-8")
    monkeypatch.setenv("DI_ELIGIBILITY_FILE", str(eligibility))
    return root, snapshot, contents


@pytest.fixture
def download_catalog(catalog_fixture, monkeypatch):
    """Pinned, synthetic remote listing with an empty external sporting cache."""
    from defensive_intelligence.catalog import write_json_atomic
    root, snapshot, contents = catalog_fixture
    for name in ("DI_TRACKING_MATCH_IDS", "DI_CONTEXT_MATCH_IDS", "DI_POSE_MATCH_IDS"):
        monkeypatch.delenv(name, raising=False)
    # Use a fresh cache so the existing catalog fixture's originals stay intact.
    cache = root.parent / "empty cache"
    monkeypatch.setenv("DI_DATA_DIR", str(cache))
    sample = "data/bodypose/small.jsonl.gz"
    events = "data/matches/11/11_dynamic_events.csv"
    contents.update({sample: b"synthetic sample", events: b"event_id\ne1\n"})
    entries = snapshot["tree"]["tree"]
    entries.append({"path": events, "type": "blob"})
    for entry in entries:
        data = contents.get(entry["path"], b"fixture")
        entry.update(size=len(data), sha=hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest())
    write_json_atomic(cache / "metadata/catalog.json", snapshot)
    return cache, snapshot, contents
