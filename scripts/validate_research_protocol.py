"""Offline F4.1 declaration/link/hash checks. Never execute science or acquire data."""
from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
from defensive_intelligence.research_contracts import json_schema, validate
from defensive_intelligence.artifact_contracts import checksum


def validate_bundle(project: Path = PROJECT) -> dict[str, Any]:
    folder = project / "research" / "0.1.0-draft"
    declarations = {}
    for path in sorted(folder.glob("*.json")):
        if path.name == "engine-hashes.json":
            continue
        document = json.loads(path.read_text(encoding="utf-8"))
        validate(document)
        declarations[path.name] = document
    protocol = declarations["protocol.json"]
    registry = declarations["hypotheses.json"]
    if protocol["content"]["lifecycle"] != "DRAFT_PENDING_APPROVAL":
        raise ValueError("F4.1 proposal must remain pending approval")
    ids = {h["hypothesis_id"] for h in registry["content"]["hypotheses"]}
    questions = {h["research_question_id"] for h in registry["content"]["hypotheses"]}
    if ids != {"H1", "H2", "H3", "H4", "H5"}:
        raise ValueError("F4.1 question scope changed")
    for name in ("data-gaps.json", "scientific-issues.json", "acquisition-plan.json"):
        rows = next(iter(declarations[name]["content"].values())) if name != "acquisition-plan.json" else declarations[name]["content"]["items"]
        for row in rows:
            if not set(row["hypotheses"]) <= ids:
                raise ValueError("Unknown linked hypothesis")
            if "research_question_id" in row and row["research_question_id"] not in questions:
                raise ValueError("Unknown linked research question")
    for logical, expected in protocol["content"]["parameters"]["bundle_sha256"].items():
        path = (project / logical).resolve()
        if not path.is_relative_to(project.resolve()) or checksum(path) != expected:
            raise ValueError("Protocol-linked file changed: " + logical)
    for name, expected in protocol["content"]["engine_hashes"].items():
        if checksum(project / "src" / "defensive_intelligence" / name) != expected:
            raise ValueError("Protected engine changed: " + name)
    schema_path = project / "schemas" / "research" / "1.0.0" / "declaration.schema.json"
    if json.loads(schema_path.read_text(encoding="utf-8")) != json_schema():
        raise ValueError("Published structural schema differs")
    return dict(declarations=len(declarations), hypotheses=len(ids), protected_engines=len(protocol["content"]["engine_hashes"]),
                lifecycle="DRAFT_PENDING_APPROVAL", real_scientific_results=0, downloads=0)


if __name__ == "__main__":
    print(json.dumps(validate_bundle(), indent=2))
