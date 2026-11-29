"""Pinned LFS transfers. No full Body Pose entry point; no implicit authorization."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import re
import shutil
import tempfile
import time
from urllib.request import Request, urlopen

from .catalog import REPO, asset_rel, local_path
from .download import DownloadError
from .provenance import record_event, source_descriptor
from .quality import fingerprint, utc_now

BLOCK_BYTES = 1024 * 1024


def parse_pointer(data: bytes) -> dict:
    """Support canonical v1 pointers only; fail closed on unknown extensions."""
    if len(data) >= 1024:
        raise DownloadError("LFS pointer exceeds specification limit")
    match = re.fullmatch(rb"version https://git-lfs.github.com/spec/v1\noid sha256:([0-9a-f]{64})\nsize ([1-9][0-9]*)\n", data)
    if not match:
        raise DownloadError("Unsupported or invalid Git LFS pointer")
    return {"size_bytes": int(match[2]), "sha256": match[1].decode("ascii")}


def resolve_tracking(mid: str, manifest: dict, tree: dict) -> dict:
    source = source_descriptor(mid, "tracking", manifest, tree)
    revision = source["revision"]
    if not revision or not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise DownloadError("A pinned commit is required")
    if not re.fullmatch(r"[0-9a-f]{40}", source.get("git_blob_sha1") or ""):
        raise DownloadError("Catalog must contain the pointer Git blob SHA-1")
    pointer_url = f"https://raw.githubusercontent.com/{REPO}/{revision}/{asset_rel(mid, 'tracking', manifest)}"
    with urlopen(Request(pointer_url, headers={"User-Agent": "DefensiveIntelligence/0.3"}), timeout=45) as response:
        data = response.read(1024)
    expected = parse_pointer(data)
    blob = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    if blob != source["git_blob_sha1"]:
        raise DownloadError("Pointer Git blob SHA-1 differs from the pinned catalog")
    source.update(expected=expected, git_lfs_oid_sha256=expected["sha256"],
                  pointer_url=pointer_url, pointer_size_bytes=len(data), pointer_verified=True)
    return source


def publish_new(partial: Path, destination: Path) -> None:
    """Atomic namespace publication without replacement, same-directory only.

    Windows rename refuses existing destinations. POSIX link atomically creates a
    new name or fails with EEXIST. No check-then-replace or copy fallback is allowed.
    Power-loss durability and hostile concurrent directory replacement are excluded.
    """
    if partial.parent.resolve() != destination.parent.resolve():
        raise DownloadError("Atomic publication requires the same directory")
    if os.name == "nt":
        os.rename(partial, destination)
    elif os.name == "posix":
        os.link(partial, destination)
        # Caller owns temporary cleanup. Publication has already succeeded even
        # if cleanup is interrupted; do not misreport a complete destination.
    else:
        raise DownloadError("Atomic no-replace publication is unsupported on this OS")


def probe_publication(directory: Path) -> str:
    """Exercise both successful promotion and refusal to replace on this filesystem."""
    directory.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".publication-probe-", dir=directory) as folder:
        first, second, destination = (Path(folder) / n for n in ("first", "second", "destination"))
        first.write_bytes(b"first")
        second.write_bytes(b"second")
        publish_new(first, destination)
        try:
            publish_new(second, destination)
        except FileExistsError:
            pass
        else:
            raise DownloadError("Filesystem did not refuse replacement")
        if destination.read_bytes() != b"first" or second.read_bytes() != b"second":
            raise DownloadError("Filesystem publication probe failed")
    return "windows_rename_no_replace" if os.name == "nt" else "posix_link_no_replace"


def download_tracking(mid: str, manifest: dict, tree: dict, root: Path, *,
                      allowed_match_ids: set[str], confirmed: bool,
                      prepared: dict | None = None, progress=None) -> tuple[Path, dict]:
    """Authorization is provided by the caller, never a source-code match constant."""
    mid = str(mid)
    if not confirmed or mid not in {str(x) for x in allowed_match_ids}:
        raise DownloadError("Explicit confirmation and match authorization are required")
    source = resolve_tracking(mid, manifest, tree)
    if prepared is not None and source != prepared:
        raise DownloadError("Source changed since confirmation; prepare and confirm again")
    destination = local_path(mid, "tracking", manifest, root)
    relative = destination.relative_to(root.resolve()).as_posix()
    expected = source["expected"]
    report = {"status": "FAIL", "scope": "tracking_download_integrity", "observed": {},
              "expected": expected, "source": source, "download_seconds": 0.0,
              "validation_seconds": 0.0, "downloaded_bytes": 0}
    partial = None
    published = False
    try:
        if destination.exists():
            started = time.perf_counter()
            report["observed"] = fingerprint(destination)
            report["validation_seconds"] = time.perf_counter() - started
            if any(report["observed"][k] != v for k, v in expected.items()):
                raise DownloadError("Existing original differs from LFS expectations; preserved")
            report.update(status="PASS", reused_existing=True)
            record_event(relative, root, source, report, event="inspection")
            return destination, report
        report["publication_method"] = probe_publication(destination.parent)
        free = shutil.disk_usage(destination.parent).free
        # Reserve space for receipts and concurrent filesystem activity; no second asset copy.
        reserve = max(16 * BLOCK_BYTES, expected["size_bytes"] // 20)
        report.update(free_bytes_before=free, reserved_bytes=reserve)
        if free < expected["size_bytes"] + reserve:
            raise DownloadError("Insufficient free disk space")
        with tempfile.NamedTemporaryFile(mode="wb", prefix=destination.name + ".", suffix=".part",
                                         dir=destination.parent, delete=False) as target:
            partial = Path(target.name)
            started = time.perf_counter()
            digest = hashlib.sha256()
            with urlopen(Request(source["source_url"], headers={"User-Agent": "DefensiveIntelligence/0.3"}), timeout=90) as response:
                length = response.headers.get("Content-Length")
                if length is not None and int(length) != expected["size_bytes"]:
                    raise DownloadError("HTTP Content-Length differs from LFS size")
                while block := response.read(min(BLOCK_BYTES, expected["size_bytes"] - report["downloaded_bytes"] + 1)):
                    report["downloaded_bytes"] += len(block)
                    if report["downloaded_bytes"] > expected["size_bytes"]:
                        raise DownloadError("Transfer exceeds LFS size")
                    target.write(block)
                    digest.update(block)
                    if progress:
                        progress(report["downloaded_bytes"], expected["size_bytes"])
            target.flush()
            os.fsync(target.fileno())
        report["download_seconds"] = time.perf_counter() - started
        if report["downloaded_bytes"] != expected["size_bytes"] or digest.hexdigest() != expected["sha256"]:
            raise DownloadError("Incomplete transfer or SHA-256 mismatch")
        started = time.perf_counter()
        report["observed"] = fingerprint(partial)  # Verify the bytes on disk, not just the network stream.
        report["validation_seconds"] = time.perf_counter() - started
        if any(report["observed"][k] != v for k, v in expected.items()):
            raise DownloadError("Stored temporary file differs from LFS expectations")
        publish_new(partial, destination)
        published = True
        report["status"] = "PASS"
        record_event(relative, root, source, report, event="download", downloaded_at_utc=utc_now())
        return destination, report
    except BaseException as exc:
        report["error"] = f"{type(exc).__name__}: {exc}"
        report["published"] = published
        # An interrupted transfer is recorded, and never presented as a complete original.
        try:
            record_event(relative, root, source, report, event="download_rejected", stored=published)
        except OSError:
            pass  # Preserve the primary error; a published file is never rolled back/deleted.
        raise
    finally:
        if partial is not None:
            partial.unlink(missing_ok=True)
