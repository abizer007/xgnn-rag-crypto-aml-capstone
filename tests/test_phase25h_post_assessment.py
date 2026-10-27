"""Post-assessment verification and publication-closure tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from jsonschema import ValidationError

from cetra_aml.data.local import project_root, sha256_file
from cetra_aml.evaluation.phase25h_post_assessment import verify_committed_assessment
from cetra_aml.evaluation.phase25h_validation import validate_phase25h
from cetra_aml.schema_validation import validate_record

ROOT = project_root()
CLASSIFICATION = "FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE"


def _require_private_assessment() -> None:
    """Skip checks whose source package is intentionally excluded from public release."""
    required = (
        ROOT / "evaluation_registry/phase25h/owner_authorization.json",
        ROOT / "evaluation_registry/phase25h_post_assessment/verification.json",
        ROOT / "artifacts/phase25h/assessment",
    )
    if not all(path.exists() for path in required):
        pytest.skip("private Phase 25H assessment evidence is not distributed")


def _read(path: Path) -> dict[str, object]:
    value = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(value, dict)
    return value


def test_committed_assessment_recomputes_without_unverified_results() -> None:
    """Every committed prediction and scientific aggregate independently reproduces."""
    _require_private_assessment()
    result = verify_committed_assessment(ROOT)
    assert result["status"] == "PASS"
    assert result["verification_mode"].endswith("NO_INFERENCE")
    assert result["assessment_classification"] == CLASSIFICATION
    assert result["execution_manifest"]["completed_run_count"] == 31
    assert result["execution_manifest"]["recovery_count"] == 0
    assert result["unverified"] == []
    comparisons = {item["comparison_id"]: item for item in result["paired_comparisons"]}
    assert comparisons["H1_GCN_REAL_VS_NO_EDGE"]["mean_paired_difference"] == pytest.approx(
        -0.13035755517881195
    )
    assert comparisons["H2_GCN_REAL_VS_SHUFFLED"]["mean_paired_difference"] == pytest.approx(
        0.21395253393466462
    )
    assert comparisons["H3_GRAPHSAGE_REAL_VS_NO_EDGE"]["mean_paired_difference"] == pytest.approx(
        0.01406784994962922
    )
    assert result["population"]["positive_count"] == 408
    assert result["population"]["native_time_steps"] == list(range(42, 50))


def test_historical_non_assessment_validator_remains_inapplicable() -> None:
    """The preserved pre-assessment validator still rejects a post-assessment package."""
    _require_private_assessment()
    with pytest.raises(ValueError, match="unexpectedly contains owner authorization"):
        validate_phase25h(ROOT, ignore_verification=True)


def test_manuscript_archive_and_review_are_bound() -> None:
    """The previous manuscript is byte-preserved and the current review passes."""
    archive = ROOT / "paper/archive/manuscript_pre_phase25h_assessment.md"
    assert sha256_file(archive) == (
        "92b5c772a9ca375b4a934bf93f54199bd84ac1059e4279417fe44d539eae4834"
    )
    review = _read(ROOT / "evaluation_registry/phase25h_post_assessment/manuscript_review.json")
    validate_record(review, "phase25h_manuscript_review")
    assert review["status"] == "PASS"
    assert review["decision"] == "READY_WITH_MANDATORY_RETROSPECTIVE_QUALIFICATION"
    assert review["assessment_classification"] == CLASSIFICATION


def test_post_assessment_schema_rejects_pristine_classification() -> None:
    """The machine record cannot be relabeled as pristine prospective confirmation."""
    _require_private_assessment()
    record = _read(ROOT / "evaluation_registry/phase25h_post_assessment/verification.json")
    record["assessment_classification"] = "PRISTINE_PROSPECTIVE_CONFIRMATION"
    with pytest.raises(ValidationError):
        validate_record(record, "phase25h_post_assessment_verification")
