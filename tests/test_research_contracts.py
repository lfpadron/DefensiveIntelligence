"""Synthetic/offline scientific declarations; no new real-data evaluation."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import socket
import subprocess

import pytest

from defensive_intelligence.artifact_contracts import reference
from defensive_intelligence.research_contracts import (
    declaration, json_schema, resolve_reference, scientific_id, validate,
    validate_censoring, validate_flow, validate_reference, validate_status,
    validate_uncertainty, verify_amendment, verify_approval,
)

PROJECT = Path(__file__).resolve().parents[1]
FIXTURES = PROJECT / "tests" / "fixtures" / "research"
BUNDLE = PROJECT / "research" / "0.1.0-draft"


def load(name):
    return json.loads((FIXTURES / (name + ".json")).read_text(encoding="utf-8"))


def seal(document):
    document["scientific_id"] = scientific_id(document)
    return document


def status(feasibility="NOT_ASSESSED", execution="NOT_EVALUATED", conclusion="NOT_EVALUATED", summary="NOT_EVALUATED"):
    return dict(data_feasibility=feasibility, execution=execution, conclusion=conclusion, summary_state=summary, basis=None)


@pytest.mark.parametrize("name", ["flow", "passport", "protocol"])
def test_explicitly_synthetic_fixtures_validate(name):
    d = load(name)
    assert d["synthetic"] is True
    validate(d)


def test_identity_is_order_independent_and_operational_metadata_is_separate():
    d = load("protocol")
    reverse = dict(reversed(list(d.items())))
    assert scientific_id(reverse) == d["scientific_id"]
    d["runtime_metadata"] = dict(profile="Eco", worker_count=1, elapsed_seconds=2, run_id="synthetic-run")
    validate(d)
    assert scientific_id(d) == reverse["scientific_id"]
    d["content"]["parameters"]["window_seconds"] = 6
    assert scientific_id(d) != reverse["scientific_id"]
    with pytest.raises(ValueError, match="identity"):
        validate(d)


@pytest.mark.parametrize("field,value", [("schema_version", "9.0.0"), ("protocol_version", "v1"), ("kind", "model_runner"), ("synthetic", "false")])
def test_unsupported_version_or_kind_rejected(field, value):
    d = load("protocol"); d[field] = value
    with pytest.raises(ValueError):
        validate(seal(d))


def test_scientific_configuration_cannot_hide_in_runtime_metadata():
    d = load("protocol"); d["runtime_metadata"] = {"window_seconds": 6}
    with pytest.raises(ValueError, match="hide scientific"):
        validate(d)


@pytest.mark.parametrize("field", ["data_foundation", "effective_sample", "censoring", "uncertainty", "protocol_scientific_id"])
def test_passport_required_fields_are_not_implicitly_defaulted(field):
    d = load("passport"); del d["content"][field]
    with pytest.raises(ValueError, match="missing fields"):
        validate(seal(d))


@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
def test_nonfinite_estimates_never_enter_identity(value):
    d = load("passport"); d["content"]["effects"] = value
    with pytest.raises(ValueError):
        scientific_id(d)


@pytest.mark.parametrize("reason", ["INSUFFICIENT_DATA", "REQUIRED_DATA_MISSING", "NOT_IDENTIFIABLE"])
def test_feasibility_limit_preserves_unevaluated_conclusion(reason):
    s = status(feasibility=reason, summary=reason)
    validate_status(s)
    s["conclusion"] = reason
    with pytest.raises(ValueError, match="not a conclusion"):
        validate_status(s)


@pytest.mark.parametrize("execution", ["NOT_EVALUATED", "PLANNED", "RUNNING", "FAILED", "CANCELLED"])
def test_incomplete_execution_cannot_support_hypothesis(execution):
    with pytest.raises(ValueError, match="completed"):
        validate_status(status("FEASIBLE", execution, "SUPPORTED", "SUPPORTED"))


def test_nonsignificance_is_not_a_contradiction_basis():
    s = status("FEASIBLE", "COMPLETE", "CONTRADICTED", "CONTRADICTED")
    s["basis"] = {"p_value": 0.8}
    with pytest.raises(ValueError, match="missing fields"):
        validate_status(s)
    s["basis"] = dict(effect_interpretation="Synthetic effect incompatible with prior interval",
                      practical_criterion="Synthetic prespecified margin", uncertainty_assessment="Synthetic assessment",
                      assumption_review="Synthetic design", multiplicity_review="Synthetic family", limitations=["Synthetic only"])
    validate_status(s)


def test_unknown_summary_and_global_confidence_are_rejected():
    s = status(); s["summary_state"] = "SUCCESS"
    with pytest.raises(ValueError):
        validate_status(s)
    d = load("passport"); d["content"]["confidence_score"] = 0.9
    with pytest.raises(ValueError, match="Unknown content"):
        validate(seal(d))


@pytest.mark.parametrize("field,value", [("effects", {"epv_change": 0}), ("result_references", [{}])])
def test_unevaluated_passport_cannot_invent_results(field, value):
    d = load("passport"); d["content"][field] = value
    with pytest.raises(ValueError):
        validate(seal(d))


def test_real_f41_passport_cannot_claim_new_science():
    d = load("passport"); d["synthetic"] = False
    d["content"]["status"] = status("FEASIBLE", "COMPLETE")
    with pytest.raises(ValueError, match="newly evaluated real"):
        validate(seal(d))


def test_real_registry_cannot_claim_execution_or_duplicate_hypotheses():
    d = json.loads((BUNDLE / "hypotheses.json").read_text())
    d["content"]["hypotheses"][0]["status"]["execution"] = "COMPLETE"
    with pytest.raises(ValueError, match="cannot be executed"):
        validate(seal(d))
    d["content"]["hypotheses"][0]["status"]["execution"] = "NOT_EVALUATED"
    d["content"]["hypotheses"].append(deepcopy(d["content"]["hypotheses"][0]))
    with pytest.raises(ValueError, match="Duplicate"):
        validate(seal(d))


@pytest.mark.parametrize("mutation", ["negative", "fractional", "boolean", "partition", "joint", "reasons", "censor", "independent"])
def test_denominator_accounting_rejects_invalid_counts(mutation):
    f = load("flow")["content"]
    if mutation == "negative": f["stages"]["assessed"] = -1
    elif mutation == "fractional": f["stages"]["assessed"] = 1.2
    elif mutation == "boolean": f["stages"]["assessed"] = True
    elif mutation == "partition": f["stages"]["included"] = 9
    elif mutation == "joint": f["stages"]["jointly_evaluable"] = 9
    elif mutation == "reasons": f["excluded_reasons"]["missing_source"] = 4
    elif mutation == "censor": f["censored_count"] = 9
    else: f["independent_units"] = 6
    with pytest.raises(ValueError):
        validate_flow(f)


def test_unknown_counts_stay_null_and_censoring_is_not_subtracted_twice():
    f = load("flow")["content"]
    validate_flow(f)  # 3 censored can overlap 6 jointly evaluable among 8 included.
    f["stages"] = {k: None for k in f["stages"]}
    f["excluded_reasons"] = {}; f["censored_count"] = None
    validate_flow(f)
    assert f["independent_units"] is None


@pytest.mark.parametrize("unit", ["frame", "joint"])
def test_frames_and_joints_do_not_become_independent_replicates(unit):
    f = load("flow")["content"]; f.update(unit=unit, independent_units=6, independence_justification="Many rows")
    with pytest.raises(ValueError, match="independent replicates"):
        validate_flow(f)


def test_recovery_observed_and_later_followup_censored_can_coexist():
    c = dict(status="CENSORED", reasons=["selection_end", "period_end"], observed_until_seconds=4.8,
             recovery_observed=True, onset_uncertain=True)
    validate_censoring(c)
    c["recovery_observed"] = False
    validate_censoring(c)  # Does not classify this as definitive absence.
    c["time_to_recovery"] = 5
    with pytest.raises(ValueError, match="placeholders"):
        validate_censoring(c)


@pytest.mark.parametrize("mutation", ["missing_reason", "unknown_reason", "fake_followup", "negative_time"])
def test_censoring_reasons_and_unknown_followup(mutation):
    c = load("passport")["content"]["censoring"]
    if mutation == "missing_reason": c["status"] = "CENSORED"
    elif mutation == "unknown_reason": c.update(status="CENSORED", reasons=["never_recovered"])
    elif mutation == "fake_followup": c["observed_until_seconds"] = 5
    else: c["observed_until_seconds"] = -1
    with pytest.raises(ValueError):
        validate_censoring(c)


def uncertainty(kind="SENSITIVITY_RANGE"):
    item = dict(kind=kind, status="AVAILABLE", value=[-1, 1], unit="synthetic m", method="Synthetic scenarios",
                assumptions=["Synthetic only"], limitations=["Not empirical evidence"])
    if kind == "COVERAGE_PROPORTION": item.update(value=0.5, numerator=5, denominator=10, unit="proportion")
    if kind == "MEASUREMENT_ERROR_ESTIMATE": item["value"] = 0.1
    return item


@pytest.mark.parametrize("kind", ["SENSITIVITY_RANGE", "MEASUREMENT_ERROR_ESTIMATE", "COVERAGE_PROPORTION"])
def test_sensitivity_measurement_coverage_cannot_masquerade_as_confidence(kind):
    u = uncertainty(kind); validate_uncertainty(u)
    u["level"] = 0.95
    with pytest.raises(ValueError, match="confidence level"):
        validate_uncertainty(u)


def test_statistical_interval_requires_sampling_unit_and_level():
    u = uncertainty("CONFIDENCE_INTERVAL")
    with pytest.raises(ValueError, match="probability level"):
        validate_uncertainty(u)
    u["level"] = 0.95
    with pytest.raises(ValueError, match="sampling units"):
        validate_uncertainty(u)
    u["sampling_unit"] = "Synthetic independent match"
    validate_uncertainty(u)


def test_coverage_counts_and_interval_order_are_checked():
    u = uncertainty("COVERAGE_PROPORTION"); u["numerator"] = 6
    with pytest.raises(ValueError, match="counts disagree"):
        validate_uncertainty(u)
    u = uncertainty(); u["value"] = [2, 1]
    with pytest.raises(ValueError, match="interval bounds"):
        validate_uncertainty(u)


def test_unevaluated_uncertainty_and_unquantifiable_have_no_value():
    u = uncertainty(); u["status"] = "PENDING"
    with pytest.raises(ValueError, match="Pending"):
        validate_uncertainty(u)
    u.update(kind="UNQUANTIFIABLE", status="UNQUANTIFIABLE", value=None)
    validate_uncertainty(u)
    u["value"] = 0
    with pytest.raises(ValueError):
        validate_uncertainty(u)


def test_unevaluated_passport_cannot_publish_sensitivity_estimates():
    d = load("passport"); d["content"]["sensitivity"] = [uncertainty()]
    with pytest.raises(ValueError, match="invents estimates"):
        validate(seal(d))


def test_portable_reference_resolves_only_matching_contained_artifact(tmp_path):
    path = tmp_path / "synthetic.json"; path.write_text('{"synthetic":true}')
    ref = reference(path, tmp_path, {"synthetic": True}).plain()
    validate_reference(ref)
    assert resolve_reference(ref, tmp_path) == path
    path.write_text('{"synthetic":false}')
    with pytest.raises(ValueError, match="checksum"):
        resolve_reference(ref, tmp_path)


@pytest.mark.parametrize("logical", ["../escape.json", "/absolute.json", "C:/personal/file.json", "dir\\file.json", ".", ""])
def test_unsafe_reference_is_rejected(logical):
    from defensive_intelligence.episode_runtime import digest
    r = dict(version="2.0.0", sha256="0" * 64, logical_path=logical, provenance={"synthetic": True})
    r["artifact_id"] = digest(r)
    with pytest.raises(ValueError):
        validate_reference(r)


def test_reference_provenance_tampering_rejected(tmp_path):
    p = tmp_path / "fixture.txt"; p.write_text("synthetic")
    ref = reference(p, tmp_path, {"synthetic": True}).plain(); ref["provenance"]["synthetic"] = False
    with pytest.raises(ValueError, match="identity"):
        validate_reference(ref)


def test_gap_requires_residual_limits_and_known_category():
    d = json.loads((BUNDLE / "data-gaps.json").read_text())
    d["content"]["gaps"][0]["residual_limits"] = ""
    with pytest.raises(ValueError, match="residual"):
        validate(seal(d))
    d["content"]["gaps"][0]["residual_limits"] = "Selection remains"
    d["content"]["gaps"][0]["category"] = "guaranteed_confidence"
    with pytest.raises(ValueError, match="category"):
        validate(seal(d))


def frozen_pair():
    draft = load("protocol"); frozen = deepcopy(draft)
    frozen["content"].update(lifecycle="APPROVED_FROZEN", approval=dict(
        approved_declaration_id=draft["scientific_id"], approved_version=draft["protocol_version"], decision_record="SYNTHETIC_APPROVAL_ONLY"))
    return seal(frozen), draft


def test_synthetic_approval_binds_exact_proposal_and_cannot_approve_changed_parameters():
    frozen, draft = frozen_pair(); verify_approval(frozen, draft)
    frozen["content"]["parameters"]["window_seconds"] = 7
    with pytest.raises(ValueError, match="changed after approval"):
        verify_approval(seal(frozen), draft)


def test_freeze_requires_explicit_approval_and_matching_version():
    d = load("protocol"); d["content"]["lifecycle"] = "APPROVED_FROZEN"
    with pytest.raises(ValueError):
        validate(seal(d))
    frozen, draft = frozen_pair(); frozen["content"]["approval"]["approved_version"] = "2.0.0"
    with pytest.raises(ValueError, match="version mismatch"):
        verify_approval(seal(frozen), draft)


def test_amendment_must_bind_parent_change_version_and_disclose_result_knowledge():
    parent = load("protocol"); child = deepcopy(parent)
    child["content"]["amendment"] = dict(parent_id=parent["scientific_id"], parent_version=parent["protocol_version"],
        reason="Synthetic window amendment", changes=["window_seconds"], knowledge_status="POST_RESULTS")
    with pytest.raises(ValueError, match="change version"):
        validate(seal(child))
    child["protocol_version"] = "0.2.0-draft"; child["content"]["parameters"]["window_seconds"] = 6
    verify_amendment(seal(child), parent)
    child["content"]["amendment"]["parent_id"] = "0" * 64
    with pytest.raises(ValueError, match="parent differs"):
        verify_amendment(seal(child), parent)


def test_acquisition_plan_cannot_authorize_downloads_or_certify_eligibility():
    d = json.loads((BUNDLE / "acquisition-plan.json").read_text())
    d["content"]["execution_authorized"] = True
    with pytest.raises(ValueError, match="authorize acquisition"):
        validate(seal(d))
    d["content"]["execution_authorized"] = False
    d["content"]["items"][0]["eligibility"] = "Eligible"
    with pytest.raises(ValueError, match="certify Cup"):
        validate(seal(d))


def test_all_historical_issues_remain_open_and_mapped():
    d = json.loads((BUNDLE / "scientific-issues.json").read_text()); validate(d)
    assert len(d["content"]["issues"]) == 23
    d["content"]["issues"][0]["status"] = "CLOSED"
    with pytest.raises(ValueError, match="cannot resolve"):
        validate(seal(d))


def test_published_schema_matches_semantic_dialect():
    schema = json.loads((PROJECT / "schemas/research/1.0.0/declaration.schema.json").read_text())
    assert schema == json_schema()
    assert "Structural schema only" in schema["$comment"]


def test_complete_bundle_validation_is_offline_without_engine_execution(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("Contract validation attempted network/process/scientific execution")
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    monkeypatch.setattr(subprocess, "run", forbidden)
    monkeypatch.setattr(subprocess, "Popen", forbidden)
    import builtins
    original_import = builtins.__import__
    def guarded_import(name, *args, **kwargs):
        if any(name.endswith(x) for x in ("shape_runtime", "breakdown_runtime", "recovery_runtime", "readiness_runtime", "resource_workload")):
            forbidden()
        return original_import(name, *args, **kwargs)
    monkeypatch.setattr(builtins, "__import__", guarded_import)
    spec = importlib.util.spec_from_file_location("f41_validate", PROJECT / "scripts/validate_research_protocol.py")
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    report = module.validate_bundle()
    assert report == dict(declarations=7, hypotheses=5, protected_engines=38, lifecycle="DRAFT_PENDING_APPROVAL", real_scientific_results=0, downloads=0)


def test_registry_keeps_one_primary_and_no_retrospective_confirmation():
    d = json.loads((BUNDLE / "hypotheses.json").read_text()); validate(d)
    hs = d["content"]["hypotheses"]
    assert [h["hypothesis_id"] for h in hs if h["priority"] == "PRIMARY"] == ["H1"]
    assert all(h["analysis_role"] != "CONFIRMATORY" and h["status"]["summary_state"] == "NOT_EVALUATED" for h in hs)


def test_no_business_rule_encodes_historical_candidate_ids():
    text = (PROJECT / "src/defensive_intelligence/research_contracts.py").read_text()
    assert "dbc-4aa6770cf81071d0" not in text and "dbc-a27234ef0646f746" not in text

