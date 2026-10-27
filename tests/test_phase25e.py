"""Phase 25E cross-artifact validation tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from cetra_aml.evaluation.phase25e import validate_phase25e


def test_phase25e_validator_preserves_pre_assessment_lifecycle() -> None:
    """The fingerprinted Phase 25E validator is not repurposed after assessment."""
    root = Path(__file__).parents[1]
    with pytest.raises(ValueError, match="manuscript disclosure missing"):
        validate_phase25e(root, write=False)
