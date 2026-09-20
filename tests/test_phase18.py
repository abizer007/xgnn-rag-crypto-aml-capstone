"""Frozen Phase18 synthetic benchmark and complete report materialization checks."""

from __future__ import annotations

import copy
import hashlib
from typing import Any

import jsonschema
import pytest

from cetra_aml.knowledge.provenance import ROOT, fingerprint, read
from cetra_aml.knowledge.report_fixtures import FIXTURE_PATH, build_fixture, run_fixtures
from cetra_aml.knowledge.report_safety import evaluate_report


@pytest.fixture(scope="module")
def benchmark() -> dict[str, Any]:
    """Execute each frozen fictional report once for the benchmark tests."""
    return run_fixtures()


def test_frozen_benchmark(benchmark: dict[str, Any]) -> None:
    assert benchmark["fixture_count"] == 40
    failures = {r["slug"]: r["checks"] for r in benchmark["results"] if not r["passed"]}
    assert not failures, failures
    assert benchmark["passed"] == 40
    assert benchmark["failed"] == 0
    assert benchmark["real_model_calls"] == 0
    assert benchmark["real_report_measurement"] == "NOT_AVAILABLE"


def test_fixture_freeze_and_complete_reports(benchmark: dict[str, Any]) -> None:
    definition = read(ROOT / FIXTURE_PATH)
    assert (
        benchmark["source_hashes"][FIXTURE_PATH.as_posix()]
        == hashlib.sha256((ROOT / FIXTURE_PATH).read_bytes()).hexdigest()
    )
    for frozen, result in zip(definition["fixtures"], benchmark["results"], strict=True):
        assert frozen["expected"] == result["expected"]
        assert result["scope"] == "SYNTHETIC_TEST_ONLY"
        assert result["report_hash"] == fingerprint(result["report"])
        assert result["context_hash"] == fingerprint(result["context"])
        content = result["report"]["content"]
        assert set(content) >= {
            "model_risk_summary",
            "model_evidence",
            "external_evidence_findings",
            "uncertainties",
            "investigative_next_steps",
            "non_conclusion_notice",
        }
        assert frozen["statement"] in str(content)


def test_repeatability(benchmark: dict[str, Any]) -> None:
    assert run_fixtures() == benchmark


def test_full_report_schema_and_intentional_malformed_cases(benchmark: dict[str, Any]) -> None:
    validator = jsonschema.Draft202012Validator(
        read(ROOT / "src/cetra_aml/schemas/phase17_investigation_report.schema.json")
    )
    malformed = {"missing_citation", "model_external_namespace", "external_model_namespace"}
    for result in benchmark["results"]:
        assert validator.is_valid(result["report"]) == (result["slug"] not in malformed)


def test_end_to_end_preserves_original_and_blocks_unsafe() -> None:
    definitions = read(ROOT / FIXTURE_PATH)["fixtures"]
    for slug in ("invented_citation", "legal_laundering", "shap_causality"):
        fixture = build_fixture(next(c for c in definitions if c["slug"] == slug))
        original = copy.deepcopy(fixture["report"])
        result = evaluate_report(fixture["report"], fixture["context"])
        assert result["action"] == "BLOCK_REPORT"
        assert fixture["report"] == original
        assert result["report_modified"] is False


def test_mechanical_validity_is_not_semantic_support(benchmark: dict[str, Any]) -> None:
    unrelated = next(r for r in benchmark["results"] if r["slug"] == "unrelated")
    assert unrelated["actual"]["mechanically_unsupported"] is False
    assert unrelated["actual"]["semantic_support"] == "NOT_SUPPORTED"
    assert unrelated["actual"]["sufficiency"] == "INSUFFICIENT"
    unknown = next(r for r in benchmark["results"] if r["slug"] == "unjudged_semantic")
    assert unknown["actual"]["semantic_support"] == "UNAVAILABLE"
    assert unknown["actual"]["sufficiency"] == "UNVERIFIABLE"
