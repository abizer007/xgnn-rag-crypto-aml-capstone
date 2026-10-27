"""Phase 25H temporal, freeze, firewall, and transactional regression tests."""

from __future__ import annotations

import hashlib
import json
import os
import socket
from pathlib import Path
from typing import Any, cast

import numpy as np
import pytest
import torch
from jsonschema import ValidationError

from cetra_aml.data.local import project_root
from cetra_aml.evaluation.phase25h import (
    ASSESSMENT_ROOT,
    FREEZE_RECEIPT_PATH,
    HGB_REPRODUCTION_PATH,
    PROTOCOL_ID,
    assessment_lock,
    build_model_inventory,
    discover_dependency_closure,
    run_final_assessment,
    run_synthetic_rehearsal,
    validate_freeze_receipt,
    verify_file_manifest,
)
from cetra_aml.evaluation.phase25h_data import (
    CutoffDataset,
    build_temporal_scope,
    fit_preprocessing,
)
from cetra_aml.evaluation.phase25h_metrics import complete_metrics
from cetra_aml.models.portability import SparseNodeClassifier
from cetra_aml.schema_validation import validate_record

ROOT = project_root()


def _adversarial_dataset(*, future_edge: bool) -> CutoffDataset:
    base = np.arange(93, dtype=np.float32)
    features = np.stack((base, base + 1, base + 1000, base - 1000)).astype(np.float32)
    if future_edge:
        edges = np.asarray([[0, 0], [1, 2]], dtype=np.int64)
    else:
        edges = np.asarray([[0], [1]], dtype=np.int64)
    return CutoffDataset(
        transaction_ids=np.asarray([10, 20, 30, 40], dtype=np.uint64),
        time_step=np.asarray([1, 2, 3, 4], dtype=np.uint8),
        local_features=features,
        labels=np.asarray([0, 1, -1, -1], dtype=np.int8),
        edge_index=edges,
        global_rows=np.arange(4, dtype=np.int64),
        cutoff_inclusive=4,
        raw_source_sha256={"a": "0" * 64},
        skipped_future_feature_rows=0,
        skipped_future_label_rows=0,
        skipped_invisible_edges=0,
        causal_order_violations_excluded=0,
        fingerprint="1" * 64,
    )


def _gradient(scope: Any, state: dict[str, torch.Tensor]) -> torch.Tensor:
    model = SparseNodeClassifier("gcn", 93, 8, layers=2, dropout=0.0)
    model.load_state_dict(state)
    model.train()
    logits = model(
        torch.from_numpy(scope.features),
        torch.from_numpy(scope.edge_index).long(),
    )
    loss = torch.nn.functional.binary_cross_entropy_with_logits(
        logits[:2], torch.tensor([0.0, 1.0])
    )
    loss.backward()
    return torch.cat([parameter.grad.detach().reshape(-1) for parameter in model.parameters()])


def test_strict_scope_blocks_adversarial_future_normalization_and_gradients() -> None:
    """A future outgoing edge cannot alter strict training tensors or gradients."""
    without_future_edge = _adversarial_dataset(future_edge=False)
    with_future_edge = _adversarial_dataset(future_edge=True)
    preprocessing = fit_preprocessing(
        without_future_edge.local_features, np.asarray([0, 1], dtype=np.int64)
    )
    strict_a = build_temporal_scope(without_future_edge, preprocessing, cutoff_inclusive=2)
    strict_b = build_temporal_scope(with_future_edge, preprocessing, cutoff_inclusive=2)
    assert np.array_equal(strict_a.features, strict_b.features)
    assert np.array_equal(strict_a.edge_index, strict_b.edge_index)
    assert strict_a.fingerprint == strict_b.fingerprint

    torch.manual_seed(25025)
    reference = SparseNodeClassifier("gcn", 93, 8, layers=2, dropout=0.0)
    state = {name: value.detach().clone() for name, value in reference.state_dict().items()}
    assert torch.equal(_gradient(strict_a, state), _gradient(strict_b, state))

    full_a = build_temporal_scope(without_future_edge, preprocessing, cutoff_inclusive=4)
    full_b = build_temporal_scope(with_future_edge, preprocessing, cutoff_inclusive=4)
    assert not torch.equal(_gradient(full_a, state), _gradient(full_b, state))


def test_metrics_preserve_undefined_single_class_values() -> None:
    """Single-class ranking/recall metrics are null with explicit reasons, never fake zeros."""
    result = complete_metrics(
        np.zeros(4, dtype=np.int64),
        np.asarray([0.1, 0.2, 0.3, 0.4], dtype=np.float64),
        threshold=0.5,
    )
    assert result["average_precision"] is None
    assert result["roc_auc"] is None
    assert result["recall"] is None
    assert "average_precision:no_positive_labels" in result["undefined_metrics"]
    assert "roc_auc:single_class_population" in result["undefined_metrics"]


