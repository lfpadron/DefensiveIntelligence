"""SkillCorner Open Data catalog, using remote repository metadata and a local cache.

This module does not download match tracking or body pose data on catalog refresh.
"""
from __future__ import annotations

import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from .quality import utc_now

REPO = "SkillCorner/opendata"
BRANCH = "master"
RAW_ROOT = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}"
MEDIA_ROOT = f"https://media.githubusercontent.com/media/{REPO}/{BRANCH}"
TREE_URL = f"https://api.github.com/repos/{REPO}/git/trees/{BRANCH}?recursive=1"
REF_URL = f"https://api.github.com/repos/{REPO}/git/ref/heads/{BRANCH}"
BODYPOSE_ROOT = "https://huggingface.co/datasets/SkillCorner/opendata-bodypose/resolve/main"

KINDS = {
    "match": "Match metadata",
    "tracking": "XY tracking",
    "events": "Dynamic events",
    "phases": "Phases of play",
    "pose": "Body Pose (full)",
    "pose_sample": "Body Pose (sample)",
}


def cache_root() -> Path:
    """Application-controlled data; never placed inside the tracked source tree by default."""
    override = os.environ.get("DI_DATA_DIR")
    if override:
        root = Path(override).expanduser().resolve()
        if root.is_relative_to(Path(__file__).resolve().parents[2]):
            raise ValueError("DI_DATA_DIR must be outside the project directory")
        return root
    return (Path.home() / ".cache" / "defensive-intelligence").resolve()


def cache_path(relative: str, root: Path | None = None) -> Path:
    root = (root or cache_root()).resolve()
    candidate = (root / relative).resolve()
    if not candidate.is_relative_to(root):
        raise ValueError("Unsafe relative cache path")
    return candidate


def get_bytes(url: str, timeout: float = 35) -> bytes:
    request = Request(url, headers={"User-Agent": "Defensive-Intelligence/0.1", "Accept": "application/json"})
    with urlopen(request, timeout=timeout) as response:
        return response.read()


def get_json(url: str) -> Any:
    return json.loads(get_bytes(url).decode("utf-8"))


def write_json_atomic(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                     prefix=path.name + ".", suffix=".tmp", delete=False) as stream:
        temporary = Path(stream.name)
        try:
            json.dump(data, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
        except Exception:
            stream.close()
            temporary.unlink(missing_ok=True)
            raise
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def load_catalog(root: Path | None = None, refresh: bool = False) -> tuple[list[dict], dict, dict, list[str]]:
    """Cache one coherent commit-pinned snapshot; retain legacy F0 caches offline."""
    root = root or cache_root()
    meta = cache_path("metadata", root)
    meta.mkdir(parents=True, exist_ok=True)
    snapshot_path = meta / "catalog.json"
    warnings: list[str] = []
    snapshot = None
    if snapshot_path.exists():
        try:
            candidate = json.loads(snapshot_path.read_text(encoding="utf-8"))
            _validate_snapshot(candidate)
            snapshot = candidate
        except (OSError, ValueError, TypeError, KeyError) as exc:
            warnings.append(f"Invalid catalog snapshot: {exc}")
    legacy_present = all((meta / name).is_file() for name in ("matches.json", "MANIFEST.json", "tree.json"))
    if refresh or (snapshot is None and not legacy_present):
        try:
            reference = get_json(REF_URL)
            revision = reference["object"]["sha"]
            if not re.fullmatch(r"[a-f0-9]{40}", revision):
                raise ValueError("GitHub did not return a commit SHA")
            raw = f"https://raw.githubusercontent.com/{REPO}/{revision}"
            urls = {"matches": f"{raw}/data/matches.json", "manifest": f"{raw}/data/bodypose/MANIFEST.json",
                    "tree": f"https://api.github.com/repos/{REPO}/git/trees/{revision}?recursive=1"}
            fresh = {key: get_json(url) for key, url in urls.items()}
            fresh["source"] = {"repository": REPO, "revision": revision, "revision_type": "commit",
                               "fetched_at_utc": utc_now(), "urls": urls}
            _validate_snapshot(fresh)
            write_json_atomic(snapshot_path, fresh)
            snapshot = fresh
        except (HTTPError, URLError, TimeoutError, OSError, ValueError, TypeError, KeyError) as exc:
            warnings.append(f"Could not refresh catalog; using saved metadata when available: {exc}")
    if snapshot is not None:
        tree = dict(snapshot["tree"], _source=snapshot["source"])
        return snapshot["matches"], snapshot["manifest"], tree, warnings
    # These files are left untouched. Their original download time/revision is unknown.
    sources = {"matches": meta / "matches.json", "manifest": meta / "MANIFEST.json", "tree": meta / "tree.json"}
    values: dict[str, Any] = {}
    for key, path in sources.items():
        if path.exists():
            try:
                values[key] = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError, json.JSONDecodeError) as exc:
                warnings.append(f"Metadatos locales no válidos ({key}): {exc}")
    matches = values.get("matches", [])
    if not isinstance(matches, list):
        warnings.append("matches.json no contiene una lista")
        matches = []
    manifest = values.get("manifest", {})
    tree = values.get("tree", {})
    if values:
        warnings.append("Legacy F0 catalog: source revision is unknown. Refresh online to pin a commit.")
    return matches, manifest if isinstance(manifest, dict) else {}, tree if isinstance(tree, dict) else {}, warnings


