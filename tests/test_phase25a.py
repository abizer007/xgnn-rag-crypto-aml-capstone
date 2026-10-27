from __future__ import annotations

import copy
from pathlib import Path

import numpy as np
import pytest
from jsonschema.exceptions import ValidationError

from cetra_aml.evaluation.phase25 import (
    alert_budget_metrics,
    calibration_metrics,
    load_phase25_config,
    select_validation_threshold,
    topology_edges,
    validate_phase25_config,
    validation_metrics,
)
from cetra_aml.schema_validation import validate_record


def config_path() -> Path:
    return Path(__file__).parents[1] / "configs/models/phase25a/gpu_convergence_pilot.yaml"


def test_phase25_config_enforces_epoch_and_firewall_contracts() -> None:
    config = load_phase25_config(config_path())
    assert config["training"]["maximum_epochs"] == 200
    assert config["training"]["minimum_diagnostic_epochs"] == 100
    assert config["training"]["early_stopping_patience"] == 20
    assert config["execution"]["test_partition_access"] == "forbidden"
    assert config["execution"]["allow_cpu_fallback"] is False
    invalid = copy.deepcopy(config)
    invalid["training"]["maximum_epochs"] = 201
    with pytest.raises(ValueError, match="maximum_epochs"):
        validate_phase25_config(invalid)
    invalid = copy.deepcopy(config)
    invalid["execution"]["test_partition_access"] = "allowed"
    with pytest.raises(ValueError, match="forbid"):
        validate_phase25_config(invalid)


def test_topology_controls_are_deterministic_and_preserve_shape() -> None:
    edges = np.array([[0, 1, 2, 3], [1, 2, 3, 0]], dtype=np.int64)
    assert np.array_equal(topology_edges(edges, "real", seed=7), edges)
    assert topology_edges(edges, "no_edge", seed=7).shape == (2, 0)
    first = topology_edges(edges, "shuffled", seed=7)
    second = topology_edges(edges, "shuffled", seed=7)
    assert np.array_equal(first, second)
    assert np.array_equal(first[0], edges[0])
    assert sorted(first[1].tolist()) == sorted(edges[1].tolist())


def test_validation_threshold_and_metrics_use_only_supplied_partition() -> None:
    labels = np.array([0, 0, 0, 1, 1], dtype=np.int64)
    scores = np.array([0.05, 0.2, 0.4, 0.6, 0.9], dtype=np.float64)
    selected = select_validation_threshold(labels, scores)
    assert 0.0 <= selected["threshold"] <= 1.0
    metrics = validation_metrics(
        labels,
        scores,
        threshold=selected["threshold"],
        bins=5,
        budgets=[1, 3],
    )
    assert metrics["average_precision"] == pytest.approx(1.0)
    assert metrics["threshold_policy"] == "validation_f1_maximum"
    assert metrics["alert_budgets"][0]["effective_budget"] == 1
    assert metrics["calibration"]["calibration_status"] == "UNCALIBRATED_DIAGNOSTIC"


def test_calibration_and_alert_budget_guards() -> None:
    labels = np.array([0, 1], dtype=np.int64)
    scores = np.array([0.1, 0.9], dtype=np.float64)
    assert calibration_metrics(labels, scores, bins=2)["brier"] == pytest.approx(0.01)
    with pytest.raises(ValueError, match="at least two"):
        calibration_metrics(labels, scores, bins=1)
    budget = alert_budget_metrics(labels, scores, [10])[0]
    assert budget["effective_budget"] == 2
    assert budget["recall"] == 1.0


def test_phase25_schema_requires_test_firewall() -> None:
    record = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25A",
        "experiment_id": "fixture",
        "status": "SUCCEEDED",
        "configuration_fingerprint": "a" * 64,
        "git_revision": "fixture",
        "dataset": {
            "dataset_id": "fixture",
            "prepared_checksum": "fixture",
            "feature_fingerprint": "fixture",
        },
        "split": {
            "split_id": "fixture",
            "split_fingerprint": "fixture",
            "split_checksum": "fixture",
        },
        "model": {},
        "training": {},
        "selection": {},
        "metrics": {},
        "gpu": {},
        "artifacts": {},
        "provenance": {},
        "test_partition_accessed": False,
    }
    validate_record(record, "phase25_experiment")
    record["test_partition_accessed"] = True
    with pytest.raises(ValidationError):
        validate_record(record, "phase25_experiment")