def test_hgb_validation_vector_is_exact_and_test_free() -> None:
    """The genuine Phase 25H HGB vector exactly reproduces both registered metrics."""
    record = json.loads((ROOT / HGB_REPRODUCTION_PATH).read_text(encoding="utf-8"))
    validate_record(record, "phase25h_hgb_reproduction")
    assert record["maximum_metric_delta"] == 0.0
    assert record["split"]["evaluated_rows"] == 7829
    assert record["dataset"]["assessment_feature_rows_decoded"] is False
    assert record["dataset"]["assessment_labels_decoded"] is False
    prediction = ROOT / record["validation_predictions"]["path"]
    assert (
        hashlib.sha256(prediction.read_bytes()).hexdigest()
        == record["validation_predictions"]["sha256"]
    )


def test_corrected_gcn_matrix_and_historical_equivalence_are_complete() -> None:
    """All corrected fits exist separately and all historical vectors have bounded parity."""
    inventory = build_model_inventory(ROOT)
    corrected = [entry for entry in inventory if entry["architecture"] == "gcn"]
    assert len(corrected) == 15
    assert all(
        entry["temporal_fitting_contract"] == "PHASE25H_STRICT_CUTOFF_SCOPED" for entry in corrected
    )
    equivalence = json.loads(
        (ROOT / "evaluation_registry/phase25h/historical_gcn_equivalence.json").read_text(
            encoding="utf-8"
        )
    )
    validate_record(equivalence, "phase25h_gcn_equivalence")
    assert equivalence["all_equivalent_within_tolerance"] is True
    assert equivalence["historical_fitting_contract_compliant"] is False


def test_authorization_schema_rejects_naive_timestamp() -> None:
    """JSON Schema date-time enforcement rejects a timestamp without a UTC offset."""
    candidate = {
        "schema_version": "2.0.0",
        "protocol_id": PROTOCOL_ID,
        "protocol_sha256": "0" * 64,
        "authorized_by_project_owner": True,
        "project_owner_identifier": "owner-1",
        "authorized_at": "2026-10-26T10:00:00",
        "historical_test_exposure_acknowledgment": "I AUTHORIZE THE PHASE 25H FROZEN RETROSPECTIVE ASSESSMENT AND ACKNOWLEDGE PERMANENT HISTORICAL TEST EXPOSURE",
        "assessment_scope": "ELLIPTIC_NATIVE_STEPS_42_49_FROZEN_RETROSPECTIVE_ASSESSMENT_ONLY",
        "no_retuning_acknowledgment": "I ACKNOWLEDGE THAT ASSESSMENT LABELS WILL NOT BE USED FOR RETUNING, MODEL REPLACEMENT, THRESHOLD SELECTION, OR SELECTIVE REPORTING",
    }
    with pytest.raises(ValidationError):
        validate_record(candidate, "phase25h_authorization")


@pytest.mark.parametrize(
    "stage",
    [
        "model_loading",
        "inference",
        "prediction_writing",
        "metric_generation",
        "temporal_aggregation",
        "paired_comparison_generation",
        "final_manifest_writing",
    ],
)
def test_failure_injection_never_promotes_incomplete_final_package(
    tmp_path: Path, stage: str
) -> None:
    """Every mandatory interruption point remains absent from the finalized package."""
    with pytest.raises(RuntimeError, match=f"INJECTED_FAILURE:{stage}"):
        run_synthetic_rehearsal(tmp_path, output_relative=Path("assessment"), failure_at=stage)
    assert not (tmp_path / "assessment/final").exists()
    for run_directory in (tmp_path / "assessment/runs").glob("*"):
        assert (run_directory / "completion.json").is_file()
        assert (run_directory / "record.json").is_file()
        assert (run_directory / "predictions.npz").is_file()


def test_synthetic_recovery_and_idempotence(tmp_path: Path) -> None:
    """Recovery preserves incomplete staging, resumes missing work, and is idempotent."""
    output = Path("assessment")
    with pytest.raises(RuntimeError, match="prediction_writing"):
        run_synthetic_rehearsal(tmp_path, output_relative=output, failure_at="prediction_writing")
    incomplete = list((tmp_path / output / "staging").glob("*/INCOMPLETE.json"))
    assert incomplete
    first = run_synthetic_rehearsal(tmp_path, output_relative=output)
    second = run_synthetic_rehearsal(tmp_path, output_relative=output)
    assert first == second
    assert first["status"] == "COMMITTED"
    assert first["synthetic"] is True
    assert first["test_partition_accessed"] is False
    assert len(first["completed_runs"]) == 13
    assert incomplete[0].is_file()


