"""Offline architecture, leakage and training tests for Phase 5."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import torch

from cetra_aml.evaluation.gnn_data import (
    GraphPartition,
    Phase5GraphData,
    _required,
    audit_topology_policy,
    load_amlsim_graph,
)
from cetra_aml.evaluation.phase5 import load_checkpoint, train_gnn
from cetra_aml.evaluation.readiness import require_view_for_split
from cetra_aml.models.__main__ import main
from cetra_aml.models.gnn import SUPPORTED_MODELS, build_model, model_metadata
from cetra_aml.schema_validation import validate_record


def _partition() -> GraphPartition:
    edge_index = torch.tensor([[0, 1, 2, 3], [1, 2, 3, 0]], dtype=torch.long)
    return GraphPartition(
        rows=np.arange(4, dtype=np.int64),
        identifiers=torch.arange(4, dtype=torch.long),
        edge_index=edge_index,
        edge_features=torch.tensor(
            [[0.1, -1.0, 0.0], [0.2, -0.5, 0.0], [0.3, 0.5, 0.0], [0.4, 1.0, 0.0]]
        ),
        labels=torch.tensor([0.0, 1.0, 0.0, 1.0]),
        original_count=4,
        sampled=False,
    )


def _graph_data() -> Phase5GraphData:
    partition = _partition()
    return Phase5GraphData(
        node_features=torch.tensor(
            [
                [1.0, 0.0, 0.5, -0.5],
                [0.0, 1.0, -0.5, 0.5],
                [0.5, 0.5, 1.0, 0.0],
                [-0.5, 0.5, 0.0, 1.0],
            ]
        ),
        message_edge_index=partition.edge_index,
        train=partition,
        validation=partition,
        test=partition,
        node_feature_names=("in", "out", "weighted_in", "weighted_out"),
        edge_feature_names=("amount", "timestamp", "tx_type"),
        dataset_checksum="d" * 64,
        prepared_checksum="p" * 64,
        graph_checksum="g" * 64,
        split_id="amlsim_stratified_random_v1",
        split_fingerprint="s" * 64,
        split_artifact_checksum="a" * 64,
        feature_fingerprint="f" * 64,
        leakage_audit={"status": "PASS"},
    )


def _config() -> dict[str, Any]:
    return {
        "layers": 2,
        "hidden_dim": 8,
        "head_hidden_dim": 8,
        "dropout": 0.0,
        "activation": "relu",
        "normalization": "none",
        "optimizer": "adamw",
        "learning_rate": 0.001,
        "weight_decay": 0.0,
        "gradient_clip": 1.0,
        "edge_batch_size": 2,
        "weighted_loss": False,
        "device": "cpu",
        "maximum_epochs": 1,
        "early_stopping_patience": 1,
        "attention_heads": 2,
        "attention_dropout": 0.0,
        "attention_concatenate": True,
        "aggregation": "mean",
    }


@pytest.mark.parametrize("model_name", SUPPORTED_MODELS)
def test_registered_models_forward_backward_and_metadata(model_name: str) -> None:
    data = _graph_data()
    config = _config()
    model = build_model(model_name, config, node_feature_dim=4, edge_feature_dim=3)
    logits = model(
        data.node_features,
        data.message_edge_index,
        data.train.edge_index,
        data.train.edge_features,
    )
    assert logits.shape == (4,)
    loss = torch.nn.functional.binary_cross_entropy_with_logits(logits, data.train.labels)
    assert torch.isfinite(loss)
    loss.backward()
    assert any(parameter.grad is not None for parameter in model.parameters())
    metadata = model_metadata(model, config)
    assert metadata.parameter_count > 0
    assert metadata.layers == 2


def test_deterministic_fixture_and_invalid_model() -> None:
    data = _graph_data()
    torch.manual_seed(42)
    first = build_model("gcn", _config(), node_feature_dim=4, edge_feature_dim=3)
    torch.manual_seed(42)
    second = build_model("gcn", _config(), node_feature_dim=4, edge_feature_dim=3)
    assert torch.equal(
        first(
            data.node_features,
            data.message_edge_index,
            data.train.edge_index,
            data.train.edge_features,
        ),
        second(
            data.node_features,
            data.message_edge_index,
            data.train.edge_index,
            data.train.edge_features,
        ),
    )
    with pytest.raises(ValueError, match="unsupported model"):
        build_model("dense_cheat", _config(), node_feature_dim=4, edge_feature_dim=3)


def test_malformed_graph_missing_feature_and_endpoint_fail_closed() -> None:
    data = _graph_data()
    model = build_model("gcn", _config(), node_feature_dim=4, edge_feature_dim=3)
    with pytest.raises(ValueError, match="shape"):
        model.encode(data.node_features, torch.tensor([0, 1]))
    with pytest.raises(ValueError, match="missing node endpoint"):
        model.encode(data.node_features, torch.tensor([[0], [99]], dtype=torch.long))
    with pytest.raises(ValueError, match="align"):
        model(
            data.node_features,
            data.message_edge_index,
            data.train.edge_index,
            torch.ones((3, 3)),
        )
    with pytest.raises(ValueError, match="missing required features"):
        _required({"amount": np.ones(1)}, ("amount", "timestamp"), "fixture")


def test_skip_gcn_has_computationally_effective_residual_path() -> None:
    data = _graph_data()
    config = {**_config(), "layers": 1}
    ordinary = build_model("gcn", config, node_feature_dim=4, edge_feature_dim=3)
    skipped = build_model("skip_gcn", config, node_feature_dim=4, edge_feature_dim=3)
    with torch.no_grad():
        for parameter in ordinary.encoder.layers[0].parameters():
            parameter.zero_()
        for parameter in skipped.encoder.layers[0].parameters():
            parameter.zero_()
        projection = skipped.encoder.skip_projections[0]
        assert isinstance(projection, torch.nn.Linear)
        projection.weight.copy_(torch.eye(8, 4))
    ordinary_embedding = ordinary.encode(data.node_features, data.message_edge_index)
    skipped_embedding = skipped.encode(data.node_features, data.message_edge_index)
    assert torch.count_nonzero(ordinary_embedding) == 0
    assert torch.count_nonzero(skipped_embedding) > 0
    assert model_metadata(skipped, config).residual_path is not None


def test_topology_and_temporal_cutoff_enforcement() -> None:
    codes = np.array([0, 0, 1, 2], dtype=np.uint8)
    timestamps = np.array([0, 139, 140, 170], dtype=np.int64)
    audit = audit_topology_policy(
        codes, np.array([0, 1]), timestamps, split_id="amlsim_temporal_v1"
    )
    assert audit["future_edges_visible"] is False
    assert audit["training_timestamp_maximum"] == 139
    with pytest.raises(ValueError, match="held-out"):
        audit_topology_policy(codes, np.array([0, 2]), timestamps, split_id="amlsim_temporal_v1")
    leaked_codes = np.zeros(4, dtype=np.uint8)
    with pytest.raises(ValueError, match="cutoff"):
        audit_topology_policy(
            leaked_codes, np.array([0, 2]), timestamps, split_id="amlsim_temporal_v1"
        )


def test_phase4_feature_registry_still_rejects_full_graph_temporal_view() -> None:
    with pytest.raises(ValueError, match="not authorized"):
        require_view_for_split("amlsim", "F2", "temporal")


@pytest.mark.data_integration
@pytest.mark.parametrize("split_id", ("amlsim_stratified_random_v1", "amlsim_temporal_v1"))
def test_real_local_split_loader_integration(split_id: str) -> None:
    root = Path(__file__).resolve().parents[1]
    if not (root / "data" / "prepared" / "amlsim" / "transactions.npz").is_file():
        pytest.skip("ignored real-local AMLSim artifacts are absent")
    data = load_amlsim_graph(
        split_id=split_id,
        row_limits={"train": 100, "validation": 100, "test": 100},
        seed=42,
        root=root,
    )
    assert data.message_edge_index.shape == (2, 100)
    assert data.leakage_audit["status"] == "PASS"
    assert data.split_id == split_id


@pytest.mark.parametrize("model_name", SUPPORTED_MODELS)
def test_cpu_smoke_and_checkpoint_round_trip(model_name: str, tmp_path: Path) -> None:
    data = _graph_data()
    result = train_gnn(
        data,
        model_name,
        _config(),
        seed=42,
        checkpoint_path=tmp_path / f"{model_name}.pt",
    )
    assert result.best_epoch == 1
    restored, payload = load_checkpoint(result.checkpoint_path)
    assert restored.model_name == model_name
    assert payload["split_fingerprint"] == data.split_fingerprint


def test_phase5_manifest_schema_and_cli_list(capsys: pytest.CaptureFixture[str]) -> None:
    record: dict[str, Any] = {
        "schema_version": "1.0.0",
        "experiment_id": "fixture",
        "task_id": "P022",
        "dataset_id": "amlsim",
        "dataset_checksum": "d",
        "prepared_artifact_checksum": "p",
        "graph_manifest_fingerprint": "g",
        "feature_fingerprint": "f",
        "split_id": "amlsim_temporal_v1",
        "split_fingerprint": "s",
        "split_artifact_checksum": "a",
        "model_name": "gcn",
        "model_configuration": {},
        "model_configuration_checksum": "c",
        "model_metadata": asdict(
            model_metadata(
                build_model("gcn", _config(), node_feature_dim=4, edge_feature_dim=3), _config()
            )
        ),
        "seed": 42,
        "loss": "BCEWithLogitsLoss",
        "optimizer": "adamw",
        "device": {},
        "software_environment": {},
        "start_time": "2026-08-15T00:00:00Z",
        "end_time": "2026-08-15T00:00:01Z",
        "elapsed_time_seconds": 1.0,
        "training_runtime_seconds": 0.5,
        "peak_ram_megabytes": 1.0,
        "peak_vram_megabytes": 0.0,
        "best_epoch": 1,
        "stopped_epoch": 1,
        "checkpoint": {},
        "predictions": {},
        "metrics": {},
        "training_history": [],
        "partition_metadata": {},
        "feature_policy": {},
        "graph_policy": {},
        "leakage_audit": {"status": "PASS"},
        "status": "SUCCEEDED",
        "blocker": None,
        "full_data_result": False,
        "phase_boundary": "STATIC_ONLY",
    }
    validate_record(record, "phase5_experiment")
    assert main(["list"]) == 0
    listed = __import__("json").loads(capsys.readouterr().out)
    assert set(listed["static_models"]) == set(SUPPORTED_MODELS)
    assert set(SUPPORTED_MODELS).issubset(listed["models"])
