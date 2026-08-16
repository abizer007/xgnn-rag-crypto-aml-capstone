"""Offline causality, wavelet, contrastive, and model tests for Phase 6."""

from __future__ import annotations

import inspect
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import torch

from cetra_aml.evaluation.phase6 import (
    augment_histories,
    load_temporal_checkpoint,
    pretrain_temporal,
    train_temporal,
)
from cetra_aml.evaluation.temporal_data import (
    Phase6TemporalData,
    TemporalPartition,
    build_causal_histories,
    load_amlsim_temporal,
    stable_event_order,
)
from cetra_aml.models.__main__ import main
from cetra_aml.models.temporal import (
    TEMPORAL_MODELS,
    ContrastiveTemporalLearner,
    build_temporal_model,
    haar_coefficients,
    haar_decompose,
    nt_xent_loss,
    temporal_model_metadata,
)
from cetra_aml.schema_validation import validate_record


def _config() -> dict[str, Any]:
    return {
        "layers": 1,
        "hidden_dim": 8,
        "head_hidden_dim": 8,
        "history_size": 4,
        "history_signal_dim": 4,
        "time_encoding_dim": 4,
        "dropout": 0.0,
        "optimizer": "adamw",
        "learning_rate": 0.001,
        "weight_decay": 0.0,
        "gradient_clip": 1.0,
        "event_batch_size": 2,
        "weighted_loss": False,
        "device": "cpu",
        "threshold": 0.5,
        "maximum_epochs": 1,
        "early_stopping_patience": 1,
        "attention_heads": 2,
        "wavelet_level": 2,
        "wavelet_padding_rule": "left_zero",
        "wavelet_bands": ["coarse_component", "temporal_scale_detail_components"],
        "wavelet_normalization": "orthonormal_sqrt2",
        "temperature": 0.2,
        "projection_dim": 8,
        "feature_mask_probability": 0.1,
        "event_dropout_probability": 0.1,
        "history_truncation_probability": 0.1,
        "frozen_encoder": False,
        "pretraining_epochs": 1,
        "pretraining_batch_size": 4,
        "pretraining_event_limit": None,
    }


def _partition() -> TemporalPartition:
    endpoints = torch.tensor([[0, 1, 2, 3], [1, 2, 3, 0]], dtype=torch.long)
    history = torch.tensor(
        [
            [
                [0.0, 0.0, 0.0, 0.0],
                [1.0, 0.1, 0.2, 3.0],
                [0.0, 0.0, 0.0, 0.0],
                [0.0, 0.0, 0.0, 0.0],
            ],
            [
                [0.0, 0.0, 0.0, 0.0],
                [-1.0, 0.2, 0.1, 2.0],
                [1.0, 0.3, 0.0, 1.0],
                [0.0, 0.0, 0.0, 0.0],
            ],
            [
                [0.0, 0.0, 0.0, 0.0],
                [1.0, 0.1, 0.2, 2.0],
                [-1.0, 0.2, 0.0, 1.0],
                [1.0, 0.4, 0.1, 0.0],
            ],
            [
                [0.0, 0.0, 0.0, 0.0],
                [-1.0, 0.5, 0.2, 3.0],
                [1.0, 0.2, 0.1, 2.0],
                [-1.0, 0.1, 0.0, 1.0],
            ],
        ],
        dtype=torch.float32,
    )
    mask = torch.tensor(
        [
            [False, True, False, False],
            [False, True, True, False],
            [False, True, True, True],
            [False, True, True, True],
        ]
    )
    return TemporalPartition(
        rows=np.arange(4, dtype=np.int64),
        identifiers=torch.arange(4, dtype=torch.long),
        timestamps=torch.tensor([0, 1, 2, 3], dtype=torch.long),
        endpoints=endpoints,
        edge_features=torch.tensor(
            [[0.1, -1.0, 0.0], [0.2, -0.5, 0.0], [0.3, 0.5, 0.0], [0.4, 1.0, 0.0]]
        ),
        labels=torch.tensor([0.0, 1.0, 0.0, 1.0]),
        source_history=history,
        destination_history=torch.flip(history, dims=(0,)),
        source_mask=mask,
        destination_mask=torch.flip(mask, dims=(0,)),
        original_count=4,
        sampled=False,
    )


