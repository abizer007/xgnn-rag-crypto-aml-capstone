"""Phase 25G independent freeze-audit and preparation-only package tests."""

from __future__ import annotations

import hashlib

import pytest

from cetra_aml.evaluation.phase25g import build_preparation_record
from cetra_aml.evaluation.phase25g_validation import validate_phase25g
from scripts.build_phase25g_publication import (
    PHASE25F_MANUSCRIPT_SHA256,
    ROOT,
    build,
)


def test_phase25g_preflight_restores_all_frozen_models_without_assessment_access() -> None:
    """All checkpoints restore while known scientific blockers remain fail closed."""
    record = build_preparation_record(ROOT)
    assert record["status"] == "PREPARATION_BLOCKED_PROTOCOL_INCONSISTENCY"
    assert record["final_readiness_classification"] == "NOT_READY_FOR_SUBMISSION"
    assert record["selected_model_count"] == 31
    assert record["checks"]["checkpoint_hashes_and_restore"]["verified"] == 31
    assert record["checks"]["development_prediction_reproduction"]["reproduced"] == 30
    assert (
        record["checks"]["temporal_message_paths"]["future_to_development_directed_edge_count"] == 0
    )
    assert record["checks"]["temporal_message_paths"]["affected_checkpoint_count"] == 15
    assert (
        record["checks"]["temporal_message_paths"]["gcn_degree_visibility_audit"][
            "validation_cutoff"
        ]["target_message_edges_with_future_influenced_source_degree"]
        == 0
    )
    assert record["test_partition_accessed"] is False
    assert record["assessment_status"] == "NOT_EXECUTED"
    assert {finding["id"] for finding in record["findings"]} == {
        "P25G-F01",
        "P25G-F02",
        "P25G-F03",
        "P25G-F04",
        "P25G-F05",
        "P25G-F06",
        "P25G-F07",
        "P25G-F08",
    }


def test_phase25g_does_not_invent_authorization_or_final_assessment() -> None:
    """Preparation creates neither owner consent nor an assessment result."""
    assert not (ROOT / "evaluation_registry/phase25f/owner_authorization.json").exists()
    assert not (ROOT / "evaluation_registry/phase25g/final_assessment.json").exists()
    assessment = ROOT / "evaluation_registry/phase25f/assessment"
    assert not assessment.exists() or not any(assessment.rglob("*.json"))


def test_phase25g_manuscript_archive_is_byte_identical() -> None:
    """The publication edit preserves the exact Phase 25F manuscript bytes."""
    archive = ROOT / "paper/archive/manuscript_pre_phase25g.md"
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == PHASE25F_MANUSCRIPT_SHA256


def test_phase25g_publication_builder_is_source_bound() -> None:
    """The addendum references frozen figures and emits pending fields, not fake results."""
    first = build()
    second = build()
    assert first == second
    assert first["test_partition_accessed"] is False
    assert first["assessment_status"] == "NOT_EXECUTED"
    assert len(first["referenced_figures"]) == 12
    for entry in first["outputs"].values():
        path = ROOT / entry["path"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry["sha256"]


def test_phase25g_validator_preserves_pre_assessment_lifecycle() -> None:
    """The Phase 25G validator is historical and not rewritten after assessment."""
    with pytest.raises(ValueError, match="manuscript boundary disclosure missing"):
        validate_phase25g(ROOT)
    assert (ROOT / "paper/archive/manuscript_pre_phase25h_assessment.md").is_file()
