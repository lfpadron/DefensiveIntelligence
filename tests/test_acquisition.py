"""UX-005. Real UI and acquisition services with only synthetic transport responses."""
import hashlib
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from streamlit.testing.v1 import AppTest

from defensive_intelligence import acquisition, download, pose_download, tracking_download
from defensive_intelligence.catalog import KINDS, asset_rel, local_path, write_json_atomic
from defensive_intelligence.provenance import provenance_history
from test_app import APP, button, view
from test_contextual import contextual_inputs, contextual_metadata
from test_pose_app import catalog, select
from test_pose_download import archive_bytes
from test_pose_quality import pose_inputs
from test_provenance import Response


def launch(section="Data Explorer"):
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    at.selectbox(key="selected_match_id").set_value("11").run()
    assert at.session_state["_resource_profile"] == "Eco"
    return view(at, section)


def click(at, label):
    button(at, label).click().run()
    assert not at.exception


def assert_closed(at):
    assert not at.exception and not at.get("dialog")
    assert not at.session_state.get("_download_review")


def test_clean_session_all_six_transfers_and_receipts(pose_inputs, monkeypatch):
    old, manifest, tree, inputs, sample = pose_inputs
    root = old.parent / "clean installation"
    monkeypatch.setenv("DI_DATA_DIR", str(root))
    for setting in acquisition.RESTRICTIONS.values():
        monkeypatch.delenv(setting, raising=False)
    files = {k: p.read_bytes() for k, p in dict(inputs, pose_sample=sample).items()}
    files["pose"] = archive_bytes()
    rel = "raw/11.jsonl.zip"
    digest = hashlib.sha256(files["pose"]).hexdigest()
    size = len(files["pose"])
    manifest.update(hf_revision="main", hf_dataset=pose_download.HF_DATASET, matches={"11": {"file": rel}},
                    files={rel: {"size_bytes": size, "sha256": digest}})
    raw = json.dumps(manifest).encode()
    hub = {"sha": "b" * 40, "siblings": [{"rfilename": rel, "size": size, "lfs": {"size": size, "sha256": digest}}]}
    xy = files["tracking"]
    pointer = (f"version https://git-lfs.github.com/spec/v1\noid sha256:{hashlib.sha256(xy).hexdigest()}\n"
               f"size {len(xy)}\n").encode()

    def blob(data):
        return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()

    entry = next(x for x in tree["tree"] if "tracking" in x["path"])
    entry.update(sha=blob(pointer), size=len(pointer))
    tree["tree"].append(dict(path="data/bodypose/MANIFEST.json", type="blob", sha=blob(raw)))
    write_json_atomic(root / "metadata/catalog.json", {
        "matches": [{"id": 11, "home_team": {"short_name": "A"}, "away_team": {"short_name": "B"}}],
        "manifest": manifest, "tree": tree, "source": tree["_source"],
    })
    payloads = []

    def fetch(request, **kwargs):
        url = request.full_url
        if url.endswith("MANIFEST.json"):
            return Response(raw)
        if "/api/datasets/" in url:
            return Response(json.dumps(hub).encode())
        kind = next(k for k in files if url.endswith(asset_rel("11", k, manifest)))
        if kind == "tracking" and "raw.githubusercontent.com" in url:
            return Response(pointer)
        assert "/" + ("b" if kind == "pose" else "a") * 40 + "/" in url
        payloads.append(kind)
        return Response(files[kind])

    for module in (download, tracking_download, pose_download):
        monkeypatch.setattr(module, "urlopen", fetch)
    at = launch()
    assert not (root / "data").exists()
    for index, kind in enumerate(("match", "phases", "pose_sample", "tracking", "events", "pose")):
        if kind == "pose":
            view(at, "Body Pose Quality")
            assert button(at, "Prepare Body Pose download").disabled
            click(at, "Analyze Body Pose quality")
            assert at.session_state["pose_quality"][2]["stage_a"]["approved"]
            click(at, "Prepare Body Pose download")
            label = "Download Body Pose"
        elif kind == "tracking":
            click(at, "Prepare XY download")
            label = "Download XY"
        elif kind == "events":
            label = "Download contextual events CSV"
        else:
            select(at, "Dataset to inspect").set_value(kind).run()
            label = "Download " + KINDS[kind]
        path = local_path("11", kind, manifest, root)
        assert path is not None
        click(at, label)
        dialog = at.get("dialog")[0].proto.dialog
        assert dialog.title == "Confirm download" and dialog.dismissible
        assert [w.label for w in at.button][-2:] == ["Cancel", "Confirm"]
        copy = "\n".join(w.value for w in [*at.markdown, *at.text])
        for text in ("Downloading the selected file can take several minutes. Please confirm.",
                     "Files will be stored outside the project repository.", "Match 11 · A vs. B",
                     str(path), KINDS[kind], f"{len(files[kind]):,} bytes", "SkillCorner/opendata", "a" * 40):
            assert text in copy
        if kind == "pose":
            assert "b" * 40 in copy
        assert len(payloads) == index and not path.exists() and not list(root.rglob("*.part"))
        at.run()
        assert len(payloads) == index
        click(at, "Confirm")
        assert not at.error and any("Downloaded " in x.value for x in at.success)
        assert_closed(at)
        at.run()
        assert len(payloads) == index + 1 and payloads[-1] == kind
        assert path.read_bytes() == files[kind] and not path.is_relative_to(APP.parent)
        receipts = provenance_history(path.relative_to(root).as_posix(), root)
        assert len(receipts) == 1
        receipt = receipts[0]
        assert receipt["event"] == "download" and receipt["stored"] and receipt["validation_status"] == "PASS"
        assert receipt["source"]["kind"] == kind and receipt["source"]["match_id"] == "11"
        assert receipt["observed"]["sha256"] == hashlib.sha256(files[kind]).hexdigest()
        if kind == "pose":
            assert receipt["validation"]["zip"]["crc_status"] == "PASS"
    assert not list(root.rglob("*.part")) and not list(root.rglob("*.download.lock"))


