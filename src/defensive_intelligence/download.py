"""Explicit small-asset downloads with integrity checks and provenance receipts."""
from __future__ import annotations

from pathlib import Path
import shutil
from urllib.request import Request, urlopen
from .catalog import local_path
from .provenance import inspect_asset, record_event, source_descriptor
from .quality import fingerprint, lfs_pointer, overall_status, utc_now

MAX_SMALL_ASSET_BYTES = 20 * 1024 * 1024
BLOCKED_KINDS = {"tracking", "pose"}


class DownloadError(RuntimeError):
    pass


def _publish_new(partial: Path, dest: Path) -> None:
    """Exclusive creation works even on filesystems that don't support hard links."""
    with dest.open("xb") as target:
        try:
            with partial.open("rb") as source:
                shutil.copyfileobj(source, target, length=1024 * 1024)
        except BaseException:
            target.close()
            dest.unlink(missing_ok=True)  # Only the new file created by this call.
            raise


def download_asset(mid: str, kind: str, manifest: dict, root: Path, max_bytes: int | None = None,
                   *, tree: dict | None = None) -> Path:
    if kind in BLOCKED_KINDS:
        raise DownloadError("Full tracking and Body Pose downloads are disabled in F1.1")
    root = root.resolve()
    dest = local_path(mid, kind, manifest, root)
    source = source_descriptor(mid, kind, manifest, tree or {})
    url = source["source_url"]
    if dest is None or url is None:
        raise DownloadError("Asset is not listed in the official manifest or match layout")
    limit = min(max_bytes if max_bytes is not None else MAX_SMALL_ASSET_BYTES, MAX_SMALL_ASSET_BYTES)
    if limit <= 0:
        raise ValueError("max_bytes must be positive")
    if dest.exists():
        report = inspect_asset(mid, kind, manifest, tree or {}, root)
        if report["status"] == "FAIL":
            raise DownloadError("Existing file failed validation; it has been preserved for review")
        return dest
    expected = source["expected"]
    if expected.get("size_bytes", 0) > limit:
        raise DownloadError("Official expected size exceeds the small-download limit")
    dest.parent.mkdir(parents=True, exist_ok=True)
    relative = dest.relative_to(root).as_posix()
    partial = dest.with_name(dest.name + ".part")
    created = False
    report = {"status": "FAIL", "validation_scope": "download_integrity", "observed": {}, "checks": []}
    try:
        # Exclusive creation preserves partials belonging to other attempts.
        with partial.open("xb") as target:
            created = True
            request = Request(url, headers={"User-Agent": "Defensive-Intelligence/0.2"})
            with urlopen(request, timeout=60) as stream:
                header_size = stream.headers.get("Content-Length")
                if header_size and int(header_size) > limit:
                    raise DownloadError("HTTP Content-Length exceeds the small-download limit")
                count = 0
                while block := stream.read(min(1024 * 1024, limit - count + 1)):
                    count += len(block)
                    if count > limit:
                        raise DownloadError(f"Download exceeded safety limit ({limit} bytes)")
                    target.write(block)
                if header_size and count != int(header_size):
                    raise DownloadError("Incomplete HTTP response (Content-Length mismatch)")
        downloaded_at = utc_now()
        report["observed"] = fingerprint(partial)
        with partial.open("rb") as stream:
            if lfs_pointer(stream.read(1024)) is not None:
                raise DownloadError("Git LFS returned an unresolved pointer, not content")
        if not count:
            raise DownloadError("Empty download")
        for field in ("size_bytes", "sha256", "git_blob_sha1", "git_lfs_oid_sha256"):
            observed_field = "sha256" if field == "git_lfs_oid_sha256" else field
            target = expected.get(field)
            actual = report["observed"].get(observed_field)
            report["checks"].append({"check": field, "status": "NOT_EVALUATED" if target is None else
                                     ("PASS" if actual == target else "FAIL"),
                                     "detail": "No expected identifier available" if target is None else f"Expected {target}; observed {actual}"})
        report["checks"].append({"check": "format", "status": "NOT_EVALUATED", "detail": "Run Data Quality Inspector for structural validation"})
        report["status"] = overall_status(report["checks"])
        if report["status"] == "FAIL":
            raise DownloadError("Downloaded content failed expected size/hash validation")
        _publish_new(partial, dest)
        record_event(relative, root, source, report, event="download", downloaded_at_utc=downloaded_at)
        return dest
    except Exception as exc:
        if created and not dest.exists():
            if partial.exists():
                report["observed"] = fingerprint(partial)
            report["status"] = "FAIL"
            report["checks"].append({"check": "download", "status": "FAIL", "detail": str(exc)})
            record_event(relative, root, source, report, event="rejected_download", stored=False)
        raise
    finally:
        if created:
            partial.unlink(missing_ok=True)
