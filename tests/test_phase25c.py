from __future__ import annotations

from pathlib import Path

import numpy as np
import torch

from cetra_aml.evaluation import mda_b
from cetra_aml.evaluation.phase7_data import Phase7Partition
from cetra_aml.evaluation.phase25c import (
    _camouflage_on_device,
    _read_temporal_subgraph_records,
    _resolved_model_config,
    load_graph_config,
    load_native_config,
    probability_calibration_summary,
)
from cetra_aml.evaluation.phase25c_graph import _restricted_data, _training_view
from cetra_aml.evaluation.temporal_data import TemporalPartition


def _root() -> Path:
    return Path(__file__).parents[1]


def _partition() -> Phase7Partition:
    count = 4
    history_size = 4
    temporal = TemporalPartition(
        rows=np.arange(count, dtype=np.int64),
        identifiers=torch.arange(count),
        timestamps=torch.arange(count),
        endpoints=torch.tensor([[0, 0, 1, 1], [1, 2, 2, 0]]),
        edge_features=torch.ones((count, 3)),
        labels=torch.tensor([0.0, 1.0, 0.0, 1.0]),
        source_history=torch.ones((count, history_size, 4)),
        destination_history=torch.ones((count, history_size, 4)),
        source_mask=torch.ones((count, history_size), dtype=torch.bool),
        destination_mask=torch.ones((count, history_size), dtype=torch.bool),
        original_count=count,
        sampled=False,
    )
    return Phase7Partition(
        temporal=temporal,
        motif_roles=torch.ones((count, 10)),
        subgraph_features=torch.ones((count, 8)),
        relation_features=torch.ones((count, 4)),
    )


def test_phase25c_configs_freeze_cuda_budget_and_test_firewall() -> None:
    native = load_native_config(_root() / "configs/models/phase25c/native_motif_and_rare.yaml")
    graph = load_graph_config(_root() / "configs/models/phase25c/elliptic_graph_audit.yaml")
    assert native["training"]["maximum_epochs"] == 200
    assert native["training"]["minimum_diagnostic_epochs"] == 20
    assert native["training"]["test_partition_access"] == "forbidden"
    assert graph["training"]["minimum_diagnostic_epochs"] == 100
    assert graph["training"]["test_partition_access"] == "forbidden"
    assert graph["scientific_contract"]["post_validation_feature_tensorization"] == "forbidden"
    assert native["seeds"] == graph["seeds"] == [13, 29, 42, 71, 101]


def test_phase25c_temporal_subgraph_view_excludes_future_and_has_no_overlap() -> None:
    train, validation, audit = _read_temporal_subgraph_records(
        _root(), train_end=139, validation_end=169
    )
    assert len(train) == 521
    assert len(validation) == 122
    assert all(record.end_timestamp <= 139 for record in train)
    assert all(140 <= record.end_timestamp <= 169 for record in validation)
    assert audit["excluded_locked_test_record_count"] == 139
    assert audit["train_validation_transaction_overlap"] == 0


def test_phase25c_camouflage_is_deterministic_and_does_not_mutate_input() -> None:
    partition = _partition()
    first = _camouflage_on_device(partition, probability=0.5, seed=25)
    second = _camouflage_on_device(partition, probability=0.5, seed=25)
    assert torch.equal(first.temporal.source_mask, second.temporal.source_mask)
    assert torch.equal(first.temporal.destination_mask, second.temporal.destination_mask)
    assert torch.count_nonzero(partition.temporal.source_history) == 64
    assert torch.count_nonzero(first.temporal.source_history) < 64


def test_phase25c_calibration_helper_is_finite() -> None:
    result = probability_calibration_summary(
        np.asarray([0, 0, 1, 1], dtype=np.int64),
        np.asarray([0.1, 0.4, 0.6, 0.9], dtype=np.float64),
    )
    assert result["brier"] >= 0.0
    assert result["ece"] >= 0.0


def test_phase25c_ablation_overrides_isolate_channels_and_auxiliary_losses() -> None:
    config = load_native_config(_root() / "configs/models/phase25c/native_motif_and_rare.yaml")
    without_relation = _resolved_model_config(config, "without_relation")
    assert without_relation["active_channels"] == ["temporal", "subgraph", "motif"]
    without_auxiliary = _resolved_model_config(config, "without_auxiliary_losses")
    assert without_auxiliary["active_channels"] == [
        "temporal",
        "subgraph",
        "motif",
        "relation",
    ]
    assert {
        without_auxiliary[name]
        for name in (
            "lambda_subgraph",
            "lambda_typology",
            "lambda_camouflage",
            "lambda_cross_scale",
        )
    } == {0.0}


def test_phase25c_graph_tensor_firewall_excludes_future_nodes_from_fit_and_validation() -> None:
    rows = 6
    local = np.arange(rows * 93, dtype=np.float32).reshape(rows, 93)
    data = mda_b.TransactionData(
        dataset_id="elliptic",
        transaction_ids=np.arange(100, 100 + rows, dtype=np.uint64),
        time_step=np.asarray([0, 0, 1, 2, 3, 4], dtype=np.uint8),
        local_features=local,
        aggregated_features=np.zeros((rows, 72), dtype=np.float32),
        behavioral_features=np.empty((rows, 0), dtype=np.float32),
        labels=np.asarray([0, 1, 0, 1, 0, 1], dtype=np.int8),
        edge_index=np.asarray([[0, 2, 3, 4], [2, 3, 4, 5]], dtype=np.int64),
        dataset_fingerprint="fixture",
        prepared_checksum="fixture",
    )
    train = np.asarray([0, 1, 2], dtype=np.int64)
    validation = np.asarray([3, 4], dtype=np.int64)
    restricted, train_rows, validation_rows, audit = _restricted_data(data, train, validation)
    assert len(restricted.labels) == 5
    assert audit["post_validation_rows_excluded_from_tensors"] == 1
    assert audit["post_validation_feature_rows_tensorized"] is False
    assert np.array_equal(train_rows, train)
    assert np.array_equal(validation_rows, validation)
    inputs, _ = mda_b.prepare_inputs(restricted, train_rows, "elliptic_temporal_v1")
    native, edges, supervised, fit_audit = _training_view(
        inputs, restricted, train_rows, train_end=1
    )
    assert native.shape[0] == 3
    assert edges.shape == (2, 1)
    assert torch.equal(supervised, torch.tensor([0, 1, 2]))
    assert fit_audit["post_training_feature_rows_tensorized_during_fit"] is False
