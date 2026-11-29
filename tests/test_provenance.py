import gzip
import hashlib
import io
import json
from pathlib import Path

import pytest

from defensive_intelligence.catalog import asset_rel, cache_path, local_path
from defensive_intelligence.download import DownloadError, download_asset
from defensive_intelligence.provenance import inspect_asset, provenance_history, source_descriptor


class Response(io.BytesIO):
    def __init__(self, data, content_length=None):
        super().__init__(data)
        self.headers = {"Content-Length": str(len(data) if content_length is None else content_length)}


def source_tree(data, rel):
    return {"_source": {"revision": "c" * 40}, "tree": [
        {"path": rel, "type": "blob", "size": len(data),
         "sha": hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()}]}


def test_download_receipt_pins_source_and_hashes(tmp_path, monkeypatch):
    root = tmp_path / "cache outside checkout"
    data = b'{"id":71}'
    rel = asset_rel(71, "match")
    tree = source_tree(data, rel)
    urls = []
    def fetch(request, **_):
        urls.append(request.full_url)
        return Response(data)
    monkeypatch.setattr("defensive_intelligence.download.urlopen", fetch)
    path = download_asset("71", "match", {}, root, tree=tree)
    assert path.read_bytes() == data
    assert "/" + "c" * 40 + "/" in urls[0]
    history = provenance_history(rel, root)
    assert len(history) == 1
    receipt = history[0]
    assert receipt["event"] == "download" and receipt["source_role"] == "download_receipt"
    assert receipt["downloaded_at_utc"].endswith("Z")
    assert receipt["storage_relative_path"] == rel and receipt["stored"]
    assert receipt["observed"]["sha256"] == hashlib.sha256(data).hexdigest()
    assert receipt["expected"]["git_blob_sha1"] != receipt["observed"]["sha256"]
    assert receipt["validation_status"] == "PASS"
    # A later catalog change does not rewrite the original validation reference.
    changed = source_tree(b'changed', rel)
    changed["_source"]["revision"] = "d" * 40
    report = inspect_asset("71", "match", {}, changed, root)
    assert report["status"] == "PASS" and report["source"]["revision"] == "c" * 40
    assert len(provenance_history(rel, root)) == 2
    assert provenance_history(rel, root)[0] == receipt
    assert path.read_bytes() == data


def test_existing_data_has_unknown_download_time(catalog_fixture):
    root, snapshot, contents = catalog_fixture
    tree = dict(snapshot["tree"], _source=snapshot["source"])
    report = inspect_asset("11", "match", snapshot["manifest"], tree, root)
    rel = asset_rel("11", "match")
    receipt = provenance_history(rel, root)[0]
    assert receipt["event"] == "observed_existing"
    assert receipt["downloaded_at_utc"] is None
    assert receipt["source_role"] == "validation_reference"
    assert report["status"] == "WARNING"  # A legitimate null field.
    assert (root / rel).read_bytes() == contents[rel]


def test_existing_bad_file_is_never_overwritten(tmp_path):
    root = tmp_path / "cache"
    dest = local_path("71", "match", {}, root)
    dest.parent.mkdir(parents=True)
    dest.write_bytes(b'broken')
    with pytest.raises(DownloadError, match="preserved"):
        download_asset("71", "match", {}, root)
    assert dest.read_bytes() == b'broken'


@pytest.mark.parametrize("kind", ["tracking", "pose"])
def test_full_downloads_blocked_without_any_network(tmp_path, kind):
    with pytest.raises(DownloadError, match="disabled"):
        download_asset("71", kind, {"matches": {"71": {"file": "raw/71.zip"}}}, tmp_path)
    assert not list(tmp_path.iterdir())


def test_official_sample_download_and_incremental_validation(tmp_path, monkeypatch):
    manifest = {"sample": {"match_id": 71, "file": "sample.jsonl.gz"}}
    data = gzip.compress(b'{"frame":1,"players":[]}\n' * 30)
    rel = asset_rel(71, "pose_sample", manifest)
    tree = source_tree(data, rel)
    monkeypatch.setattr("defensive_intelligence.download.urlopen", lambda *_args, **_kwargs: Response(data))
    path = download_asset("71", "pose_sample", manifest, tmp_path, tree=tree)
    report = inspect_asset("71", "pose_sample", manifest, tree, tmp_path)
    assert report["records"] == 30 and report["count_exact"]
    assert report["status"] == "WARNING"  # Empty structures recorded without tactical inference.
    assert path.read_bytes() == data


