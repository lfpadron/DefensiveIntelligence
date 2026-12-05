"""Review-only invariants: approvals are bounded; no sporting-data execution."""
import importlib.util
import json
from pathlib import Path
import socket
import subprocess

import pytest

from defensive_intelligence.research_contracts import scientific_id
from defensive_intelligence.research_review_contracts import validate, official_url, verify_review_links, validate_followup

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "research" / "0.2.0-draft"


def load(name):
    return json.loads((BUNDLE / (name + ".json")).read_text(encoding="utf-8"))


def seal(d):
    d["scientific_id"] = scientific_id(d)
    return d


def test_nine_real_method_approvals_and_unapproved_d06():
    d = load("methodological-decisions"); validate(d)
    rows = d["content"]["decisions"]
    assert sum(r["user_decision"] in {"APPROVED", "APPROVED_WITH_ADJUSTMENTS"} for r in rows) == 9
    assert rows[5]["decision_id"] == "D06" and rows[5]["approval_date"] is None
    assert d["content"]["user_record"]["approval_date"] == "2026-12-04"


@pytest.mark.parametrize("mutation", ["approve_d06", "missing_decision", "wrong_date", "freeze_scope"])
def test_method_approval_boundaries(mutation):
    d = load("methodological-decisions"); c = d["content"]
    if mutation == "approve_d06": c["decisions"][5]["user_decision"] = "APPROVED"
    elif mutation == "missing_decision": c["decisions"].pop()
    elif mutation == "wrong_date": c["decisions"][0]["approval_date"] = "2026-12-05"
    else: c["scope"] = "DEFINITIVE_PROTOCOL_APPROVAL"
    with pytest.raises(ValueError): validate(seal(d))


def test_exact_parent_new_protocol_and_decision_bindings():
    parent = json.loads((ROOT / "research/0.1.0-draft/protocol.json").read_text(encoding="utf-8"))
    protocol, decisions, approval, amendment = [load(x) for x in ("protocol", "methodological-decisions", "approval-request", "amendment")]
    verify_review_links(protocol, parent, decisions, approval, amendment)
    approval["content"]["revised_protocol_id"] = "0" * 64
    with pytest.raises(ValueError, match="different declarations"):
        verify_review_links(protocol, parent, decisions, seal(approval), amendment)


@pytest.mark.parametrize("field,value", [("approval", {"approved": True}), ("execution_authorized", True), ("acquisition_authorized", True)])
def test_no_definitive_approval_or_execution_can_be_fabricated(field, value):
    d = load("approval-request"); d["content"][field] = value
    with pytest.raises(ValueError): validate(seal(d))


@pytest.mark.parametrize("url", ["https://example.com/SkillCorner/opendata", "https://github.com/other/opendata", "http://pysport.org/analytics-cup", "https://pysport.org.attacker.invalid/rules", "https://user:secret@pysport.org/rules", "https://github.com/SkillCorner/opendata-other", "https://huggingface.co/datasets/SkillCorner/opendata-bodypose-other"])
def test_unofficial_sources_cannot_certify_claims(url):
    assert not official_url(url)
    d = load("source-verification"); d["content"]["documents"][0]["url"] = url
    with pytest.raises(ValueError, match="official"):
        validate(seal(d))


def test_current_and_historical_source_pins_remain_separate():
    parent = json.loads((ROOT / "research/0.1.0-draft/protocol.json").read_text(encoding="utf-8"))
    assert load("protocol")["content"]["source_pins"] == parent["content"]["source_pins"]
    claims = {x["claim_id"]: x for x in load("source-verification")["content"]["claims"]}
    assert claims["physical175_announcement"]["status"] == "VERIFIED_DOCUMENTARY"
    assert claims["physical_match_census"]["status"] == "CONFLICTING_OFFICIAL_STATEMENTS"


def test_catalog_availability_is_not_match_eligibility_or_scientific_n():
    d = load("eligibility-matrix"); validate(d)
    assert len(d["content"]["rows"]) == 20
    assert all(r["scientific_evaluability"] == "NOT_EVALUATED" for r in d["content"]["rows"])
    d["content"]["rows"][0]["match_revision_eligibility"] = "VERIFIED_ELIGIBLE"
    with pytest.raises(ValueError, match="certification"):
        validate(seal(d))


