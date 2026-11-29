"""Explicit, guarded downloads; no dataset is downloaded automatically."""
from __future__ import annotations

import hashlib
from pathlib import Path
from urllib.request import Request, urlopen
from .catalog import asset_rel, asset_url, local_path


class DownloadError(RuntimeError):
    pass


def download_asset(mid: str, kind: str, manifest: dict, root: Path, max_bytes: int | None = None) -> Path:
    dest = local_path(mid, kind, manifest, root)
    url = asset_url(mid, kind, manifest)
    rel = asset_rel(mid, kind, manifest)
    if dest is None or url is None or rel is None:
        raise DownloadError("Asset not listed in the official manifest or match layout")
    if dest.exists() and dest.stat().st_size > 0:
        if not (kind == "tracking" and dest.stat().st_size < 1024):
            return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    partial = dest.with_name(dest.name + ".part")
    expected = manifest.get("files", {}).get(rel, {}) if kind == "pose" else {}
    sha = hashlib.sha256()
    count = 0
    try:
        request = Request(url, headers={"User-Agent": "Defensive-Intelligence/0.1"})
        with urlopen(request, timeout=60) as stream, partial.open("wb") as target:
            while block := stream.read(1024 * 1024):
                count += len(block)
                if max_bytes is not None and count > max_bytes:
                    raise DownloadError(f"Download exceeded safety limit ({max_bytes} bytes)")
                sha.update(block)
                target.write(block)
        if kind == "tracking" and count < 1024 and partial.read_bytes().startswith(b"version https://git-lfs.github.com/spec/v1"):
            raise DownloadError("Git LFS returned only the pointer. Use git lfs pull or an LFS media URL.")
        if expected.get("size_bytes") and count != expected["size_bytes"]:
            raise DownloadError(f"Size mismatch: expected {expected['size_bytes']}, got {count}")
        if expected.get("sha256") and sha.hexdigest() != expected["sha256"]:
            raise DownloadError("Body Pose SHA-256 mismatch")
        if count == 0:
            raise DownloadError("Empty download")
        partial.replace(dest)
        return dest
    except Exception:
        partial.unlink(missing_ok=True)
        raise