@pytest.mark.parametrize("change", ["cancel", "dataset", "view", "revision", "checksum", "restriction", "disk"])
def test_no_authority_survives_invalid_review(download_catalog, monkeypatch, change):
    root, snapshot, _ = download_catalog
    transfer = Mock()
    monkeypatch.setattr(download, "download_asset", transfer)
    at = launch()
    click(at, "Download Match metadata")
    if change == "cancel":
        click(at, "Cancel")
        assert at.session_state["selected_match_id"] == "11" and at.session_state["quality_view"] == "Data Explorer"
        assert select(at, "Dataset to inspect").value == "match"
    elif change == "dataset":
        select(at, "Dataset to inspect").set_value("phases").run()
        select(at, "Dataset to inspect").set_value("match").run()
    elif change == "view":
        view(at, "Data Integrity")
        view(at, "Data Explorer")
    elif change == "restriction":
        select(at, "Dataset to inspect").set_value("events").run()
        click(at, "Download contextual events CSV")
        monkeypatch.setenv("DI_CONTEXT_MATCH_IDS", "22")
        click(at, "Confirm")
        assert any("restricts" in m.value for m in at.info)
    elif change == "disk":
        monkeypatch.setattr(acquisition.shutil, "disk_usage", lambda _: SimpleNamespace(free=1))
        click(at, "Confirm")
        assert any("Insufficient disk space" in m.value for m in at.warning)
    else:
        if change == "revision":
            snapshot["source"]["revision"] = "c" * 40
        else:
            snapshot["tree"]["tree"][0]["sha"] = "c" * 40
        write_json_atomic(root / "metadata/catalog.json", snapshot)
        click(at, "Confirm")
    at.run()
    assert_closed(at)
    transfer.assert_not_called()
    assert {p.name for p in root.rglob("*")} == {"metadata", "catalog.json"}


def test_unknown_size_and_rejected_bytes_do_not_report_success(download_catalog, monkeypatch):
    root, snapshot, _ = download_catalog
    entry = snapshot["tree"]["tree"][0]
    del entry["size"]
    write_json_atomic(root / "metadata/catalog.json", snapshot)
    fetch = Mock(return_value=Response(b"wrong content"))
    monkeypatch.setattr(download, "urlopen", fetch)
    at = launch()
    click(at, "Download Match metadata")
    assert any("Download size unknown" in m.value for m in at.text)
    fetch.assert_not_called()
    click(at, "Confirm")
    assert_closed(at)
    assert not at.success and any("failed expected size/hash" in m.value for m in at.error)
    assert not (root / entry["path"]).exists() and not list(root.rglob("*.part"))
    receipt, = provenance_history(entry["path"], root)
    assert not receipt["stored"] and receipt["event"] == "rejected_download"
    at.run()
    fetch.assert_called_once()


@pytest.mark.parametrize("value", ["", " , ", "22, 111"])
def test_explicit_lists_block_every_entry_point(download_catalog, monkeypatch, value):
    for name in acquisition.RESTRICTIONS.values():
        monkeypatch.setenv(name, value)
    at = launch()
    select(at, "Dataset to inspect").set_value("events").run()
    for section, label, setting in (
        ("Data Explorer", "Download contextual events CSV", "DI_CONTEXT_MATCH_IDS"),
        ("Contextual Quality", "Download contextual events CSV", "DI_CONTEXT_MATCH_IDS"),
        ("Tracking Quality", "Prepare XY download", "DI_TRACKING_MATCH_IDS"),
        ("Body Pose Quality", "Prepare Body Pose download", "DI_POSE_MATCH_IDS"),
    ):
        view(at, section)
        assert button(at, label).disabled
        assert any(setting in x.value for x in at.info)
        assert_closed(at)


def test_unavailable_event_and_missing_pose_prerequisites(download_catalog):
    at = launch("Body Pose Quality")
    assert button(at, "Prepare Body Pose download").disabled
    assert all(any(key in row.value for row in at.info) for key in ("F1.E", "F1.2", "F1.3"))
    at.selectbox(key="selected_match_id").set_value("22").run()
    view(at, "Contextual Quality")
    assert button(at, "Download contextual events CSV").disabled
    assert any("unavailable" in m.value and "catalog" in m.value for m in at.info)
    assert_closed(at)