@pytest.mark.parametrize("failure", ["hash", "header", "limit", "empty", "pointer"])
def test_rejected_download_has_no_original(tmp_path, monkeypatch, failure):
    data = b'{"a":1}'
    tree = source_tree(data, asset_rel(71, "match"))
    kwargs = {}
    header = None
    if failure == "hash":
        data = b'{"b":2}'
    elif failure == "header":
        header = len(data) + 10
    elif failure == "limit":
        tree = {}
        kwargs["max_bytes"] = 5
    elif failure == "empty":
        data = b''
    elif failure == "pointer":
        tree = {}
        data = b'version https://git-lfs.github.com/spec/v1\n'
    monkeypatch.setattr("defensive_intelligence.download.urlopen", lambda *_a, **_k: Response(data, header))
    with pytest.raises(DownloadError):
        download_asset("71", "match", {}, tmp_path, tree=tree, **kwargs)
    rel = asset_rel(71, "match")
    assert not (tmp_path / rel).exists()
    assert not list(tmp_path.rglob("*.part"))
    receipt = provenance_history(rel, tmp_path)[0]
    assert receipt["validation_status"] == "FAIL" and not receipt["stored"]


def test_preserve_other_partial(tmp_path):
    dest = local_path("71", "match", {}, tmp_path)
    dest.parent.mkdir(parents=True)
    partial = dest.with_name(dest.name + ".part")
    partial.write_bytes(b'other attempt')
    with pytest.raises(FileExistsError):
        download_asset("71", "match", {}, tmp_path)
    assert partial.read_bytes() == b'other attempt'


def test_missing_asset_no_fabricated_receipt(tmp_path):
    report = inspect_asset("71", "match", {}, {}, tmp_path)
    assert report["status"] == "NOT_EVALUATED"
    assert not (tmp_path / "provenance").exists()


def test_tree_sha_is_not_content_hash_for_lfs_pointer():
    source = source_descriptor("71", "tracking", {}, source_tree(b'pointer', asset_rel(71, "tracking")))
    assert source["git_blob_sha1"] and not source["expected"]
    assert source["git_lfs_oid_sha256"] is None


@pytest.mark.parametrize("relative", ["../escape", "nested/../../escape"])
def test_cache_path_traversal_rejected(tmp_path, relative):
    with pytest.raises(ValueError):
        cache_path(relative, tmp_path / "cache with spaces")


def test_absolute_cache_escape_rejected(tmp_path):
    with pytest.raises(ValueError):
        cache_path(str(tmp_path / "elsewhere.json"), tmp_path / "cache")


def test_default_cache_independent_of_working_directory(tmp_path, monkeypatch):
    from defensive_intelligence.catalog import cache_root
    monkeypatch.delenv("DI_DATA_DIR")
    monkeypatch.setattr(Path, "home", lambda: tmp_path / "home with spaces")
    other = tmp_path / "different working directory"
    other.mkdir()
    monkeypatch.chdir(other)
    assert cache_root() == (tmp_path / "home with spaces/.cache/defensive-intelligence").resolve()


def test_cache_override_inside_source_rejected(monkeypatch):
    from defensive_intelligence.catalog import cache_root
    monkeypatch.setenv("DI_DATA_DIR", str(Path(__file__).resolve().parents[1] / "data"))
    with pytest.raises(ValueError, match="outside"):
        cache_root()


def test_exclusive_publish_preserves_existing_original(tmp_path):
    from defensive_intelligence.download import _publish_new
    partial, original = tmp_path / "new.part", tmp_path / "original"
    partial.write_bytes(b'new')
    original.write_bytes(b'original')
    with pytest.raises(FileExistsError):
        _publish_new(partial, original)
    assert original.read_bytes() == b'original'
