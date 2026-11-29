"""Stream data and count records without loading full tracking/pose files in memory."""
from __future__ import annotations

import csv
import gzip
import io
import json
import zipfile
from collections import Counter
from itertools import islice
from pathlib import Path
from typing import Any, Iterator


def short(value: Any, limit: int = 240) -> Any:
    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False)
        return value[:limit] + ("…" if len(value) > limit else "")
    return value


def flatten_frame(frame: dict, pose: bool = False) -> dict:
    players = frame.get("player_data") or []
    detected = sum(1 for p in players if p.get("is_detected"))
    row = {
        "frame": frame.get("frame"),
        "timestamp": frame.get("timestamp"),
        "period": frame.get("period"),
        "players": len(players),
        "detected": detected,
        "extrapolated": len(players) - detected,
        "ball_detected": (frame.get("ball_data") or {}).get("is_detected"),
        "possession_group": (frame.get("possession") or {}).get("group"),
    }
    if pose:
        row["players_with_pose"] = sum(1 for p in players if p.get("joints"))
        row["joint_observations"] = sum(len(p["joints"]) for p in players if p.get("joints"))
    return row


def iter_text_lines(path: Path) -> Iterator[str]:
    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as zipped:
            members = [x for x in zipped.namelist() if x.endswith(".jsonl")]
            if len(members) != 1:
                raise ValueError("Body Pose ZIP must have exactly one .jsonl file")
            with zipped.open(members[0]) as raw, io.TextIOWrapper(raw, encoding="utf-8") as reader:
                yield from reader
    elif path.suffix == ".gz":
        with gzip.open(path, "rt", encoding="utf-8") as reader:
            yield from reader
    else:
        with path.open("r", encoding="utf-8") as reader:
            yield from reader


def profile_csv(path: Path, full: bool) -> dict:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        names = reader.fieldnames or []
        count = 0
        preview = []
        empty = Counter()
        for row in reader:
            count += 1
            if len(preview) < 10:
                preview.append({k: short(v) for k, v in row.items()})
            if full:
                empty.update(k for k, v in row.items() if v is None or v == "")
            if not full and count >= 10:
                break
    return {"format": "CSV", "rows": count if full else None, "columns": len(names), "column_names": names,
            "empty_by_column": dict(empty) if full else {}, "preview": preview}


def profile_json(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        preview = [{"value": short(item)} for item in data[:10]]
        length = len(data)
    elif isinstance(data, dict):
        preview = [{"key": k, "value": short(v)} for k, v in islice(data.items(), 10)]
        length = len(data)
    else:
        preview, length = [{"value": short(data)}], 1
    return {"format": "JSON", "rows": length, "columns": None, "column_names": list(data) if isinstance(data, dict) else [], "preview": preview}


def profile_jsonl(path: Path, full: bool, pose: bool = False) -> dict:
    count = 0
    detected = extrapolated = pose_players = joint_count = 0
    preview = []
    periods = Counter()
    for line in iter_text_lines(path):
        if not line.strip():
            continue
        frame = json.loads(line)
        row = flatten_frame(frame, pose)
        count += 1
        periods[str(row["period"])] += 1
        detected += row["detected"]
        extrapolated += row["extrapolated"]
        pose_players += row.get("players_with_pose", 0)
        joint_count += row.get("joint_observations", 0)
        if len(preview) < 10:
            preview.append(row)
        if not full and count >= 10:
            break
    return {"format": "Body Pose JSONL" if pose else "Tracking JSONL", "rows": count if full else None,
            "columns": len(preview[0]) if preview else 0, "column_names": list(preview[0]) if preview else [],
            "periods": dict(periods) if full else {}, "player_detections": detected if full else None,
            "player_extrapolations": extrapolated if full else None,
            "players_with_pose": pose_players if full and pose else None,
            "joint_observations": joint_count if full and pose else None, "preview": preview}


def profile(path: Path, kind: str, full: bool = False) -> dict:
    if not path.is_file() or path.stat().st_size == 0:
        raise FileNotFoundError(path)
    if path.suffix == ".csv":
        out = profile_csv(path, full)
    elif path.suffix == ".json":
        out = profile_json(path)
    elif path.suffix in {".jsonl", ".zip", ".gz"}:
        if path.suffix == ".jsonl" and path.stat().st_size < 1024:
            if path.read_bytes().startswith(b"version https://git-lfs.github.com/spec/v1"):
                raise ValueError("This is only a Git LFS pointer, not the actual tracking data")
        out = profile_jsonl(path, full=full, pose=kind.startswith("pose"))
    else:
        raise ValueError(f"Unsupported type {path.suffix}")
    out["filename"] = path.name
    out["file_size_bytes"] = path.stat().st_size
    out["count_exact"] = out.get("rows") is not None
    return out