def _data() -> Phase6TemporalData:
    partition = _partition()
    return Phase6TemporalData(
        node_features=torch.tensor(
            [
                [1.0, 0.0, 0.5, -0.5],
                [0.0, 1.0, -0.5, 0.5],
                [0.5, 0.5, 1.0, 0.0],
                [-0.5, 0.5, 0.0, 1.0],
            ]
        ),
        train=partition,
        validation=partition,
        test=partition,
        node_feature_names=("in", "out", "weighted_in", "weighted_out"),
        edge_feature_names=("amount", "timestamp", "tx_type"),
        history_feature_names=("direction", "amount", "tx_type", "native_step_delta"),
        dataset_checksum="d" * 64,
        prepared_checksum="p" * 64,
        graph_checksum="g" * 64,
        split_id="amlsim_temporal_v1",
        split_fingerprint="s" * 64,
        split_artifact_checksum="a" * 64,
        feature_fingerprint="f" * 64,
        history_build_seconds=0.1,
        temporal_policy={"prediction_update_order": "predict_before_update"},
        leakage_audit={"status": "PASS"},
    )


def _history_fixture(
    amount: np.ndarray[Any, np.dtype[np.float32]],
    *,
    split_id: str = "amlsim_temporal_v1",
    codes: np.ndarray[Any, np.dtype[np.uint8]] | None = None,
) -> tuple[tuple[np.ndarray[Any, Any], ...], ...]:
    source = np.array([0, 0, 0], dtype=np.int64)
    destination = np.array([1, 1, 1], dtype=np.int64)
    timestamps = np.array([0, 0, 1], dtype=np.int64)
    identifiers = np.array([20, 10, 30], dtype=np.int64)
    split_codes = np.zeros(3, dtype=np.uint8) if codes is None else codes
    return build_causal_histories(
        source=source,
        destination=destination,
        timestamps=timestamps,
        identifiers=identifiers,
        split_codes=split_codes,
        standardized_log_amount=amount,
        standardized_tx_type=np.zeros(3, dtype=np.float32),
        selected_rows=(
            np.array([1, 0, 2]),
            np.array([], dtype=np.int64),
            np.array([], dtype=np.int64),
        ),
        history_size=4,
        split_id=split_id,
    )


def test_event_order_predict_before_update_and_same_timestamp_tie() -> None:
    assert stable_event_order(
        np.array([0, 0, 1], dtype=np.int64), np.array([20, 10, 30], dtype=np.int64)
    ).tolist() == [1, 0, 2]
    histories = _history_fixture(np.array([2.0, 1.0, 3.0], dtype=np.float32))[0]
    source_history, _, source_mask, _ = histories
    assert not source_mask[0].any()  # TX_ID 10 predicts before its own update.
    assert source_mask[1].sum() == 1  # TX_ID 20 sees only earlier TX_ID 10 at the same step.
    assert source_history[1, -1, 1] == 1.0
    assert source_mask[2].sum() == 2


def test_future_event_and_future_spike_cannot_change_earlier_context_or_wavelet() -> None:
    first = _history_fixture(np.array([2.0, 1.0, 3.0], dtype=np.float32))[0][0]
    spiked = _history_fixture(np.array([2.0, 1.0, 9999.0], dtype=np.float32))[0][0]
    assert np.array_equal(first[:2], spiked[:2])
    first_coefficients = haar_coefficients(torch.from_numpy(first[:2]), level=2)
    spiked_coefficients = haar_coefficients(torch.from_numpy(spiked[:2]), level=2)
    assert torch.equal(first_coefficients, spiked_coefficients)


def test_random_split_only_training_events_update_state_and_calls_reset() -> None:
    codes = np.array([0, 1, 2], dtype=np.uint8)
    first = _history_fixture(
        np.array([2.0, 1.0, 3.0], dtype=np.float32),
        split_id="amlsim_stratified_random_v1",
        codes=codes,
    )
    second = _history_fixture(
        np.array([2.0, 1.0, 3.0], dtype=np.float32),
        split_id="amlsim_stratified_random_v1",
        codes=codes,
    )
    assert all(np.array_equal(left, right) for left, right in zip(first[0], second[0], strict=True))
    # Row 2 observes only row 0; held-out row 1 never updates random-split state.
    assert first[0][2][2].sum() == 1


