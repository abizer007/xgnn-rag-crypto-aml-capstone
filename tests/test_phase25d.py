from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from cetra_aml.dashboard.phase25d import phase25d_status
from cetra_aml.evaluation.phase25d import (
    _apply_calibrator,
    _cohort_indices,
    _fit_calibrator,
    _record,
    _select_calibrator,
    bounded_incoming_subgraph,
)
from cetra_aml.schema_validation import validate_record


def test_phase25d_record_validates_and_preserves_test_firewall() -> None:
    record = _record("unit_contract", "PASS", {"value": 1})

    validate_record(record, "phase25d_evidence")
    assert record["phase"] == "PHASE_25D"
    assert record["test_partition_accessed"] is False


def test_bounded_incoming_subgraph_is_exact_for_two_hops() -> None:
    edges = np.asarray([[0, 1, 2, 3, 4, 5], [2, 2, 3, 4, 5, 0]], dtype=np.int64)

    nodes, local_edges, target = bounded_incoming_subgraph(edges, 4, hops=2)

    assert nodes.tolist() == [2, 3, 4]
    assert target == 2
    assert local_edges.tolist() == [[0, 1], [1, 2]]


def test_cohort_selection_returns_equal_deterministic_groups() -> None:
    labels = np.asarray([1] * 6 + [0] * 6 + [1] * 6 + [0] * 6, dtype=np.int64)
    scores = np.asarray(
        [
            *[0.60, 0.65, 0.70, 0.75, 0.80, 0.85],
            *[0.55, 0.60, 0.65, 0.70, 0.75, 0.80],
            *[0.05, 0.10, 0.15, 0.20, 0.25, 0.30],
            *[0.10, 0.15, 0.20, 0.25, 0.30, 0.35],
        ],
        dtype=np.float64,
    )

    selected = _cohort_indices(labels, scores, threshold=0.5, count=5)

    assert len(selected) == 20
    assert len(set(selected)) == 20


def test_calibrators_are_selected_on_internal_folds_and_are_finite() -> None:
    labels = np.asarray([0, 1] * 20, dtype=np.int64)
    probability = np.linspace(0.05, 0.95, labels.size, dtype=np.float64)

    method, diagnostics = _select_calibrator(
        probability, labels, ("temperature", "platt", "isotonic"), 4
    )
    mapping = _fit_calibrator(method, probability, labels)
    calibrated = _apply_calibrator(mapping, probability)

    assert method in {"temperature", "platt", "isotonic"}
    assert set(diagnostics["mean_fold_brier"]) == {"temperature", "platt", "isotonic"}
    assert np.isfinite(calibrated).all()
    assert np.all((calibrated >= 0.0) & (calibrated <= 1.0))


def test_dashboard_adapter_fails_transparently_when_record_is_missing(tmp_path: Path) -> None:
    assert phase25d_status(tmp_path) == {
        "status": "UNAVAILABLE",
        "reason": "PHASE25D_DASHBOARD_INTEGRATION_RECORD_MISSING",
        "path": "evaluation_registry/phase25d/dashboard_integration.json",
    }


def test_dashboard_adapter_rejects_invalid_record(tmp_path: Path) -> None:
    path = tmp_path / "evaluation_registry/phase25d/dashboard_integration.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"phase": "PHASE_25D"}), encoding="utf-8")

    result = phase25d_status(tmp_path)

    assert result["status"] == "UNAVAILABLE"
    assert result["reason"] == "PHASE25D_DASHBOARD_INTEGRATION_RECORD_INVALID"