def _validate_snapshot(snapshot: dict) -> None:
    if not isinstance(snapshot["matches"], list) or not isinstance(snapshot["manifest"], dict):
        raise ValueError("Invalid matches or manifest structure")
    if any(not isinstance(m, dict) or "id" not in m for m in snapshot["matches"]):
        raise ValueError("Each catalog match must have an ID")
    tree = snapshot["tree"]
    if not isinstance(tree, dict) or not isinstance(tree.get("tree"), list) or tree.get("truncated"):
        raise ValueError("GitHub tree is missing or truncated; full availability is unknown")
    if not re.fullmatch(r"[a-f0-9]{40}", snapshot["source"]["revision"]):
        raise ValueError("Snapshot has no pinned commit")


def asset_rel(match_id: int | str, kind: str, manifest: dict | None = None) -> str | None:
    match_id = str(match_id)
    base = f"data/matches/{match_id}/{match_id}"
    static = {
        "match": f"{base}_match.json",
        "tracking": f"{base}_tracking_extrapolated.jsonl",
        "events": f"{base}_dynamic_events.csv",
        "phases": f"{base}_phases_of_play.csv",
    }
    if kind in static:
        return static[kind]
    if kind == "pose":
        m = (manifest or {}).get("matches", {}).get(match_id, {})
        return m.get("file")
    if kind == "pose_sample":
        sample = (manifest or {}).get("sample", {})
        if str(sample.get("match_id")) == match_id:
            return f"data/bodypose/{sample['file']}"
    return None


def remote_status(match_id: int | str, kind: str, manifest: dict, tree: dict) -> bool | None:
    """True/False if a complete repository tree exists, None if not yet checked."""
    rel = asset_rel(match_id, kind, manifest)
    if not rel:
        return False
    if kind == "pose":
        return bool(manifest.get("matches", {}).get(str(match_id)))
    paths = {item["path"] for item in tree.get("tree", []) if item.get("type") == "blob"}
    return rel in paths if tree.get("tree") is not None and not tree.get("truncated") else None


def local_path(match_id: int | str, kind: str, manifest: dict, root: Path | None = None) -> Path | None:
    rel = asset_rel(match_id, kind, manifest)
    if not rel:
        return None
    if kind == "pose":
        return cache_path(f"bodypose/{Path(rel).name}", root)
    return cache_path(rel, root)


def asset_url(match_id: int | str, kind: str, manifest: dict, revision: str | None = None) -> str | None:
    rel = asset_rel(match_id, kind, manifest)
    if not rel:
        return None
    if kind == "pose":
        root = manifest.get("base_url", BODYPOSE_ROOT).rstrip("/")
        return f"{root}/{rel}"
    if kind == "tracking":
        return f"https://media.githubusercontent.com/media/{REPO}/{revision or BRANCH}/{rel}"
    return f"https://raw.githubusercontent.com/{REPO}/{revision or BRANCH}/{rel}"


def match_table(matches: list[dict], manifest: dict, tree: dict, root: Path | None = None) -> list[dict]:
    rows = []
    for m in matches:
        mid = m.get("id")
        if mid is None:
            continue
        row = {
            "ID": str(mid),
            "Fecha": str(m.get("date_time", ""))[:10],
            "Local": m.get("home_team", {}).get("short_name", "?"),
            "Visitante": m.get("away_team", {}).get("short_name", "?"),
            "Estado": m.get("status", ""),
        }
        for kind, label in KINDS.items():
            remote = remote_status(mid, kind, manifest, tree)
            path = local_path(mid, kind, manifest, root)
            row[label] = "X" if remote else ("?" if remote is None else "")
            row[f"{label} local"] = "X" if path and path.is_file() and path.stat().st_size > 0 else ""
        rows.append(row)
    return rows
