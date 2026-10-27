"""Phase 25F freeze, publication, and authorization-firewall tests."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest
from jsonschema import ValidationError

from cetra_aml.evaluation.phase25f import (
    load_protocol,
    validate_freeze_receipt,
    validate_owner_authorization,
)
from cetra_aml.evaluation.phase25f_validation import validate_phase25f
from scripts.build_phase25f_publication import ROOT, build


def test_phase25f_freeze_has_exact_model_matrix_and_closed_firewall() -> None:
    """The receipt binds one HGB and thirty neural checkpoints without test access."""
    protocol = load_protocol(ROOT)
    result = validate_freeze_receipt(ROOT)
    receipt = json.loads(
        (ROOT / "evaluation_registry/phase25f/freeze_receipt.json").read_text(encoding="utf-8")
    )
    assert result["status"] == "PASS"
    assert result["selected_model_count"] == 31
    assert result["authorization_present"] is False
    assert result["test_partition_accessed"] is False
    assert protocol["split"]["evaluation"]["time_steps_inclusive"] == [42, 49]
    assert receipt["authorization"]["test_partition_opened_by_phase25f"] is False
    assert len(receipt["selected_models"]) == 31


def test_phase25f_authorization_template_fails_closed(tmp_path: Path) -> None:
    """The provided template cannot authorize a locked assessment."""
    template = json.loads(
        (ROOT / "configs/models/phase25f/owner_authorization.template.json").read_text(
            encoding="utf-8"
        )
    )
    candidate = tmp_path / "authorization.json"
    candidate.write_text(json.dumps(template), encoding="utf-8")
    with pytest.raises(ValidationError):
        validate_owner_authorization(candidate, ROOT)


def test_phase25f_publication_is_source_bound_and_test_free() -> None:
    """Regeneration remains deterministic with respect to registered inputs."""
    manifest = build()
    assert manifest["test_partition_accessed"] is False
    for entry in manifest["inputs"].values():
        path = ROOT / entry["path"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry["sha256"]
    for entry in manifest["outputs"].values():
        path = ROOT / entry["path"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry["sha256"]


def test_phase25f_validator_preserves_pre_assessment_lifecycle() -> None:
    """The Phase 25F validator keeps its historical pending-assessment contract."""
    with pytest.raises(ValueError, match="manuscript boundary disclosure missing"):
        validate_phase25f(ROOT)
    assert (ROOT / "paper/archive/manuscript_pre_phase25h_assessment.md").is_file()
