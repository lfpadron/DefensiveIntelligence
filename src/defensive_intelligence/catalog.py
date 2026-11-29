"""SkillCorner Open Data catalog, using remote repository metadata and a local cache.

This module does not download match tracking or body pose data on catalog refresh.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

REPO = "SkillCorner/opendata"
BRANCH = "master"
RAW_ROOT = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}"
MEDIA_ROOT = f"https://media.githubusercontent.com/media/{REPO}/{BRANCH}"
TREE_URL = f"https://api.github.com/repos/{REPO}/git/trees/{BRANCH}?recursive=1"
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
        return Path(override).expanduser().resolve()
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


def load_catalog(root: Path | None = None, refresh: bool = False) -> tuple[list[dict], dict, dict, list[str]]:
    """Fetch 3 small metadata documents; fall back to saved metadata when offline."""
    root = root or cache_root()
    meta = cache_path("metadata", root)
    meta.mkdir(parents=True, exist_ok=True)
    sources = {
        "matches": (f"{RAW_ROOT}/data/matches.json", meta / "matches.json"),
        "manifest": (f"{RAW_ROOT}/data/bodypose/MANIFEST.json", meta / "MANIFEST.json"),
        "tree": (TREE_URL, meta / "tree.json"),
    }
    values: dict[str, Any] = {}
    warnings: list[str] = []
    for key, (url, path) in sources.items():
        if refresh or not path.exists():
            try:
                data = get_json(url)
                if key == "tree" and data.get("truncated"):
                    raise ValueError("GitHub tree returned truncated=True; cannot establish full availability")
                path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            except (HTTPError, URLError, TimeoutError, OSError, ValueError, json.JSONDecodeError) as exc:
                warnings.append(f"No se pudo actualizar {key}: {exc}")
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
    return matches, manifest if isinstance(manifest, dict) else {}, tree if isinstance(tree, dict) else {}, warnings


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
    return rel in paths if tree.get("tree") is not None else None


def local_path(match_id: int | str, kind: str, manifest: dict, root: Path | None = None) -> Path | None:
    rel = asset_rel(match_id, kind, manifest)
    if not rel:
        return None
    if kind == "pose":
        return cache_path(f"bodypose/{Path(rel).name}", root)
    return cache_path(rel, root)


def asset_url(match_id: int | str, kind: str, manifest: dict) -> str | None:
    rel = asset_rel(match_id, kind, manifest)
    if not rel:
        return None
    if kind == "pose":
        root = manifest.get("base_url", BODYPOSE_ROOT).rstrip("/")
        return f"{root}/{rel}"
    if kind == "tracking":
        return f"{MEDIA_ROOT}/{rel}"
    return f"{RAW_ROOT}/{rel}"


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
