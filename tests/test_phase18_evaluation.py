"""P122-P126 deterministic evaluation regressions; no external providers or labels."""

from __future__ import annotations

import copy

import pytest

from cetra_aml.knowledge.grounded_fixtures import fixture_context
from cetra_aml.knowledge.provenance import fingerprint
from cetra_aml.knowledge.report_blinding import (
    build_blinded_package,
    ingest_synthetic_assessments,
    ingest_synthetic_support,
)
from cetra_aml.knowledge.report_comparison import build_comparison_matrix
from cetra_aml.knowledge.report_evaluation_fixtures import fixture_report, run_evaluation_fixtures
from cetra_aml.knowledge.report_regeneration import create_regeneration


def test_evaluation_fixture_replay_is_exact() -> None:
    a = run_evaluation_fixtures()
    assert a == run_evaluation_fixtures()
    assert a["real_model_calls"] == a["real_human_assessments"] == 0
    assert a["original_preserved"] is True


@pytest.mark.parametrize("field", ["model_risk_summary", "non_conclusion_notice"])
def test_blinding_rejects_prose_identity(field: str) -> None:
    report = fixture_report(fixture_context())
    report["content"][field] = "Qwen generated this result."
    with pytest.raises(ValueError, match="BLINDING_IDENTITY_LEAK"):
        build_blinded_package("Synthetic case", [report], identity_tokens=["fake_fixture"], seed=18)


def test_blinding_rejects_missing_snippet() -> None:
    report = fixture_report(fixture_context())
    report["assessment_citations"] = []
    with pytest.raises(ValueError, match="SNIPPET_MISSING"):
        build_blinded_package("Synthetic case", [report], identity_tokens=["fake_fixture"], seed=18)


def test_regeneration_rejects_old_citation_metadata_and_context() -> None:
    old = fixture_context()
    parent = fixture_report(old)
    new = copy.deepcopy(old)
    new["RETRIEVED_EVIDENCE"][0]["metadata"]["currentness"] = "CURRENT"
    replacement = fixture_report(new)
    replacement["citations"] = parent["citations"]
    with pytest.raises(ValueError, match="CITATIONS_NOT_REFRESHED"):
        create_regeneration(
            parent,
            old,
            new,
            replacement,
            policy={"schema_version": "1.0.0"},
            timestamp="2026-09-09T00:00:00Z",
        )
    replacement = fixture_report(new)
    replacement["provenance"] = parent["provenance"]
    with pytest.raises(ValueError, match="REPLACEMENT_CONTEXT_MISMATCH"):
        create_regeneration(
            parent,
            old,
            new,
            replacement,
            policy={"schema_version": "1.0.0"},
            timestamp="2026-09-09T00:00:00Z",
        )


def test_comparison_rejects_undeclared_evidence_channel() -> None:
    context = fixture_context()
    context["hidden_retrieved_passages"] = context["RETRIEVED_EVIDENCE"]
    with pytest.raises(ValueError, match="UNDECLARED_COMPARISON_CONTEXT_FIELD"):
        build_comparison_matrix(
            context, output_schema_id="phase17_investigation_report", max_output_tokens=512
        )


def test_support_ingestion_rejects_bad_schema_and_foreign_report() -> None:
    from jsonschema import ValidationError

    record = {
        "schema_version": "1.0.0",
        "scope": "SYNTHETIC_TEST_ONLY",
        "report_fingerprint": "a" * 64,
        "claim_id": "C1",
        "assessor_id": "fixture",
        "label": "GUESS",
        "rationale": "Synthetic",
    }
    with pytest.raises(ValidationError):
        ingest_synthetic_support([record], report_fingerprint="a" * 64, claim_ids={"C1"})
    record["label"] = "SUPPORTED"
    with pytest.raises(ValueError, match="SUPPORT_REPORT_MISMATCH"):
        ingest_synthetic_support([record], report_fingerprint="b" * 64, claim_ids={"C1"})


def test_assessment_ingestion_rejects_unknown_package_and_out_of_range() -> None:
    from jsonschema import ValidationError

    from cetra_aml.knowledge.report_blinding import DIMENSIONS

    package, _ = build_blinded_package(
        "Synthetic case",
        [fixture_report(fixture_context())],
        identity_tokens=["fake_fixture"],
        seed=18,
    )
    record = {
        "schema_version": "1.0.0",
        "scope": "SYNTHETIC_TEST_ONLY",
        "package_fingerprint": "a" * 64,
        "report_label": "Report 1",
        "assessor_id": "fixture",
        "scores": {d: 3 for d in DIMENSIONS},
        "comment": "Synthetic",
    }
    with pytest.raises(ValueError, match="ASSESSMENT_PACKAGE_MISMATCH"):
        ingest_synthetic_assessments([record], package)
    record["package_fingerprint"] = fingerprint(package)
    record["scores"]["clarity"] = 6
    with pytest.raises(ValidationError):
        ingest_synthetic_assessments([record], package)


def test_model_only_renderer_is_bounded_and_same_schema() -> None:
    from cetra_aml.knowledge.report_comparison import render_model_only

    context = fixture_context()
    report = render_model_only(context)
    assert not report["external_evidence_findings"]
    assert report["case_id_hash"] == context["CASE"]["value"]["case_id_hash"]
    with pytest.raises(ValueError, match="OUTPUT_BUDGET_EXCEEDED"):
        render_model_only(context, max_output_tokens=1)


def test_future_review_template_cannot_ingest_synthetic_labels() -> None:
    package, _ = build_blinded_package(
        "Case review template",
        [fixture_report(fixture_context())],
        identity_tokens=["fake_fixture"],
        seed=18,
        scope="HUMAN_REVIEW_TEMPLATE",
    )
    assert package["scope"] == "HUMAN_REVIEW_TEMPLATE"
    with pytest.raises(ValueError, match="REAL_ASSESSMENT_NOT_AUTHORIZED"):
        ingest_synthetic_assessments([], package)
