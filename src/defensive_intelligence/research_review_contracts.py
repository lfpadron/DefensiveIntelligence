"""Additive F4.1R review declarations; no acquisition or scientific execution.

The original schema/validator and 0.1.0-draft remain immutable. Review schema 1.1.0
adds decisions, source verification, inference gates and an incomplete passport.
"""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlparse

from .research_contracts import scientific_id, validate as validate_original

VERSION = "1.1.0"
DECISIONS = {"APPROVED", "APPROVED_WITH_ADJUSTMENTS", "PENDING_JUSTIFICATION"}
VERIFICATION = {"VERIFIED_DOCUMENTARY", "PARTIALLY_VERIFIED", "PENDING_CONFIRMATION", "UNVERIFIED", "CONFLICTING_OFFICIAL_STATEMENTS"}
FOLLOWUP = {"opponent_possession_lost", "phase_ended", "play_interrupted", "period_ended",
            "epv_missing", "tracking_missing", "discontinuity", "complete_followup"}
FIELDS = {
    "methodological_decisions": ("parent_protocol_id", "parent_version", "user_record", "revised_protocol_reference", "decisions", "scope"),
    "source_verification": ("consultation_date", "scientific_pins", "documents", "claims", "provider_questions", "payload_downloads"),
    "eligibility_matrix": ("competition", "dataset_scope", "rows", "limitations"),
    "epv_semantics": ("fields", "model_semantics", "unresolved", "inference_restrictions"),
    "requirements_matrix": ("axes", "requirements", "pathways", "execution_authorized"),
    "acquisition_review": ("items", "priority_rule", "execution_authorized", "source_verification_reference"),
    "review_passport": ("base_passport", "source_verification_reference", "inference_restrictions", "methodological_decisions_reference", "followup_ledger"),
    "approval_request": ("parent_protocol_id", "revised_protocol_id", "revised_version", "methodological_decision_id", "approval", "approval_scope", "outstanding_conditions", "execution_authorized", "acquisition_authorized"),
    "amendment_record": ("parent_scientific_id", "parent_version", "new_scientific_id", "new_version", "changed_fields", "reason", "knowledge_status", "decision_record_id"),
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def fields(value: Any, names: tuple[str, ...], label: str) -> None:
    require(isinstance(value, dict) and all(k in value for k in names), label + " has missing fields")


def identifier(value: Any) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def official_url(url: Any) -> bool:
    if not isinstance(url, str):
        return False
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.username or parsed.password:
        return False
    host = parsed.hostname or ""
    if host in {"pysport.org", "pretalx.pysport.org", "skillcorner.com", "www.skillcorner.com", "landing.skillcorner.com", "skillcorner.github.io", "skillcorner.crunch.help"}:
        return True
    return any(host == domain and (parsed.path == prefix.rstrip("/") or parsed.path.startswith(prefix.rstrip("/") + "/")) for domain, prefix in (
        ("github.com", "/SkillCorner/opendata"), ("api.github.com", "/repos/SkillCorner/opendata/"),
        ("raw.githubusercontent.com", "/SkillCorner/opendata/"), ("huggingface.co", "/datasets/SkillCorner/opendata-bodypose"),
        ("huggingface.co", "/api/datasets/SkillCorner/opendata-bodypose")))


def portable(value: Any) -> None:
    if isinstance(value, dict):
        for v in value.values(): portable(v)
    elif isinstance(value, list):
        for v in value: portable(v)
    elif isinstance(value, str):
        require(not re.match(r"^(?:[A-Za-z]:[\\/]|/|\\\\|file:)", value), "Absolute path is not portable")


def declaration(kind: str, content: dict[str, Any], *, synthetic: bool = False,
                protocol_version: str = "0.2.0-draft") -> dict[str, Any]:
    result = dict(schema_version=VERSION, kind=kind, protocol_version=protocol_version,
                  synthetic=synthetic, content=content)
    result["scientific_id"] = scientific_id(result)
    validate(result)
    return result


def validate_followup(ledger: dict[str, Any]) -> None:
    fields(ledger, ("unit", "assessed", "categories", "exclusive_first_exit", "overlap_allowed", "scientific_status"), "Follow-up ledger")
    require(set(ledger["categories"]) == FOLLOWUP, "All eight follow-up categories must remain separate")
    require(ledger["overlap_allowed"] is True, "Follow-up causes can overlap")
    require(ledger["scientific_status"] == "NOT_EVALUATED", "F4.1R cannot evaluate follow-up")
    require(ledger["assessed"] is None and all(v is None for v in ledger["categories"].values()), "Review ledger cannot invent counts")
    require(ledger["exclusive_first_exit"] is None, "Review ledger cannot invent event order")


def _content(kind: str, c: dict[str, Any], d: dict[str, Any]) -> None:
    if kind == "methodological_decisions":
        require(identifier(c["parent_protocol_id"]), "Decision record requires original protocol identity")
        fields(c["user_record"], ("approval_date", "source_sha256", "provenance", "exact_restriction"), "User record")
        require(identifier(c["user_record"]["source_sha256"]), "User record needs traceable attachment checksum")
        rows = c["decisions"]
        require(len(rows) == 10 and {r["decision_id"] for r in rows} == {f"D{i:02d}" for i in range(1, 11)}, "D01-D10 must appear exactly once")
        for row in rows:
            fields(row, ("decision_id", "original_proposal", "methodological_recommendation", "approved_adjustments", "user_decision", "approval_date", "remaining_conditions", "required_evidence", "execution_restrictions"), "Decision")
            require(row["user_decision"] in DECISIONS, "Unknown user decision")
            if row["decision_id"] == "D06":
                require(row["user_decision"] == "PENDING_JUSTIFICATION" and row["approval_date"] is None, "D06 is not approved")
            else:
                require(row["user_decision"] != "PENDING_JUSTIFICATION" and row["approval_date"] == c["user_record"]["approval_date"], "Approved decision/date must match user record")
            require(bool(row["remaining_conditions"]) and bool(row["execution_restrictions"]), "Method approval cannot remove execution boundaries")
        require(c["scope"] == "METHODOLOGICAL_DECISIONS_ONLY_NOT_REVISED_PROTOCOL_APPROVAL", "Method approval is not protocol freeze")
    elif kind == "source_verification":
        require(type(c["payload_downloads"]) is int and c["payload_downloads"] == 0, "Sporting payload acquisition is not authorized")
        ids = []
        for row in c["documents"]:
            fields(row, ("source_id", "url", "consulted_at", "revision_or_version", "verification_status", "excerpt", "sha256", "limitations"), "Source document")
            require(official_url(row["url"]), "Only official sources can verify claims")
            require(row["verification_status"] in VERIFICATION, "Unknown source status")
            require(row["sha256"] is None or identifier(row["sha256"]), "Invalid documentation checksum")
            require(len(row["excerpt"].split()) <= 25, "Keep excerpts brief")
            ids.append(row["source_id"])
        require(len(ids) == len(set(ids)), "Duplicate source identity")
        for claim in c["claims"]:
            fields(claim, ("claim_id", "statement", "status", "source_ids", "scope", "limitations"), "Verified claim")
            require(claim["status"] in VERIFICATION and bool(claim["source_ids"]) and set(claim["source_ids"]) <= set(ids), "Claim lacks official evidence")
    elif kind == "eligibility_matrix":
        for row in c["rows"]:
            fields(row, ("match_id", "catalog_cohort", "products", "dataset_scope", "match_revision_eligibility", "evidence", "scientific_evaluability"), "Eligibility row")
            require(row["scientific_evaluability"] == "NOT_EVALUATED", "Availability is not scientific evaluability")
            require(row["match_revision_eligibility"] in {"UNVERIFIED", "PENDING_CONFIRMATION"}, "No explicit per-match/revision certification was obtained")
    elif kind == "epv_semantics":
        for row in c["fields"]:
            fields(row, ("field", "meaning", "team_perspective", "temporal_attribution", "availability", "scale_status", "source_ids", "limitations"), "EPV field")
            require(row["scale_status"] == "PINNED_CSV_ENCODING_PENDING_CONFIRMATION", "Current model description cannot certify historical CSV encoding")
        require(bool(c["unresolved"]) and bool(c["inference_restrictions"]), "EPV restrictions must remain explicit")
    elif kind == "requirements_matrix":
        require(set(c["axes"]) == {"mathematical_evaluability", "observation_coverage", "population_representativeness", "practical_relevance", "independent_cluster_adequacy", "statistical_inference_feasibility"}, "D06 axes must remain separate")
        require(c["execution_authorized"] is False, "Review cannot authorize execution")
        for row in c["requirements"]:
            fields(row, ("requirement_id", "axis", "status", "criterion", "source", "numeric_scientific_margin"), "Requirement")
            require(row["axis"] in c["axes"], "Unknown requirement axis")
            require(row["numeric_scientific_margin"] is None, "D06 numerical criteria cannot be invented")
        for row in c["pathways"]:
            fields(row, ("pathway_id", "hypotheses", "mode", "status", "blocking_requirements", "nonblocking_limits", "required_authorization"), "Execution pathway")
            require(row["mode"] in {"DESCRIPTIVE", "INFERENTIAL", "HYPOTHETICAL_REFERENCE"}, "Unknown pathway")
            if row["mode"] == "INFERENTIAL":
                require(row["status"] == "BLOCKED_PENDING_JUSTIFICATION" and bool(row["blocking_requirements"]), "Unjustified inference must stay blocked")
    elif kind == "acquisition_review":
        require(c["execution_authorized"] is False, "No acquisition authorization")
        for row in c["items"]:
            fields(row, ("match_id", "product", "revision", "eligibility", "required_hypotheses", "payload_size_bytes", "checksum", "local_availability", "quality_requirements", "estimated_resources", "acquisition_priority", "authorization_status", "source_path"), "Acquisition proposal")
            require(row["authorization_status"] == "NOT_AUTHORIZED", "Metadata review cannot authorize a file download")
            size = row["payload_size_bytes"]
            require(size is None or type(size) is int and size > 0, "Invalid payload size")
            check = row["checksum"]
            require(check.get("algorithm") in {"sha256", "git_blob_sha1"}, "Unknown checksum algorithm")
            require(isinstance(check.get("value"), str) and bool(re.fullmatch(
                r"[0-9a-f]{64}" if check["algorithm"] == "sha256" else r"[0-9a-f]{40}", check["value"])), "Invalid checksum encoding")
            if row["product"] == "XY_tracking" and size is not None:
                require(size > 1024 and row["checksum"].get("algorithm") == "sha256" and
                        row["checksum"].get("verification") in {"DECLARED_LFS_METADATA_ONLY", "LOCAL_HISTORICAL_HASH_VERIFIED"}, "LFS pointer is not sporting payload verification")
    elif kind == "review_passport":
        validate_original(c["base_passport"])
        require(c["base_passport"]["synthetic"] == d["synthetic"], "Synthetic/real passport mismatch")
        require(c["base_passport"]["protocol_version"] == d["protocol_version"], "Passport protocol versions differ")
        require(c["base_passport"]["content"]["status"]["execution"] == "NOT_EVALUATED", "No F4.1R real or synthetic result execution")
        require(identifier(c["source_verification_reference"]["scientific_id"]) and
                identifier(c["methodological_decisions_reference"]["scientific_id"]), "Passport needs exact review references")
        require(c["inference_restrictions"].get("execution_authorized") is False and
                c["inference_restrictions"].get("D06") == "PENDING_JUSTIFICATION", "Passport must retain inference restrictions")
        validate_followup(c["followup_ledger"])
    elif kind == "approval_request":
        require(all(identifier(c[k]) for k in ("parent_protocol_id", "revised_protocol_id", "methodological_decision_id")), "Approval proposal needs exact identities")
        require(c["approval"] is None, "Do not invent definitive protocol approval")
        require(c["execution_authorized"] is False and c["acquisition_authorized"] is False, "Approval proposal cannot authorize next phase")
        require(c["revised_version"] == d["protocol_version"] and bool(c["outstanding_conditions"]), "Approval request/version mismatch")
    elif kind == "amendment_record":
        require(all(identifier(c[k]) for k in ("parent_scientific_id", "new_scientific_id", "decision_record_id")), "Amendment needs exact identities")
        require(c["parent_version"] != c["new_version"] == d["protocol_version"], "Amendment version mismatch")
        require(c["knowledge_status"] == "HISTORICAL_EXPLORATORY_KNOWN" and bool(c["changed_fields"]) and bool(c["reason"]), "Disclose historical knowledge and amendment reason")


def validate(d: dict[str, Any]) -> None:
    if d.get("schema_version") == "1.0.0":
        validate_original(d)
        return
    names = ("schema_version", "kind", "protocol_version", "synthetic", "content", "scientific_id")
    fields(d, names, "Review declaration")
    require(set(d) == set(names) and d["schema_version"] == VERSION, "Unsupported review envelope")
    require(d["kind"] in FIELDS and d["protocol_version"] == "0.2.0-draft" and type(d["synthetic"]) is bool, "Unsupported review kind/version")
    require(scientific_id(d) == d["scientific_id"], "Review identity differs")
    portable(d)
    fields(d["content"], FIELDS[d["kind"]], "Review content")
    require(set(d["content"]) == set(FIELDS[d["kind"]]), "Unknown review field")
    _content(d["kind"], d["content"], d)


def verify_review_links(protocol: dict[str, Any], parent: dict[str, Any], decisions: dict[str, Any],
                        approval: dict[str, Any], amendment: dict[str, Any]) -> None:
    from .research_contracts import verify_amendment
    for d in (protocol, parent, decisions, approval, amendment): validate(d)
    verify_amendment(protocol, parent)
    require(protocol["content"]["approval"] is None and protocol["content"]["lifecycle"] == "DRAFT_PENDING_APPROVAL", "Revised protocol must remain unfrozen")
    p, old, dr = protocol["scientific_id"], parent["scientific_id"], decisions["scientific_id"]
    require(decisions["content"]["parent_protocol_id"] == old, "Decisions bind a different original draft")
    require(decisions["content"]["revised_protocol_reference"]["version"] == protocol["protocol_version"], "Decision target version differs")
    a, m = approval["content"], amendment["content"]
    require((a["parent_protocol_id"], a["revised_protocol_id"], a["methodological_decision_id"]) == (old, p, dr), "Approval request binds different declarations")
    require((m["parent_scientific_id"], m["new_scientific_id"], m["decision_record_id"]) == (old, p, dr), "Amendment bridge differs")


def json_schema() -> dict[str, Any]:
    return {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "urn:defensive-intelligence:research-review:1.1.0",
        "title": "F4.1R review declaration, structural schema", "type": "object", "additionalProperties": False,
        "required": ["schema_version", "kind", "protocol_version", "synthetic", "content", "scientific_id"],
        "properties": {"schema_version": {"const": VERSION}, "kind": {"enum": list(FIELDS)}, "protocol_version": {"const": "0.2.0-draft"},
            "synthetic": {"type": "boolean"}, "scientific_id": {"type": "string", "pattern": "^[0-9a-f]{64}$"}, "content": {"type": "object"}},
        "allOf": [{"if": {"properties": {"kind": {"const": k}}}, "then": {"properties": {"content": {
            "type": "object", "additionalProperties": False, "required": list(v), "properties": {n: {} for n in v}}}}} for k, v in FIELDS.items()],
        "$comment": "Use research_review_contracts.validate and verify_review_links for semantic identity, approval, source, authorization and inference invariants. Original 1.0.0 declarations remain valid and unchanged."}
