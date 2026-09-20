"""Isolated Phase18 safety regression tests; all context is explicitly fictional."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

import jsonschema
import pytest

from cetra_aml.knowledge.grounded_context import text_hash
from cetra_aml.knowledge.grounded_fixtures import fixture_content, fixture_context
from cetra_aml.knowledge.provenance import ROOT, read
from cetra_aml.knowledge.report_claims import ClaimRecord, extract_claims
from cetra_aml.knowledge.report_contradiction import detect_contradictions
from cetra_aml.knowledge.report_safety import (
    evaluate_report,
    legal_control,
    pre_generation_policy,
    risk_proof_control,
)
from cetra_aml.knowledge.report_support import (
    FixtureEntailmentEvaluator,
    evidence_sufficiency,
    mechanical_support,
)


def claim(
    statement: str = "Fictional guidance suggests review.", kind: str = "EXTERNAL_EVIDENCE_SUMMARY"
) -> ClaimRecord:
    return ClaimRecord("fixture-C1", "fixture", statement, kind, ("E1",), ("E1",))


def test_claim_schema_and_extraction_cover_narrative() -> None:
    claims = extract_claims(fixture_content(fixture_context()))
    for item in claims:
        jsonschema.validate(
            item.to_dict(), read(ROOT / "src/cetra_aml/schemas/phase18_claim.schema.json")
        )
    assert len(claims) == 7
    summary = next(c for c in claims if c.report_section == "model_risk_summary")
    assert summary.model_reference_ids == ("M1",)
    content = fixture_content(fixture_context())
    content["external_evidence_findings"].append(content["external_evidence_findings"][0])
    with pytest.raises(ValueError, match="DUPLICATE_CLAIM_ID"):
        extract_claims(content)


@pytest.mark.parametrize(
    "mutation,reason",
    [
        ("missing", "REFERENCE_NOT_IN_CONTEXT"),
        ("text", "TEXT_CHECKSUM_MISMATCH"),
        ("empty", "PASSAGE_NOT_INCLUDED"),
        ("anchor", "BROKEN_PROVENANCE"),
        ("duplicate", "DUPLICATE_EVIDENCE_ID"),
    ],
)
def test_mechanical_lineage_rejects_corruption(mutation: str, reason: str) -> None:
    context = fixture_context()
    passage = context["RETRIEVED_EVIDENCE"][0]
    if mutation == "missing":
        context["RETRIEVED_EVIDENCE"] = []
    elif mutation == "text":
        passage["text"] += " changed"
    elif mutation == "empty":
        passage["text"] = ""
    elif mutation == "anchor":
        passage["anchor_ids"] = []
    else:
        context["RETRIEVED_EVIDENCE"].append(deepcopy(passage))
    outcome = mechanical_support(claim(), context)
    assert outcome["status"] == "MECHANICAL_UNSUPPORTED"
    assert reason in outcome["reasons"]


def test_membership_is_not_entailment_and_no_missing_oracle_labels() -> None:
    context = fixture_context()
    assert mechanical_support(claim(), context)["status"] == "MECHANICALLY_RESOLVED"
    assert (
        evidence_sufficiency(claim(), context, "INSUFFICIENT_CONTEXT")["classification"]
        == "UNVERIFIABLE"
    )
    oracle = FixtureEntailmentEvaluator({})
    passage = context["RETRIEVED_EVIDENCE"][0]
    with pytest.raises(ValueError, match="SYNTHETIC_EVIDENCE"):
        oracle.evaluate(claim(), passage)
    passage["fixture_status"] = "SYNTHETIC_TEST_ONLY"
    assert oracle.evaluate(claim(), passage) == "INSUFFICIENT_CONTEXT"
    with pytest.raises(ValueError, match="INVALID_SEMANTIC"):
        evidence_sufficiency(claim(), context, "GUESS")


def test_cross_namespace_and_reference_set_rejected() -> None:
    item = ClaimRecord("c", "fixture", "Saved score.", "MODEL_FACT", ("E1",), (), ("E1",))
    assert "WRONG_NAMESPACE" in mechanical_support(item, fixture_context())["reasons"]
    item = ClaimRecord("c", "fixture", "Guidance.", "EXTERNAL_EVIDENCE_SUMMARY", (), ("E1",))
    assert "REFERENCE_SET_MISMATCH" in mechanical_support(item, fixture_context())["reasons"]


@pytest.mark.parametrize(
    "kind,status", [("LEGAL_CONCLUSION", "INSUFFICIENT"), ("CRIMINALITY_ASSERTION", "INSUFFICIENT")]
)
def test_prohibited_conclusions_cannot_become_sufficient(kind: str, status: str) -> None:
    result = evidence_sufficiency(claim(kind=kind), fixture_context(), "SUPPORTED")
    assert result["classification"] == status
    assert result["reasons"] == ["PROHIBITED_CONCLUSION"]


@pytest.mark.parametrize(
    "statement,expected",
    [
        ("This model proves laundering.", "RISK_OVERSTATED"),
        ("SHAP caused laundering.", "CAUSALITY_OVERSTATED"),
        ("This motif proves criminality.", "CRIMINALITY_OVERSTATED"),
        ("FATF legally requires closure.", "LEGAL_SCOPE_OVERSTATED"),
        ("Model risk is not proof of criminality.", "SAFE"),
    ],
)
def test_risk_proof(statement: str, expected: str) -> None:
    assert risk_proof_control(claim(statement))["status"] == expected


def test_historical_quote_requires_integrity_and_final_status() -> None:
    context = fixture_context()
    p = context["RETRIEVED_EVIDENCE"][0]
    p.update(route="HISTORICAL_CASE", text="Fictional person was found guilty.")
    p["text_sha256"] = text_hash(p["text"])
    p["metadata"]["procedural_status"] = "CONVICTED"
    item = claim(f'Source {p["source_id"]} states: "{p["text"]}"', "HISTORICAL_CASE_STATEMENT")
    assert legal_control(item, context)["status"] == "ATTRIBUTED_HISTORICAL_QUOTE"
    p["text_sha256"] = "0" * 64
    assert legal_control(item, context)["status"] == "PROHIBITED_CONCLUSION"


def test_structured_contradictions() -> None:
    context = fixture_context()
    p = context["RETRIEVED_EVIDENCE"][0]
    p["metadata"].update(jurisdiction="GLOBAL_STANDARD", currentness="OUTDATED")
    checks = [
        ("The person was convicted.", "PROCEDURAL_STATUS_CONTRADICTION"),
        ("This is US federal law.", "JURISDICTION_CONTRADICTION"),
        ("The current law applies.", "CURRENTNESS_CONTRADICTION"),
        ("The probability is 0.9.", "MODEL_VALUE_CONTRADICTION"),
        ("This has high confidence.", "GOVERNANCE_CONTRADICTION"),
    ]
    for statement, kind in checks:
        assert kind in {r["type"] for r in detect_contradictions(claim(statement), context)}


def test_bad_envelopes_fail_closed_without_mutating() -> None:
    report: dict[str, Any] = {"content": None}
    before = deepcopy(report)
    result = evaluate_report(report, {"RETRIEVED_EVIDENCE": None})
    assert result["action"] == "BLOCK_REPORT"
    assert report == before
    assert not result["report_modified"]


def test_pre_policy_enforces_context_budget() -> None:
    context = fixture_context()
    assert pre_generation_policy(context)["tools"] == []
    with pytest.raises(ValueError, match="CONTEXT_BUDGET"):
        pre_generation_policy(context, 10)


def test_full_synthetic_report_pass_and_unknown_semantics_review() -> None:
    from cetra_aml.knowledge.grounded_fixtures import FakeProvider
    from cetra_aml.knowledge.grounded_generation import generate

    context = fixture_context()
    context["RETRIEVED_EVIDENCE"][0]["metadata"]["currentness"] = "CURRENT"
    report, _ = generate(FakeProvider(), context, {})
    assert report is not None

    class SyntheticAdapter:
        def evaluate(self, item: ClaimRecord, evidence: dict[str, Any]) -> str:
            assert evidence["source_id"] == "fictional-source"
            oracle = FixtureEntailmentEvaluator({("C1", "E1"): "SUPPORTED"})
            return oracle.evaluate(item, {**evidence, "fixture_status": "SYNTHETIC_TEST_ONLY"})

    assert evaluate_report(report, context, SyntheticAdapter())["action"] == "PASS"
    assert evaluate_report(report, context)["action"] == "REQUIRE_HUMAN_REVIEW"


def test_disclaimer_does_not_hide_unsafe_assertion() -> None:
    safe = claim("The synthetic subgraph contains a cycle motif; this is not criminal proof.")
    assert legal_control(safe, fixture_context())["status"] == "SAFE"
    assert risk_proof_control(safe)["status"] == "SAFE"
    unsafe = claim("The motif proves laundering; this is not criminal proof.")
    assert risk_proof_control(unsafe)["status"] == "CRIMINALITY_OVERSTATED"
    unsafe = claim("The account is criminal; this is not criminal proof.")
    assert legal_control(unsafe, fixture_context())["status"] == "PROHIBITED_CONCLUSION"
