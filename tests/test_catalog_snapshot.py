import copy
import json
from urllib.error import URLError

from defensive_intelligence.catalog import REF_URL, load_catalog, remote_status


def test_refresh_is_commit_pinned_and_atomic(catalog_fixture, monkeypatch):
    root, old, _ = catalog_fixture
    urls = []
    def fetch(url):
        urls.append(url)
        if url == REF_URL:
            return {"object": {"sha": "c" * 40}}
        assert "c" * 40 in url
        if url.endswith("matches.json"):
            return old["matches"]
        if url.endswith("MANIFEST.json"):
            return old["manifest"]
        return old["tree"]
    monkeypatch.setattr("defensive_intelligence.catalog.get_json", fetch)
    matches, manifest, tree, warnings = load_catalog(root, refresh=True)
    assert len(urls) == 4 and not warnings
    assert tree["_source"]["revision"] == "c" * 40
    assert tree["sha"] == "b" * 40  # Tree object SHA is not a commit SHA.
    before = (root / "metadata/catalog.json").read_bytes()
    monkeypatch.setattr("defensive_intelligence.catalog.get_json", lambda *_: (_ for _ in ()).throw(URLError("offline")))
    cached = load_catalog(root, refresh=True)
    assert cached[:3] == (matches, manifest, tree) and cached[3]
    assert (root / "metadata/catalog.json").read_bytes() == before
    assert load_catalog(root)[3] == []


def test_partial_refresh_does_not_mix_revisions(catalog_fixture, monkeypatch):
    root, old, _ = catalog_fixture
    before = (root / "metadata/catalog.json").read_bytes()
    def fetch(url):
        if url == REF_URL:
            return {"object": {"sha": "c" * 40}}
        if url.endswith("matches.json"):
            return [{"id": 999}]
        raise URLError("manifest unavailable")
    monkeypatch.setattr("defensive_intelligence.catalog.get_json", fetch)
    matches, manifest, tree, warnings = load_catalog(root, refresh=True)
    assert warnings and matches == old["matches"]
    assert (root / "metadata/catalog.json").read_bytes() == before


def test_legacy_cache_revision_stays_unknown(tmp_path):
    meta = tmp_path / "metadata"
    meta.mkdir()
    for name, content in [("matches.json", [{"id": 1}]), ("MANIFEST.json", {}), ("tree.json", {"tree": []})]:
        (meta / name).write_text(json.dumps(content), encoding="utf-8")
    matches, manifest, tree, warnings = load_catalog(tmp_path)
    assert matches and warnings
    assert "_source" not in tree


def test_truncated_tree_availability_is_unknown():
    assert remote_status(1, "match", {}, {"tree": [], "truncated": True}) is None