@pytest.mark.parametrize("model_name", TEMPORAL_MODELS)
def test_temporal_models_forward_backward_sparse_contract(model_name: str) -> None:
    data = _data()
    model = build_temporal_model(
        model_name,
        _config(),
        node_feature_dim=4,
        history_feature_dim=4,
        edge_feature_dim=3,
    )
    logits = model(
        data.node_features,
        data.train.endpoints,
        data.train.edge_features,
        data.train.source_history,
        data.train.destination_history,
        data.train.source_mask,
        data.train.destination_mask,
    )
    assert logits.shape == (4,)
    loss = torch.nn.functional.binary_cross_entropy_with_logits(logits, data.train.labels)
    torch.autograd.backward(loss)
    assert torch.isfinite(loss)
    assert all(
        parameter.grad is None or torch.isfinite(parameter.grad).all()
        for parameter in model.parameters()
    )
    metadata = temporal_model_metadata(model, _config())
    assert metadata.history_size == 4
    if "transformer" in model_name or model_name == "wavelet_temporal":
        assert metadata.attention_heads == 2


def test_haar_known_sequence_dimensions_padding_and_backward() -> None:
    values = torch.tensor([[[1.0], [1.0], [1.0], [1.0]]], requires_grad=True)
    detail_one, detail_two, coarse = haar_decompose(values, level=2)
    assert torch.allclose(detail_one, torch.zeros_like(detail_one))
    assert torch.allclose(detail_two, torch.zeros_like(detail_two))
    assert torch.allclose(coarse, torch.tensor([[[2.0]]]))
    coefficients = haar_coefficients(values, level=2)
    assert coefficients.shape == values.shape
    torch.autograd.backward(coefficients.sum())
    assert values.grad is not None and torch.isfinite(values.grad).all()
    with pytest.raises(ValueError, match="divisible"):
        haar_coefficients(torch.ones((1, 3, 1)), level=2)


def test_contrastive_views_pairs_loss_determinism_and_no_label_api() -> None:
    partition = _partition()
    arguments = {
        "feature_mask_probability": 0.2,
        "event_dropout_probability": 0.2,
        "history_truncation_probability": 0.2,
    }
    first = augment_histories(
        partition.source_history,
        partition.source_mask,
        generator=torch.Generator().manual_seed(42),
        **arguments,
    )
    second = augment_histories(
        partition.source_history,
        partition.source_mask,
        generator=torch.Generator().manual_seed(42),
        **arguments,
    )
    assert torch.equal(first[0], second[0]) and torch.equal(first[1], second[1])
    assert "labels" not in inspect.signature(augment_histories).parameters
    representations = torch.nn.functional.normalize(torch.eye(4), dim=1)
    loss = nt_xent_loss(representations, representations, temperature=0.2)
    assert torch.isfinite(loss) and loss > 0
    encoder = build_temporal_model(
        "contrastive_temporal",
        _config(),
        node_feature_dim=4,
        history_feature_dim=4,
        edge_feature_dim=3,
    )
    learner = ContrastiveTemporalLearner(encoder, hidden_dim=8, projection_dim=5)
    assert learner.project(torch.ones((4, 8))).shape == (4, 5)


def test_pretraining_cutoff_checkpoint_and_finetuning_round_trip(tmp_path: Path) -> None:
    data = _data()
    pretraining_path = tmp_path / "pretrained.pt"
    result = pretrain_temporal(data, _config(), seed=42, checkpoint_path=pretraining_path)
    assert result["labels_consumed"] is False
    assert result["maximum_timestamp"] <= 139
    payload = torch.load(pretraining_path, weights_only=True)
    assert payload["labels_consumed"] is False
    trained = train_temporal(
        data,
        "contrastive_temporal",
        _config(),
        seed=42,
        checkpoint_path=tmp_path / "fine_tuned.pt",
        pretrained_checkpoint=pretraining_path,
    )
    restored, checkpoint = load_temporal_checkpoint(trained.checkpoint_path)
    assert restored.model_name == "contrastive_temporal"
    assert checkpoint["pretrained_checkpoint_sha256"] is not None
    leaked_partition = replace(data.train, timestamps=torch.tensor([140, 140, 140, 140]))
    with pytest.raises(ValueError, match="cutoff 139"):
        pretrain_temporal(
            replace(data, train=leaked_partition),
            _config(),
            seed=42,
            checkpoint_path=tmp_path / "rejected.pt",
        )