def test_pose_session_gate_lost_when_local_inputs_change(pose_inputs, monkeypatch):
    monkeypatch.delenv("DI_POSE_MATCH_IDS", raising=False)
    root, manifest, tree = catalog(pose_inputs)
    at = launch("Body Pose Quality")
    click(at, "Analyze Body Pose quality")
    assert not button(at, "Prepare Body Pose download").disabled
    events = local_path("11", "events", manifest, root)
    assert events is not None
    events.write_bytes(b"changed synthetic fixture")
    at.run()
    assert button(at, "Prepare Body Pose download").disabled
    assert any("in this session" in x.value for x in at.info)
    assert_closed(at)


def test_shared_cache_lock_and_existing_original(download_catalog, monkeypatch):
    root, snapshot, contents = download_catalog
    path = local_path("11", "match", snapshot["manifest"], root)
    assert path is not None
    at = launch()
    transfer = Mock()
    monkeypatch.setattr(download, "download_asset", transfer)
    click(at, "Download Match metadata")
    with acquisition.exclusive_download(path):
        click(at, "Confirm")
        assert any("already in progress" in e.value for e in at.error)
        assert list(root.rglob("*.download.lock"))
    assert not list(root.rglob("*.download.lock"))
    click(at, "Download Match metadata")
    original = contents[path.relative_to(root).as_posix()]
    path.write_bytes(original)
    click(at, "Confirm")
    assert_closed(at)
    assert path.read_bytes() == original
    transfer.assert_not_called()


def test_repository_destination_blocked_before_catalog_access(monkeypatch):
    path = APP.parent / "forbidden-test-cache"
    monkeypatch.setenv("DI_DATA_DIR", str(path))
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    assert not at.exception and "outside" in at.error[0].value
    assert not path.exists() and not at.button


def test_saved_report_does_not_grant_pose_access_in_another_session(pose_inputs, monkeypatch):
    monkeypatch.delenv("DI_POSE_MATCH_IDS", raising=False)
    catalog(pose_inputs)
    first = launch("Body Pose Quality")
    click(first, "Analyze Body Pose quality")
    assert not button(first, "Prepare Body Pose download").disabled
    second = launch("Body Pose Quality")
    click(second, "Load saved Body Pose report")
    assert second.session_state["pose_quality"][2]["stage_a"]["approved"]
    assert button(second, "Prepare Body Pose download").disabled
    assert_closed(second)


def test_pending_pose_review_is_specific_to_sample_context(pose_inputs, monkeypatch):
    monkeypatch.delenv("DI_POSE_MATCH_IDS", raising=False)
    catalog(pose_inputs)
    source = dict(repository=pose_download.HF_DATASET, manifest_revision="a" * 40, revision="b" * 40,
                  expected=dict(sha256="c" * 64, size_bytes=100))
    monkeypatch.setattr(pose_download, "resolve_pose", Mock(return_value=source))
    transfer = Mock()
    monkeypatch.setattr(pose_download, "download_pose", transfer)
    at = launch("Body Pose Quality")
    click(at, "Analyze Body Pose quality")
    click(at, "Prepare Body Pose download")
    click(at, "Download Body Pose")
    assert at.get("dialog")
    select(at, "Body Pose source").set_value("full").run()
    assert_closed(at)
    transfer.assert_not_called()


def test_low_space_prevents_dialog_and_does_not_touch_cache(download_catalog, monkeypatch):
    root, _, _ = download_catalog
    monkeypatch.setattr(acquisition.shutil, "disk_usage", lambda _: SimpleNamespace(free=1))
    at = launch()
    assert button(at, "Download Match metadata").disabled
    assert any("Insufficient disk space" in m.value for m in at.warning)
    assert_closed(at)
    assert not (root / "data").exists()


def test_snapshot_changed_in_another_session_after_open(download_catalog):
    root, snapshot, _ = download_catalog
    tree = dict(snapshot["tree"], _source=snapshot["source"])
    acquisition.check_snapshot("11", snapshot["manifest"], tree, root)
    write_json_atomic(root / "metadata/catalog.json", dict(snapshot, source={"revision": "c" * 40}))
    with pytest.raises(download.DownloadError, match="catalog changed"):
        acquisition.check_snapshot("11", snapshot["manifest"], tree, root)


def test_tracking_preparation_cannot_fetch_a_listed_payload(download_catalog, monkeypatch):
    root, snapshot, _ = download_catalog
    entry = next(x for x in snapshot["tree"]["tree"] if "tracking" in x["path"])
    entry["size"] = 1024
    write_json_atomic(root / "metadata/catalog.json", snapshot)
    fetch = Mock()
    monkeypatch.setattr(tracking_download, "urlopen", fetch)
    at = launch("Tracking Quality")
    assert button(at, "Prepare XY download").disabled
    assert any("LFS pointer" in m.value for m in at.info)
    fetch.assert_not_called()