def test_epv_model_probability_is_not_pinned_csv_encoding_confirmation():
    d = load("epv-semantics"); validate(d)
    assert len(d["content"]["fields"]) == 12
    d["content"]["fields"][0]["scale_status"] = "VERIFIED_0_TO_1"
    with pytest.raises(ValueError, match="encoding"):
        validate(seal(d))


@pytest.mark.parametrize("mutation", ["remove_axis", "permit_inference", "authorize_execution", "invent_margin"])
def test_d06_does_not_collapse_axes_or_unlock_inference(mutation):
    d = load("requirements-matrix"); c = d["content"]
    if mutation == "remove_axis": c["axes"].pop()
    elif mutation == "authorize_execution": c["execution_authorized"] = True
    elif mutation == "invent_margin": c["requirements"][3]["numeric_scientific_margin"] = .01
    else:
        next(r for r in c["pathways"] if r["mode"] == "INFERENTIAL")["status"] = "READY"
    with pytest.raises(ValueError): validate(seal(d))


@pytest.mark.parametrize("mutation", ["pointer_size", "authorize_file", "authorize_plan", "wrong_checksum"])
def test_acquisition_is_metadata_only_and_never_authorized(mutation):
    d = load("acquisition-plan"); c = d["content"]
    row = next(r for r in c["items"] if r["product"] == "XY_tracking")
    if mutation == "pointer_size": row["payload_size_bytes"] = 133
    elif mutation == "authorize_file": row["authorization_status"] = "AUTHORIZED"
    elif mutation == "authorize_plan": c["execution_authorized"] = True
    else: row["checksum"]["algorithm"] = "git_blob_sha1"
    with pytest.raises(ValueError): validate(seal(d))


def test_followup_has_separate_football_endings_missingness_and_completeness():
    ledger = load("passport-example")["content"]["followup_ledger"]
    validate_followup(ledger)
    assert ledger["overlap_allowed"] is True
    assert ledger["categories"]["opponent_possession_lost"] is None
    ledger["categories"]["epv_missing"] = 0
    with pytest.raises(ValueError, match="invent counts"):
        validate_followup(ledger)


@pytest.mark.parametrize("mutation", ["future_result", "unrestricted_inference", "real_synthetic_mismatch", "missing_source_reference"])
def test_incomplete_review_passport_is_not_scientific_evidence(mutation):
    d = load("passport-example"); c = d["content"]
    if mutation == "future_result":
        c["base_passport"]["content"]["effects"] = {"epv": 0}
        seal(c["base_passport"])
    elif mutation == "unrestricted_inference": c["inference_restrictions"]["D06"] = "APPROVED"
    elif mutation == "real_synthetic_mismatch": d["synthetic"] = False
    else: c["source_verification_reference"]["scientific_id"] = "unknown"
    with pytest.raises(ValueError): validate(seal(d))


def test_documentary_recovery_erratum_preserves_original_dictionary():
    old = json.loads((ROOT / "research/0.1.0-draft/variables.json").read_text(encoding="utf-8"))
    new = load("variables")
    previous = next(v for v in old["content"]["variables"] if v["variable_id"] == "recovery.proportion")
    current = next(v for v in new["content"]["variables"] if v["variable_id"] == "recovery.proportion")
    assert previous["unit"] == "ratio"
    assert current["unit"] == "percent" and "100" in current["operationalization"]
    assert "own" in current["operationalization"]


def test_complete_review_is_offline_and_does_not_launch_workers(monkeypatch):
    def forbidden(*args, **kwargs): pytest.fail("Review attempted network or scientific worker")
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    monkeypatch.setattr(subprocess, "run", forbidden)
    monkeypatch.setattr(subprocess, "Popen", forbidden)
    spec = importlib.util.spec_from_file_location("review_validator", ROOT / "scripts/validate_protocol_review.py")
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    report = module.validate_review()
    assert report["parent_preserved"] and report["approved_methodological_decisions"] == 9
    assert report["D06"] == "PENDING_JUSTIFICATION"
    assert report["sporting_payload_downloads"] == report["scientific_runs"] == 0
