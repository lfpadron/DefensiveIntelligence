"""External, immutable per-event provenance records; originals remain untouched."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from uuid import uuid4

from .catalog import REPO, asset_rel, asset_url, cache_path, local_path, write_json_atomic
from .quality import inspect_file, utc_now


def source_descriptor(mid: str, kind: str, manifest: dict, tree: dict) -> dict:
    rel = asset_rel(mid, kind, manifest)
    source = tree.get("_source", {})
    revision = source.get("revision")
    entry = next((item for item in tree.get("tree", []) if item.get("path") == rel and item.get("type") == "blob"), {})
    expected = {}
    if kind == "pose":
        attrs = manifest.get("files", {}).get(rel, {})
        expected = {"size_bytes": attrs.get("size_bytes"), "sha256": attrs.get("sha256")}
    elif kind != "tracking":
        # A tracking tree entry may describe the pointer, not the LFS content.
        expected = {"size_bytes": entry.get("size"), "git_blob_sha1": entry.get("sha")}
        if kind == "pose_sample":
            expected["records"] = manifest.get("sample", {}).get("pose_frames")
    return {"match_id": str(mid), "kind": kind, "source_url": asset_url(mid, kind, manifest, revision),
            "repository": "SkillCorner/opendata-bodypose" if kind == "pose" else REPO,
            "revision": manifest.get("hf_revision") if kind == "pose" else revision,
            "revision_type": "manifest_reference" if kind == "pose" else ("commit" if revision else "unknown"),
            "manifest_revision": revision, "git_blob_sha1": entry.get("sha"),
            "git_lfs_oid_sha256": None, "expected": {k: v for k, v in expected.items() if v is not None}}


def _events_dir(relative: str, root: Path) -> Path:
    key = hashlib.sha256(relative.encode("utf-8")).hexdigest()
    return cache_path(f"provenance/{key}", root)


def provenance_history(relative: str, root: Path) -> list[dict]:
    folder = _events_dir(relative, root)
    if not folder.exists():
        return []
    records = [json.loads(p.read_text(encoding="utf-8")) for p in folder.glob("*.json")]
    return sorted(records, key=lambda record: (record["recorded_at_utc"], record["event_id"]))


def record_event(relative: str, root: Path, source: dict, report: dict, *,
                 event: str, downloaded_at_utc: str | None = None, stored: bool = True) -> dict:
    cache_path(relative, root)  # Reject traversal even though records are stored by key.
    record = {"schema_version": 1, "event_id": uuid4().hex, "recorded_at_utc": utc_now(),
              "event": event, "downloaded_at_utc": downloaded_at_utc,
              "source_role": "download_receipt" if event == "download" else "validation_reference",
              "storage_relative_path": relative, "stored": stored, "source": source,
              "expected": source.get("expected", {}), "observed": report.get("observed", {}),
              "validation_status": report["status"], "validation": report}
    write_json_atomic(_events_dir(relative, root) / f"{record['event_id']}.json", record)
    return record


def inspection_source(mid: str, kind: str, manifest: dict, tree: dict, root: Path) -> dict:
    path = local_path(mid, kind, manifest, root)
    if path:
        history = provenance_history(path.relative_to(root.resolve()).as_posix(), root)
        receipt = next((record for record in reversed(history) if record["event"] == "download" and record["stored"]), None)
        if receipt:
            return receipt["source"]
    return source_descriptor(mid, kind, manifest, tree)


def inspect_asset(mid: str, kind: str, manifest: dict, tree: dict, root: Path, *, full: bool = True) -> dict:
    """Validate against the original receipt, or label current metadata as a reference."""
    path = local_path(mid, kind, manifest, root)
    source = inspection_source(mid, kind, manifest, tree, root)
    report = inspect_file(path, kind, source["expected"], full=full)
    report["match_id"] = str(mid)
    report["source"] = source
    if path and path.is_file():
        relative = path.relative_to(root.resolve()).as_posix()
        history = provenance_history(relative, root)
        event = "inspection" if history else "observed_existing"
        record_event(relative, root, source, report, event=event)
    return report
