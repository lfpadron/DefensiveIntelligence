"""Evidence-based eligibility and non-destructive catalog anomaly detection."""
from __future__ import annotations

import json
from pathlib import Path

from .catalog import KINDS, remote_status

ELIGIBILITY_STATES = ("Confirmed", "Excluded", "Unverified")


def load_eligibility(path: Path) -> dict:
    """Explicit JSON config; confirmation/exclusion requires an evidence reference."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("matches"), dict):
        raise ValueError("Eligibility config must contain a matches object")
    for mid, value in data["matches"].items():
        if not isinstance(value, dict) or value.get("status") not in ELIGIBILITY_STATES:
            raise ValueError(f"Invalid eligibility status for {mid}")
        evidence = value.get("evidence", "")
        if not isinstance(evidence, str) or (value["status"] != "Unverified" and not evidence.strip()):
            raise ValueError(f"Evidence is required for {mid}")
    return data["matches"]


def audit_catalog(matches: list[dict], manifest: dict, tree: dict, eligibility: dict | None = None) -> list[dict]:
    rows = []
    for match in matches:
        mid = str(match.get("id", ""))
        config = (eligibility or {}).get(mid, {})
        state = config.get("status", "Unverified")
        evidence = config.get("evidence", "")
        if state not in ELIGIBILITY_STATES or (state != "Unverified" and not str(evidence).strip()):
            raise ValueError(f"Eligibility for {mid} lacks a valid status/evidence")
        # Match metadata alone is not evidence that match play data exists.
        available = [kind for kind in KINDS if kind != "match" and remote_status(mid, kind, manifest, tree) is True]
        anomaly = match.get("status") == "not_started" and bool(available)
        rows.append({"ID": mid, "Original status": match.get("status", ""),
                     "Eligibility": state, "Eligibility evidence": evidence,
                     "Audit status": "WARNING" if anomaly else "PASS",
                     "Anomaly": "not_started_with_data" if anomaly else "",
                     "Detail": "Review required: not_started with available play data" if anomaly else "No implemented anomaly rule triggered",
                     "Available play data": ", ".join(available)})
    return rows