def test_event_batches_are_causally_isolated() -> None:
    data = _data()
    model = build_temporal_model(
        "temporal_transformer",
        _config(),
        node_feature_dim=4,
        history_feature_dim=4,
        edge_feature_dim=3,
    ).eval()

    def score(start: int, stop: int) -> torch.Tensor:
        return model(
            data.node_features,
            data.test.endpoints[:, start:stop],
            data.test.edge_features[start:stop],
            data.test.source_history[start:stop],
            data.test.destination_history[start:stop],
            data.test.source_mask[start:stop],
            data.test.destination_mask[start:stop],
        )

    with torch.no_grad():
        batched = score(0, 4)
        isolated = torch.cat([score(index, index + 1) for index in range(4)])
    assert torch.allclose(batched, isolated, atol=1e-6)


def test_fixture_model_initialization_and_output_are_deterministic() -> None:
    data = _data()
    torch.manual_seed(42)
    first = build_temporal_model(
        "temporal_gnn", _config(), node_feature_dim=4, history_feature_dim=4, edge_feature_dim=3
    ).eval()
    torch.manual_seed(42)
    second = build_temporal_model(
        "temporal_gnn", _config(), node_feature_dim=4, history_feature_dim=4, edge_feature_dim=3
    ).eval()
    arguments = (
        data.node_features,
        data.test.endpoints,
        data.test.edge_features,
        data.test.source_history,
        data.test.destination_history,
        data.test.source_mask,
        data.test.destination_mask,
    )
    with torch.no_grad():
        assert torch.equal(first(*arguments), second(*arguments))


@pytest.mark.data_integration
@pytest.mark.parametrize("split_id", ("amlsim_stratified_random_v1", "amlsim_temporal_v1"))
def test_real_local_temporal_loader_policy(split_id: str) -> None:
    root = Path(__file__).resolve().parents[1]
    if not (root / "data" / "prepared" / "amlsim" / "transactions.npz").is_file():
        pytest.skip("ignored real-local AMLSim artifacts are absent")
    data = load_amlsim_temporal(
        split_id=split_id,
        row_limits={"train": 100, "validation": 100, "test": 100},
        history_size=4,
        seed=42,
        root=root,
    )
    assert data.leakage_audit["status"] == "PASS"
    assert data.temporal_policy["prediction_update_order"] == "predict_before_update"
    assert data.node_feature_names == ("constant_account_bias",)
    assert torch.all(data.node_features == 1.0)
    if split_id == "amlsim_temporal_v1":
        assert int(data.train.timestamps.max()) <= 139


def test_phase6_manifest_schema() -> None:
    record: dict[str, Any] = {
        "schema_version": "1.0.0",
        "experiment_id": "fixture",
        "task_id": "P026",
        "dataset_id": "amlsim",
        "dataset_checksum": "d",
        "prepared_artifact_checksum": "p",
        "graph_manifest_fingerprint": "g",
        "feature_fingerprint": "f",
        "split_id": "amlsim_temporal_v1",
        "split_fingerprint": "s",
        "split_artifact_checksum": "a",
        "model_name": "temporal_gnn",
        "model_configuration": {},
        "model_configuration_checksum": "c",
        "model_metadata": asdict(
            temporal_model_metadata(
                build_temporal_model(
                    "temporal_gnn",
                    _config(),
                    node_feature_dim=4,
                    history_feature_dim=4,
                    edge_feature_dim=3,
                ),
                _config(),
            )
        ),
        "seed": 42,
        "loss": "BCEWithLogitsLoss_unweighted",
        "optimizer": "adamw",
        "device": {},
        "software_environment": {},
        "start_time": "2026-08-15T00:00:00Z",
        "end_time": "2026-08-15T00:00:01Z",
        "elapsed_time_seconds": 1.0,
        "history_build_seconds": 0.1,
        "training_runtime_seconds": 0.5,
        "pretraining_runtime_seconds": 0.0,
        "peak_ram_megabytes": 1.0,
        "peak_vram_megabytes": 0.0,
        "best_epoch": 1,
        "stopped_epoch": 1,
        "checkpoint": {},
        "predictions": {},
        "metrics": {},
        "training_history": [],
        "partition_metadata": {},
        "temporal_policy": {},
        "wavelet_policy": None,
        "contrastive_pretraining": None,
        "performance": {},
        "leakage_audit": {"status": "PASS"},
        "status": "SUCCEEDED",
        "blocker": None,
        "full_data_result": False,
        "phase_boundary": "P026_P028_TEMPORAL_FOUNDATION_ONLY",
    }
    validate_record(record, "phase6_experiment")


def test_cli_lists_temporal_models(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["list"]) == 0
    listed = __import__("json").loads(capsys.readouterr().out)
    assert set(listed["temporal_models"]) == set(TEMPORAL_MODELS)
