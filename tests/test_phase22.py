"""CPU/offline scientific-integrity regression tests for Phase22 comparisons."""

from __future__ import annotations

import copy
from pathlib import Path

import numpy as np
import pytest

from cetra_aml.evaluation.phase21.contracts import Predictions, binding, digest, write
from cetra_aml.evaluation.phase21.metrics import metrics
from cetra_aml.evaluation.phase21.statistics import bootstrap, holm
from cetra_aml.evaluation.phase22.contracts import SEEDS, TASKS, match, paired_delta, protocol
from cetra_aml.evaluation.phase22.execution import resume
from cetra_aml.evaluation.phase22.validation import blocked_contract


def parents() -> tuple[dict, dict, dict]:
    a = dict(
        dataset="amlsim",
        split="temporal",
        split_fingerprint="split",
        feature_fingerprint="features",
        dataset_fingerprint="dataset",
        target_unit="transaction",
        seed=13,
        configuration={"lambda_subgraph": 0.5, "learning_rate": 0.001, "device": "cpu"},
    )
    b = copy.deepcopy(a)
    b["configuration"].update(lambda_subgraph=0.0, device="cuda")
    return a, b, {"changed_keys": ["lambda_subgraph"]}


def test_one_factor_and_runtime_device() -> None:
    a, b, c = parents()
    assert match(a, b, c)
    b["configuration"]["learning_rate"] = 0.01
    with pytest.raises(ValueError, match="ONE_FACTOR"):
        match(a, b, c)


@pytest.mark.parametrize(
    "key,value",
    [
        ("seed", 42),
        ("target_unit", "subgraph"),
        ("split_fingerprint", "other"),
        ("feature_fingerprint", "other"),
        ("dataset", "ethereum"),
    ],
)
def test_no_incompatible_pair(key: str, value: object) -> None:
    a, b, c = parents()
    b[key] = value
    with pytest.raises(ValueError, match="MATCHING_FAILURE"):
        match(a, b, c)


def test_metric_parity_and_collapse() -> None:
    p = Predictions(np.array(["a", "b", "c"]), np.array([0, 1, 0]), np.array([0.1, 0.3, 0.2]))
    d = paired_delta(p, p)
    assert d["illicit_pr_auc"] == 0
    assert d["mcc"] is None
    assert metrics(p)["predicted_positive_count"] == 0
    assert d["brier"] == metrics(p)["brier"] - metrics(p)["brier"]
    with pytest.raises(ValueError, match="align"):
        paired_delta(p, Predictions(p.ids[::-1], p.labels, p.scores))
    with pytest.raises(ValueError, match="unknown labels"):
        Predictions(p.ids, np.array([-1, 1, 0]), p.scores)


def test_freeze_detects_mutation(tmp_path: Path) -> None:
    p = {"seeds": SEEDS, "tasks": TASKS, "bindings": [], "local_bindings": []}
    p["fingerprint"] = digest(p)
    path = tmp_path / "evaluation_registry/phase22_protocol.yaml"
    write(path, p)
    assert protocol(tmp_path)["fingerprint"] == p["fingerprint"]
    p["seeds"] = [1, 2, 3, 4, 5]
    write(path, p)
    with pytest.raises(ValueError, match="PROTOCOL_CHANGED"):
        protocol(tmp_path)


def test_resume_checksum_and_failed_run(tmp_path: Path) -> None:
    artifact = tmp_path / "a.bin"
    artifact.write_bytes(b"unchanged")
    p = {"fingerprint": "abc"}
    r = {
        "protocol_fingerprint": "abc",
        "status": "VALID",
        "run_id": "run",
        "prediction": binding(artifact, tmp_path),
        "checkpoint": binding(artifact, tmp_path),
    }
    path = tmp_path / "receipt.json"
    write(path, r)
    assert resume(path, p, tmp_path) == r
    artifact.write_bytes(b"changed")
    with pytest.raises(ValueError, match="binding mismatch"):
        resume(path, p, tmp_path)
    r["status"] = "FAILED"
    write(path, r)
    with pytest.raises(ValueError, match="EXPLICIT_REPAIR"):
        resume(path, p, tmp_path)


@pytest.mark.parametrize(
    "task", ["P172", "P176", "P177", "P178", "P180", "P181", "P182", "P183", "P184"]
)
def test_blocked_never_zero_filled(task: str) -> None:
    r = {"task_id": task, "blocker": "upstream missing", "metrics": None, "status": "BLOCKED"}
    blocked_contract(r)
    r["metrics"] = {"score": 0}
    with pytest.raises(ValueError, match="SCIENTIFIC_RESULT"):
        blocked_contract(r)


def test_existing_group_statistics_reused() -> None:
    p = Predictions(
        np.array(["a", "b", "c", "d"]), np.array([0, 1, 0, 1]), np.array([0.1, 0.8, 0.2, 0.9])
    )
    result = bootstrap(p, np.array([0, 0, 1, 1]), seed=42, resamples=10, b=p)
    assert result["intervals"]["illicit_pr_auc"]["low"] == 0
    assert holm([0.01, 0.04]) == [0.02, 0.04]


def test_temporal_causality_never_disabled() -> None:
    from cetra_aml.evaluation.phase21.contracts import temporal_isolation

    with pytest.raises(ValueError, match="temporal leakage"):
        temporal_isolation(np.array([1, 3]), np.array([2]), np.array([4]))


def test_dashboard_view_is_read_only() -> None:
    from cetra_aml.dashboard.fixtures import fixture_package
    from cetra_aml.dashboard.view_models import build_view

    p = fixture_package("ethereum")
    before = digest(p)
    build_view(p)
    assert digest(p) == before


def test_historical_phase12_checksum_still_enforced(monkeypatch: pytest.MonkeyPatch) -> None:
    from scripts import validate_phase12

    original = validate_phase12.file_sha256

    def tampered(path: Path) -> str:
        return "0" * 64 if path.name == "phase12_dataset_roles.yaml" else original(path)

    monkeypatch.setattr(validate_phase12, "file_sha256", tampered)
    with pytest.raises(
        ValueError, match=r"evidence artifact changed: data_registry/dataset_roles\.yaml"
    ):
        validate_phase12.validate()