def test_active_lock_is_never_removed(tmp_path: Path) -> None:
    """A live same-host owner lock blocks a second evaluator."""
    output = tmp_path / "assessment"
    output.mkdir()
    lock = {
        "token": "active",
        "pid": os.getpid(),
        "hostname": socket.gethostname(),
        "created_at": "2026-10-26T00:00:00+00:00",
    }
    (output / "execution.lock.json").write_text(json.dumps(lock), encoding="utf-8")
    with pytest.raises(RuntimeError, match="ACTIVE_PHASE25H_ASSESSMENT_LOCK"):
        with assessment_lock(output):
            pass
    assert json.loads((output / "execution.lock.json").read_text())["token"] == "active"


def test_verified_stale_lock_is_preserved_and_replaced(tmp_path: Path) -> None:
    """An inactive same-host lock is archived, not silently discarded."""
    output = tmp_path / "assessment"
    output.mkdir()
    stale = {
        "token": "stale-token",
        "pid": 999_999_999,
        "hostname": socket.gethostname(),
        "created_at": "2020-01-01T00:00:00+00:00",
    }
    (output / "execution.lock.json").write_text(json.dumps(stale), encoding="utf-8")
    with assessment_lock(output) as acquired:
        assert acquired["token"] != "stale-token"
    assert (output / "execution.lock.stale.stale-token.json").is_file()
    assert not (output / "execution.lock.json").exists()


@pytest.mark.parametrize(
    "relative",
    [
        "src/model.py",
        "src/metrics.py",
        "src/graph_normalization.py",
        "src/preprocessing.py",
        "schemas/result.schema.json",
        "configs/protocol.yaml",
    ],
)
def test_dependency_manifest_rejects_each_scientific_drift_category(
    tmp_path: Path, relative: str
) -> None:
    """Content hashing rejects transitive model, metric, graph, preprocessing, schema, and config drift."""
    path = tmp_path / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("frozen\n", encoding="utf-8")
    entry = {
        "path": relative,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "bytes": path.stat().st_size,
    }
    verify_file_manifest(tmp_path, [entry])
    path.write_text("drifted\n", encoding="utf-8")
    with pytest.raises(ValueError, match="drift"):
        verify_file_manifest(tmp_path, [entry])


def test_freeze_closure_contains_required_scientific_dependencies() -> None:
    """The automatic closure includes the model, metrics, preprocessing, schema, and config layers."""
    paths = {path.relative_to(ROOT).as_posix() for path in discover_dependency_closure(ROOT)}
    required = {
        "src/cetra_aml/models/gnn.py",
        "src/cetra_aml/evaluation/phase25h_metrics.py",
        "src/cetra_aml/evaluation/phase25h_data.py",
        "src/cetra_aml/schema_validation.py",
        "src/cetra_aml/schemas/phase25h_assessment_run.schema.json",
        "configs/models/phase25h/final_evaluation_protocol.yaml",
    }
    assert required <= paths


def test_invalid_authorization_never_calls_protected_loader(tmp_path: Path) -> None:
    """The assessment loader is unreachable when authorization is malformed."""
    template = json.loads(
        (ROOT / "configs/models/phase25h/owner_authorization.template.json").read_text(
            encoding="utf-8"
        )
    )
    authorization = tmp_path / "authorization.json"
    authorization.write_text(json.dumps(template), encoding="utf-8")
    called = False

    def protected_loader(*_args: Any, **_kwargs: Any) -> Any:
        nonlocal called
        called = True
        raise AssertionError("protected loader must not be called")

    with pytest.raises(ValidationError):
        run_final_assessment(
            authorization,
            root=ROOT,
            device_name="cpu",
            protected_loader=cast(Any, protected_loader),
        )
    assert called is False


def test_freeze_receipt_preserves_pre_assessment_snapshot_after_execution() -> None:
    """The immutable receipt retains its freeze-time state after authorized execution."""
    private_authorization = ROOT / "evaluation_registry/phase25h/owner_authorization.json"
    private_assessment = ROOT / ASSESSMENT_ROOT
    if not private_authorization.is_file() or not private_assessment.is_dir():
        pytest.skip("private Phase 25H authorization and assessment artifacts are not distributed")
    result = validate_freeze_receipt(ROOT)
    assert result["status"] == "PASS"
    assert result["selected_model_count"] == 31
    receipt = json.loads((ROOT / FREEZE_RECEIPT_PATH).read_text(encoding="utf-8"))
    assert receipt["authorization"]["present_at_freeze"] is False
    assert ASSESSMENT_ROOT.parts[0] == "artifacts"
    assert all(
        path.startswith("artifacts/phase25h/assessment/") for path in receipt["expected_outputs"]
    )
    assert private_authorization.is_file()
    real_assessment = private_assessment
    assert (real_assessment / "final/execution_manifest.json").is_file()
    assert len(list((real_assessment / "runs").glob("*/completion.json"))) == 31
