"""Read-only interactive download checks and exclusive per-destination access."""
from __future__ import annotations

from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import shutil

from .catalog import KINDS, REPO, asset_rel, cache_root, local_path, remote_status
from .download import DownloadError, MAX_SMALL_ASSET_BYTES
from .provenance import source_descriptor
from .tracking_download import BLOCK_BYTES

RESTRICTIONS = {
    "tracking": "DI_TRACKING_MATCH_IDS",
    "events": "DI_CONTEXT_MATCH_IDS",
    "pose": "DI_POSE_MATCH_IDS",
}

POSE_INPUTS = {
    "match": "match metadata in F1.E",
    "phases": "phases of play in F1.E",
    "pose_sample": "the official Body Pose sample in F1.E",
    "tracking": "XY tracking in F1.2",
    "events": "dynamic events in F1.3",
}


def sample_context(mid: str, manifest: dict, tree: dict, root: Path) -> tuple:
    """Invalidate session approval if a prerequisite disappears or changes on disk."""
    inputs = []
    missing = []
    for kind, instruction in POSE_INPUTS.items():
        path = local_path(mid, kind, manifest, root)
        if path is None or not path.is_file() or not (stat := path.stat()).st_size:
            missing.append(instruction)
        else:
            inputs.append((path, stat.st_size, stat.st_mtime_ns, stat.st_ino))
    if missing:
        raise DownloadError("First obtain " + ", ".join(missing) + ".")
    return tree.get("_source", {}).get("revision"), manifest.get("sample"), inputs


def preflight(mid: str, kind: str, manifest: dict, tree: dict, root: Path, approval=None) -> tuple[Path, dict]:
    """Inspect the pinned catalog without opening a remote URL or creating files."""
    if root != cache_root():
        raise DownloadError("The external data directory changed. Review the destination again.")
    if kind not in KINDS or not re.fullmatch("[0-9]+", mid):
        raise DownloadError("Select a valid match and dataset from the catalog.")
    setting = RESTRICTIONS.get(kind)
    if setting and setting in os.environ:
        allowed = {item.strip() for item in os.environ[setting].split(",") if item.strip()}
        if mid not in allowed:
            raise DownloadError(f"{setting} restricts downloads for this match. Select an allowed match.")
    origin = tree.get("_source", {})
    if origin.get("repository", REPO) != REPO or not re.fullmatch("[0-9a-f]{40}", origin.get("revision") or ""):
        raise DownloadError("Choose Refresh online catalog to obtain a pinned SkillCorner revision.")
    path = local_path(mid, kind, manifest, root)
    if path is None or remote_status(mid, kind, manifest, tree) is not True:
        raise DownloadError(f"{KINDS[kind]} is unavailable. Refresh the online catalog or select a listed match.")
    if path.exists():
        raise DownloadError("A local file already exists. Use Data Integrity to inspect it.")
    source = source_descriptor(mid, kind, manifest, tree)
    if kind == "pose":
        sample = manifest.get("sample", {})
        if str(sample.get("match_id")) != mid:
            raise DownloadError("No official sample for this match. Select the sample match in F1.E · Data Explorer.")
        if sample_context(mid, manifest, tree, root) != approval:
            raise DownloadError("In F1.4 · Body Pose Quality, select sample and run Analyze Body Pose quality "
                                "successfully in this session. Loading a saved report cannot approve a sample.")
        source["manifest_git_blob_sha1"] = next(
            (x.get("sha") for x in tree["tree"] if x.get("path") == "data/bodypose/MANIFEST.json"), None
        )
    elif kind == "tracking":
        # A raw Git blob too large for the existing pointer parser could be XY content.
        rel = asset_rel(mid, kind, manifest)
        entry = next(x for x in tree["tree"] if x.get("path") == rel and x.get("type") == "blob")
        size = entry.get("size")
        if size is not None and (type(size) is not int or not 0 < size < 1024):
            raise DownloadError("The catalog entry cannot be an XY LFS pointer. Refresh the online catalog.")
    else:
        if not re.fullmatch("[0-9a-f]{40}", source.get("git_blob_sha1") or ""):
            raise DownloadError("Missing Git blob checksum. Refresh the online catalog before downloading.")
        if path.with_name(path.name + ".part").exists():
            raise DownloadError("An incomplete or active transfer exists. Check the external cache before retrying.")
    return path, source


def check_space(path: Path, kind: str, size: int | None) -> None:
    """Use the destination volume, including when its final folders do not yet exist."""
    if size is not None and (type(size) is not int or size <= 0):
        raise DownloadError("Invalid source size. Refresh the online catalog.")
    if kind in ("tracking", "pose"):
        if size is None:
            raise DownloadError("Download size unknown. Prepare the source again.")
        needed = size + max(16 * BLOCK_BYTES, size // 20)
    else:
        if size is not None and size > MAX_SMALL_ASSET_BYTES:
            raise DownloadError("Official size exceeds the small-download limit.")
        # Small files are copied from a partial to a new, exclusive destination.
        needed = 2 * (size or MAX_SMALL_ASSET_BYTES)
    directory = next(parent for parent in path.parents if parent.is_dir())
    if shutil.disk_usage(directory).free < needed:
        raise DownloadError(f"Insufficient disk space. Make {needed:,} bytes available in the external cache.")


def check_snapshot(mid: str, manifest: dict, tree: dict, root: Path) -> None:
    """A dialog fragment can outlive a catalog refresh in another session."""
    saved = json.loads((root / "metadata/catalog.json").read_bytes())
    if (saved["manifest"] != manifest or dict(saved["tree"], _source=saved["source"]) != tree
            or not any(str(m["id"]) == mid for m in saved["matches"])):
        raise DownloadError("The catalog changed. Review the source and confirm again.")


@contextmanager
def exclusive_download(path: Path):
    """Coordinate interactive sessions and processes sharing one external cache."""
    path.parent.mkdir(parents=True, exist_ok=True)
    lock = path.with_name(path.name + ".download.lock")
    try:
        lock.mkdir()
    except FileExistsError:
        raise DownloadError("A download is already in progress or its lock remains. Check the external cache.") from None
    try:
        if path.exists():
            raise DownloadError("This file is now available locally. Use Data Integrity to inspect it.")
        yield
    finally:
        lock.rmdir()
