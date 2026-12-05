"""F4.1 declarations only: no estimator, downloader, engine runner or UI.

Validate the published 1.0.0 contract dialect, not arbitrary JSON Schema.
Scientific identities include the complete declaration, never runtime metadata.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path, PurePosixPath
from typing import Any

from .artifact_contracts import ArtifactReference
from .episode_runtime import digest

SCHEMA_VERSION = "1.0.0"
STATES = {"SUPPORTED", "CONTRADICTED", "INCONCLUSIVE", "INSUFFICIENT_DATA",
          "REQUIRED_DATA_MISSING", "NOT_IDENTIFIABLE", "NOT_EVALUATED"}
FEASIBILITY = {"NOT_ASSESSED", "FEASIBLE", "LIMITED", "INSUFFICIENT_DATA",
               "REQUIRED_DATA_MISSING", "NOT_IDENTIFIABLE"}
EXECUTION = {"NOT_EVALUATED", "PLANNED", "RUNNING", "COMPLETE", "FAILED", "CANCELLED"}
UNCERTAINTY = {"CONFIDENCE_INTERVAL", "SENSITIVITY_RANGE", "MEASUREMENT_ERROR_ESTIMATE",
               "COVERAGE_PROPORTION", "PREDICTION_INTERVAL", "UNQUANTIFIABLE"}
CENSOR_REASONS = {"selection_end", "source_end", "period_end", "discontinuity"}
FIELDS = {
    "protocol": ("protocol_id", "lifecycle", "approval", "registry_path", "source_pins",
                 "engine_hashes", "parameters", "amendment", "approval_decisions"),
    "registry": ("protocol_id", "hypotheses"),
    "variable_dictionary": ("variables",),
    "source_inventory": ("sources", "count_claims", "pending_checks"),
    "issue_map": ("issues",),
    "acquisition_plan": ("execution_authorized", "items", "priorities"),
    "flow": ("unit", "population", "stages", "excluded_reasons", "censored_count",
             "cluster_counts", "independent_units", "independence_justification"),
    "gap": ("gaps",),
    "passport": ("passport_id", "research_question_id", "hypothesis_id", "protocol_id",
                 "protocol_scientific_id", "data_foundation", "selection", "effective_sample",
                 "method", "configuration", "status", "result_references", "effects",
                 "uncertainty", "sensitivity", "quality", "censoring", "limitations",
                 "data_gaps", "improvement_plan", "practical_application", "workbench_references",
                 "reproducibility_manifest"),
}
HYPOTHESIS_FIELDS = ("research_question_id", "hypothesis_id", "research_question", "statement",
    "research_status", "priority", "analysis_role", "target_population", "required_data",
    "unit", "variables", "estimand", "comparator", "inclusion", "exclusion", "analysis_plan",
    "uncertainty", "sensitivity", "conclusion_rules", "known_limits", "status")
GAP_FIELDS = ("gap_id", "research_question_id", "hypotheses", "required_variable", "available_proxy",
    "missing_data", "coverage_limits", "measurement_limits", "synchronization_limits",
    "design_limits", "additional_evidence", "acquisition_proposal", "expected_benefit",
    "residual_limits", "category")


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _fields(value: Any, names: tuple[str, ...], label: str) -> None:
    _require(isinstance(value, dict), label + " must be an object")
    _require(all(k in value for k in names), label + " has missing fields")


def scientific_id(document: dict[str, Any]) -> str:
    """Stable UTF-8 canonical JSON; reject NaN/Infinity rather than fabricate data."""
    identity = {k: v for k, v in document.items() if k not in ("scientific_id", "runtime_metadata")}
    raw = json.dumps(identity, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def declaration(kind: str, content: dict[str, Any], *, synthetic: bool = False,
                protocol_version: str = "0.1.0-draft") -> dict[str, Any]:
    result = dict(schema_version=SCHEMA_VERSION, kind=kind, protocol_version=protocol_version,
                  synthetic=synthetic, content=content)
    result["scientific_id"] = scientific_id(result)
    validate(result)
    return result


def _portable(value: Any) -> None:
    if isinstance(value, dict):
        for item in value.values():
            _portable(item)
    elif isinstance(value, list):
        for item in value:
            _portable(item)
    elif isinstance(value, str):
        _require(not re.match(r"^(?:[A-Za-z]:[\\/]|/|\\\\|file:)", value), "Absolute filesystem location forbidden")


def validate_reference(value: dict[str, Any]) -> None:
    _fields(value, ("artifact_id", "sha256", "logical_path", "provenance", "version"), "ArtifactReference")
    _require(set(value) == {"artifact_id", "sha256", "logical_path", "provenance", "version"}, "Unknown reference field")
    path = value["logical_path"]
    _require(isinstance(path, str) and bool(path) and path != ".", "Empty logical path")
    p = PurePosixPath(path)
    _require(not p.is_absolute() and ".." not in p.parts and ":" not in path and "\\" not in path,
             "Unsafe logical path")
    _require(bool(re.fullmatch(r"[0-9a-f]{64}", value["sha256"])), "Invalid checksum")
    expected = {k: value[k] for k in ("version", "sha256", "logical_path", "provenance")}
    _require(value["version"] == "2.0.0" and digest(expected) == value["artifact_id"], "Artifact identity differs")
    _portable(value)


def resolve_reference(value: dict[str, Any], data_root: Path) -> Path:
    validate_reference(value)
    return ArtifactReference(**value).resolve(data_root)


def validate_status(status: dict[str, Any]) -> None:
    _fields(status, ("data_feasibility", "execution", "conclusion", "summary_state", "basis"), "Status")
    f, e, c, s = (status[k] for k in ("data_feasibility", "execution", "conclusion", "summary_state"))
    _require(f in FEASIBILITY and e in EXECUTION and c in STATES and s in STATES, "Unknown scientific state")
    _require(c in {"SUPPORTED", "CONTRADICTED", "INCONCLUSIVE", "NOT_EVALUATED"}, "Feasibility is not a conclusion")
    if c != "NOT_EVALUATED":
        _require(e == "COMPLETE" and f in {"FEASIBLE", "LIMITED"}, "Conclusion needs completed, evaluable evidence")
        _require(s == c and bool(status["basis"]), "Conclusion needs an explicit basis")
    else:
        expected = f if f in {"INSUFFICIENT_DATA", "REQUIRED_DATA_MISSING", "NOT_IDENTIFIABLE"} else "NOT_EVALUATED"
        _require(s == expected, "Summary conflates feasibility and conclusion")
    if c in {"SUPPORTED", "CONTRADICTED"}:
        basis = status["basis"]
        _fields(basis, ("effect_interpretation", "practical_criterion", "uncertainty_assessment",
                        "assumption_review", "multiplicity_review", "limitations"), "Conclusion basis")
        _require(all(bool(basis[k]) for k in basis), "Empty conclusion basis")


def validate_uncertainty(item: dict[str, Any]) -> None:
    _fields(item, ("kind", "status", "value", "unit", "method", "assumptions", "limitations"), "Uncertainty")
    _require(item["kind"] in UNCERTAINTY, "Unknown uncertainty kind")
    _require(item["status"] in {"PENDING", "AVAILABLE", "UNQUANTIFIABLE"}, "Unknown uncertainty status")
    _require(item["status"] == "AVAILABLE" or item["value"] is None, "Pending uncertainty has a value")
    if item["status"] == "AVAILABLE":
        _require(item["value"] is not None and bool(item["method"]) and bool(item["assumptions"]), "Uncertainty lacks method")
        value = item["value"]
        if item["kind"] in {"CONFIDENCE_INTERVAL", "PREDICTION_INTERVAL", "SENSITIVITY_RANGE"}:
            _require(isinstance(value, list) and len(value) == 2 and
                     all(type(x) in (int, float) for x in value) and value[0] <= value[1], "Invalid interval bounds")
        elif item["kind"] == "COVERAGE_PROPORTION":
            _require(type(value) in (int, float) and 0 <= value <= 1, "Invalid coverage proportion")
            _fields(item, ("numerator", "denominator"), "Coverage denominator")
            _require(type(item["numerator"]) is int and type(item["denominator"]) is int and
                     0 <= item["numerator"] <= item["denominator"] and item["denominator"] > 0 and
                     abs(value - item["numerator"] / item["denominator"]) <= 1e-12, "Coverage counts disagree")
        elif item["kind"] == "MEASUREMENT_ERROR_ESTIMATE":
            _require(type(value) in (int, float) and value >= 0, "Invalid measurement error estimate")
    if item["kind"] in {"CONFIDENCE_INTERVAL", "PREDICTION_INTERVAL"} and item["status"] == "AVAILABLE":
        _require(isinstance(item.get("level"), (int, float)) and not isinstance(item.get("level"), bool)
                 and 0 < item["level"] < 1, "Interval needs a probability level")
        _require(bool(item.get("sampling_unit")), "Statistical interval needs sampling units")
    else:
        _require("level" not in item, "Sensitivity/measurement/coverage is not a confidence level")
    if item["kind"] == "UNQUANTIFIABLE":
        _require(item["value"] is None and item["status"] == "UNQUANTIFIABLE", "Unquantifiable cannot have a value")


def validate_censoring(item: dict[str, Any]) -> None:
    _fields(item, ("status", "reasons", "observed_until_seconds", "recovery_observed", "onset_uncertain"), "Censoring")
    _require(item["status"] in {"NOT_ASSESSED", "COMPLETE_FOLLOWUP", "CENSORED"}, "Unknown censoring status")
    _require(isinstance(item["reasons"], list) and set(item["reasons"]) <= CENSOR_REASONS, "Unknown censoring reason")
    _require((item["status"] == "CENSORED") == bool(item["reasons"]), "Censoring reasons inconsistent")
    _require(item["recovery_observed"] is None or type(item["recovery_observed"]) is bool, "Recovery observation must be nullable boolean")
    t = item["observed_until_seconds"]
    _require(t is None or (type(t) in (int, float) and t >= 0), "Invalid follow-up duration")
    _require(type(item["onset_uncertain"]) is bool, "Onset uncertainty must be explicit")
    if item["status"] == "NOT_ASSESSED":
        _require(t is None and item["recovery_observed"] is None, "Unassessed censoring invents follow-up")
    _require("time_to_recovery" not in item, "Recovery times belong to evaluated effects, never censoring placeholders")


def _count(value: Any) -> bool:
    return value is None or (type(value) is int and value >= 0)


def validate_flow(flow: dict[str, Any]) -> None:
    _fields(flow, FIELDS["flow"], "Flow")
    _require(flow["unit"] in {"match", "episode", "player_event", "candidate", "candidate_pair", "frame", "joint"}, "Unknown flow unit")
    _require(isinstance(flow["population"], str) and bool(flow["population"]), "Flow needs a population")
    stages = flow["stages"]
    _fields(stages, ("assessed", "included", "excluded", "jointly_evaluable"), "Flow stages")
    _require(all(_count(v) for v in stages.values()), "Counts must be nonnegative integers or null")
    assessed, included, excluded, joint = (stages[k] for k in ("assessed", "included", "excluded", "jointly_evaluable"))
    if None not in (assessed, included, excluded):
        _require(included + excluded == assessed, "Included and primary exclusions must partition assessed units")
    if included is not None and joint is not None:
        _require(joint <= included, "Jointly evaluable exceeds included")
    _require(isinstance(flow["excluded_reasons"], dict) and all(_count(n) for n in flow["excluded_reasons"].values()), "Invalid exclusion ledger")
    reasons = list(flow["excluded_reasons"].values())
    if excluded is not None and all(n is not None for n in reasons):
        _require(sum(reasons) == excluded, "Primary reason counts must partition excluded units")
    censored = flow["censored_count"]
    _require(_count(censored), "Invalid censoring count")
    if included is not None and censored is not None:
        _require(censored <= included, "Censored is a subset, not an additional exclusion stage")
    _require(isinstance(flow["cluster_counts"], dict) and all(_count(n) for n in flow["cluster_counts"].values()), "Invalid cluster counts")
    n = flow["independent_units"]
    _require(_count(n), "Invalid independent N")
    if n is not None:
        _require(bool(flow["independence_justification"]), "Independent N requires justification")
        _require(flow["unit"] not in {"frame", "joint"}, "Frames/joints cannot be independent replicates")
        if joint is not None:
            _require(n <= joint, "Independent units exceed jointly evaluable observations")


def _validate_content(kind: str, content: dict[str, Any], document: dict[str, Any]) -> None:
    if kind == "registry":
        rows = content["hypotheses"]
        _require(isinstance(rows, list) and len(rows) > 0, "Empty hypothesis registry")
        ids = []
        for row in rows:
            _fields(row, HYPOTHESIS_FIELDS, "Hypothesis")
            _require(all(isinstance(row[k], str) and bool(row[k]) for k in
                         ("research_question_id", "hypothesis_id", "research_question", "statement", "target_population", "unit", "estimand", "comparator", "analysis_plan")), "Empty hypothesis definition")
            _require(all(isinstance(row[k], list) and bool(row[k]) for k in
                         ("required_data", "variables", "inclusion", "exclusion", "sensitivity", "known_limits")), "Hypothesis needs explicit design requirements")
            ids.append(row["hypothesis_id"])
            _require(row["priority"] in {"PRIMARY", "SECONDARY"}, "Unknown hypothesis priority")
            _require(row["analysis_role"] in {"EXPLORATORY", "CONFIRMATORY", "METHODOLOGICAL"}, "Unknown hypothesis role")
            validate_status(row["status"])
            if not document["synthetic"]:
                _require(row["status"]["execution"] == "NOT_EVALUATED", "F4.1 real hypotheses cannot be executed")
        _require(len(ids) == len(set(ids)), "Duplicate hypothesis identity")
    elif kind == "protocol":
        _require(content["lifecycle"] in {"DRAFT_PENDING_APPROVAL", "APPROVED_FROZEN"}, "Unknown protocol lifecycle")
        approval = content["approval"]
        if content["lifecycle"] == "DRAFT_PENDING_APPROVAL":
            _require(approval is None, "Draft cannot claim approval")
        else:
            _fields(approval, ("approved_declaration_id", "decision_record", "approved_version"), "Approval")
            _require(approval["approved_version"] == document["protocol_version"] and bool(approval["decision_record"]), "Approval/version mismatch")
            _require(bool(re.fullmatch(r"[0-9a-f]{64}", approval["approved_declaration_id"])), "Approval needs the exact draft identity")
        amendment = content["amendment"]
        if amendment is not None:
            _fields(amendment, ("parent_id", "parent_version", "reason", "changes", "knowledge_status"), "Amendment")
            _require(amendment["parent_version"] != document["protocol_version"], "Amendment must change version")
            _require(amendment["knowledge_status"] in {"PRE_RESULTS", "HISTORICAL_EXPLORATORY_KNOWN", "POST_RESULTS"}, "Unknown amendment knowledge")
            _require(bool(re.fullmatch(r"[0-9a-f]{64}", amendment["parent_id"])) and bool(amendment["reason"]) and bool(amendment["changes"]), "Incomplete amendment")
    elif kind == "flow":
        validate_flow(content)
    elif kind == "passport":
        _require(bool(re.fullmatch(r"[0-9a-f]{64}", content["protocol_scientific_id"])), "Passport needs exact protocol identity")
        _require(all(isinstance(content[k], list) for k in ("result_references", "workbench_references", "uncertainty", "sensitivity", "limitations", "data_gaps")), "Passport collection must be a list")
        _fields(content["data_foundation"], ("source_references", "eligibility", "scope"), "Data foundation")
        for ref in content["data_foundation"]["source_references"]:
            validate_reference(ref)
        _fields(content["selection"], ("population", "inclusion", "exclusion", "anchor", "xy_frame", "pose_frame", "period"), "Passport selection")
        validate_status(content["status"])
        for item in content["uncertainty"]:
            validate_uncertainty(item)
        for item in content["sensitivity"]:
            validate_uncertainty(item)
            _require(item["kind"] == "SENSITIVITY_RANGE", "Sensitivity must be typed separately")
        validate_censoring(content["censoring"])
        if content["effective_sample"] is not None:
            validate_flow(content["effective_sample"])
        for ref in content["result_references"] + content["workbench_references"]:
            validate_reference(ref)
        if content["status"]["execution"] != "COMPLETE":
            _require(content["effects"] is None and not content["result_references"], "Unevaluated passport invents results")
            _require(all(x["value"] is None for x in content["uncertainty"] + content["sensitivity"]), "Unevaluated passport invents estimates")
        if content["status"]["conclusion"] in {"SUPPORTED", "CONTRADICTED"}:
            _require(content["effects"] is not None and bool(content["result_references"]), "Conclusion needs traceable results")
        if not document["synthetic"]:
            _require(content["status"]["execution"] == "NOT_EVALUATED", "F4.1 cannot contain newly evaluated real passports")
    elif kind == "gap":
        ids = []
        for row in content["gaps"]:
            _fields(row, GAP_FIELDS, "Data gap")
            _require(row["category"] in {"existing_data", "more_observations", "better_precision", "new_variables", "different_design"}, "Unknown gap category")
            _require(bool(row["residual_limits"]), "More data cannot erase residual limitations")
            ids.append(row["gap_id"])
        _require(bool(ids) and len(ids) == len(set(ids)), "Empty or duplicate gaps")
    elif kind == "acquisition_plan":
        _require(content["execution_authorized"] is False, "F4.1 does not authorize acquisition")
        for row in content["items"]:
            _fields(row, ("match_id", "product", "source_revision", "path", "availability",
                          "expected_size_bytes", "checksum", "hypotheses", "eligibility", "local_availability",
                          "quality_requirements", "resource_requirements"), "Acquisition item")
            _require(row["eligibility"] == "Unverified", "F4.1 cannot certify Cup eligibility")
            _require(_count(row["expected_size_bytes"]), "Invalid declared size")
    elif kind == "issue_map":
        rows = content["issues"]
        _require({r["issue_id"] for r in rows} == {f"SCI-{i:03d}" for i in range(1, 24)} and len(rows) == 23, "Incomplete SCI map")
        for row in rows:
            _fields(row, ("issue_id", "status", "hypotheses", "variables", "historical_evidence", "risk", "mitigation", "residual_limit", "exclusion", "future_research"), "Scientific issue")
            _require(row["status"] == "OPEN", "Protocol design cannot resolve historical issues")
    elif kind == "variable_dictionary":
        for row in content["variables"]:
            _fields(row, ("variable_id", "construct", "source", "operationalization", "unit", "missing_rule", "time_rule", "limitations"), "Variable")
    elif kind == "source_inventory":
        _require(bool(content["sources"]) and bool(content["pending_checks"]), "Source evidence must expose unresolved checks")
        for row in content["count_claims"]:
            _fields(row, ("claim", "count", "status", "unit"), "Source count claim")
            _require(_count(row["count"]), "Invalid source count")


def validate(document: dict[str, Any]) -> None:
    required = ("schema_version", "kind", "protocol_version", "synthetic", "content", "scientific_id")
    _fields(document, required, "Declaration")
    _require(set(document) <= set(required) | {"runtime_metadata"}, "Unknown envelope field")
    _require(document["schema_version"] == SCHEMA_VERSION, "Unsupported schema version")
    _require(bool(re.fullmatch(r"\d+\.\d+\.\d+(?:-[a-z0-9.]+)?", document["protocol_version"])), "Invalid protocol version")
    _require(type(document["synthetic"]) is bool and document["kind"] in FIELDS, "Invalid declaration kind or synthetic marker")
    _require(scientific_id(document) == document["scientific_id"], "Scientific identity differs")
    if "runtime_metadata" in document:
        _require(isinstance(document["runtime_metadata"], dict) and
                 set(document["runtime_metadata"]) <= {"profile", "worker_count", "elapsed_seconds", "run_id"}, "Runtime metadata cannot hide scientific configuration")
    _portable(document)
    content = document["content"]
    _fields(content, FIELDS[document["kind"]], "Content")
    _require(set(content) == set(FIELDS[document["kind"]]), "Unknown content field")
    _validate_content(document["kind"], content, document)


def verify_approval(frozen: dict[str, Any], approved_draft: dict[str, Any]) -> None:
    """Check external approval binds the exact proposal; never grant approval here."""
    validate(frozen)
    validate(approved_draft)
    _require(frozen["kind"] == approved_draft["kind"] == "protocol", "Approval needs protocols")
    _require(frozen["synthetic"] == approved_draft["synthetic"], "Synthetic evidence cannot approve a real proposal")
    _require(frozen["content"]["lifecycle"] == "APPROVED_FROZEN" and
             approved_draft["content"]["lifecycle"] == "DRAFT_PENDING_APPROVAL", "Approval needs the draft and frozen declarations")
    _require(frozen["content"]["approval"]["approved_declaration_id"] == approved_draft["scientific_id"], "Approval binds a different proposal")
    left = {k: v for k, v in frozen["content"].items() if k not in ("approval", "lifecycle")}
    right = {k: v for k, v in approved_draft["content"].items() if k not in ("approval", "lifecycle")}
    _require(left == right and frozen["protocol_version"] == approved_draft["protocol_version"], "Scientific content changed after approval")


def verify_amendment(child: dict[str, Any], parent: dict[str, Any]) -> None:
    validate(child)
    validate(parent)
    _require(child["kind"] == parent["kind"] == "protocol", "Amendment needs protocols")
    amendment = child["content"]["amendment"]
    _require(amendment is not None and amendment["parent_id"] == parent["scientific_id"] and
             amendment["parent_version"] == parent["protocol_version"], "Amendment parent differs")
    _require(child["content"]["protocol_id"] == parent["content"]["protocol_id"] and
             child["synthetic"] == parent["synthetic"], "Amendment changes protocol family")


def json_schema() -> dict[str, Any]:
    """Structural exchange schema; cross-field semantics are enforced by validate()."""
    return {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "urn:defensive-intelligence:research:1.0.0",
            "title": "F4.1 research declaration envelope", "type": "object", "additionalProperties": False,
            "required": ["schema_version", "kind", "protocol_version", "synthetic", "content", "scientific_id"],
            "properties": {"schema_version": {"const": SCHEMA_VERSION}, "kind": {"enum": list(FIELDS)},
                "protocol_version": {"type": "string", "pattern": r"^\d+\.\d+\.\d+(-[a-z0-9.]+)?$"},
                "synthetic": {"type": "boolean"}, "scientific_id": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
                "content": {"type": "object"}, "runtime_metadata": {"type": "object", "additionalProperties": False,
                    "properties": {k: {} for k in ("profile", "worker_count", "elapsed_seconds", "run_id")}}},
            "allOf": [{"if": {"properties": {"kind": {"const": kind}}},
                       "then": {"properties": {"content": {"type": "object", "additionalProperties": False,
                           "required": list(names), "properties": {name: {} for name in names}}}}} for kind, names in FIELDS.items()],
            "$comment": "Structural schema only. Use research_contracts.validate for scientific state, counts, identity, uncertainty, provenance and approval rules. No statistical or acquisition execution."}
