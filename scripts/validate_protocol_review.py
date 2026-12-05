"""Offline F4.1R review, parent preservation and exact-identity link verification."""
from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
from defensive_intelligence.artifact_contracts import checksum
from defensive_intelligence.research_review_contracts import validate, verify_review_links, json_schema


def validate_review(project: Path = PROJECT) -> dict[str, Any]:
    folder = project / "research" / "0.2.0-draft"
    documents = {}
    for path in sorted(folder.glob("*.json")):
        document = json.loads(path.read_text(encoding="utf-8"))
        validate(document)
        documents[path.stem] = document
    parent_path = project / "research" / "0.1.0-draft" / "protocol.json"
    parent = json.loads(parent_path.read_text(encoding="utf-8"))
    protocol = documents["protocol"]
    verify_review_links(protocol, parent, documents["methodological-decisions"],
                        documents["approval-request"], documents["amendment"])
    if protocol["content"]["source_pins"] != parent["content"]["source_pins"]:
        raise ValueError("Historical scientific source pins changed")
    baseline = json.loads((project / "research" / "review-baselines" / "f4.1-original-files.json").read_text(encoding="utf-8"))
    for logical, expected in baseline["sha256"].items():
        path = (project / logical).resolve()
        if not path.is_relative_to(project.resolve()) or checksum(path) != expected:
            raise ValueError("Original F4.1 file changed: " + logical)
    for logical, expected in protocol["content"]["parameters"]["bundle_sha256"].items():
        path = (project / logical).resolve()
        if not path.is_relative_to(project.resolve()) or checksum(path) != expected:
            raise ValueError("Revised protocol-linked file changed: " + logical)
    for name, expected in protocol["content"]["engine_hashes"].items():
        if checksum(project / "src" / "defensive_intelligence" / name) != expected:
            raise ValueError("Protected analytical engine changed: " + name)
    if json.loads((project / "schemas/research/1.1.0/review-declaration.schema.json").read_text(encoding="utf-8")) != json_schema():
        raise ValueError("Published review schema differs")
    for h in documents["hypotheses"]["content"]["hypotheses"]:
        if h["status"]["execution"] != "NOT_EVALUATED":
            raise ValueError("Real hypothesis executed during review")
    passport = documents["passport-example"]
    if passport["content"]["source_verification_reference"]["scientific_id"] != documents["source-verification"]["scientific_id"]:
        raise ValueError("Passport source-verification binding differs")
    if passport["content"]["methodological_decisions_reference"]["scientific_id"] != documents["methodological-decisions"]["scientific_id"]:
        raise ValueError("Passport decision binding differs")
    if passport["content"]["base_passport"]["content"]["protocol_scientific_id"] != protocol["scientific_id"]:
        raise ValueError("Passport protocol binding differs")
    return dict(declarations=len(documents), parent_preserved=True, approved_methodological_decisions=9,
                D06="PENDING_JUSTIFICATION", protocol_version=protocol["protocol_version"],
                scientific_id=protocol["scientific_id"], lifecycle="DRAFT_PENDING_APPROVAL",
                protected_engines=len(protocol["content"]["engine_hashes"]), sporting_payload_downloads=0, scientific_runs=0)


if __name__ == "__main__":
    print(json.dumps(validate_review(), indent=2))
