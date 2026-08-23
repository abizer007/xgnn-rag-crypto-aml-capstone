from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
import torch
import yaml

from cetra_aml.evaluation.mda_b import (
    _feature_view,
    _fit_transform,
    _invalidate_test,
    _reserve_test,
    load_partition_indices,
    secondary_adapter_smoke,
)
from cetra_aml.losses.rare_event import pairwise_ranking_loss, training_class_weights
from cetra_aml.models.portability import (
    AvailabilityAwareFusion,
    DatasetInputProjection,
    PortableTransactionModel,
    SparseNodeClassifier,
    build_causal_context,
    task_adapter,
)


def _context(
    edge_index: np.ndarray[tuple[int, int], np.dtype[np.int64]],
    *,
    times: list[int] | None = None,
) -> object:
    features = np.arange(12, dtype=np.float32).reshape(4, 3)
    time_step = np.asarray(times or [1, 2, 3, 4], dtype=np.uint8)
    return build_causal_context(features, time_step, edge_index, strict_temporal=True)


def test_adapter_dispatch_preserves_target_units_and_availability() -> None:
    elliptic = task_adapter("elliptic")
    ethereum = task_adapter("ethereum_fraud")
    yelp = task_adapter("yelpchi")
    assert elliptic.target_unit == "transaction_node"
    assert elliptic.native_input_dim == 93
    assert elliptic.availability().tolist() == [True, True, True, False]
    assert ethereum.target_unit == "account_address"
    assert ethereum.availability().tolist() == [False, False, False, False]
    assert yelp.available_channels == ("relation",)


def test_unsupported_auxiliary_head_is_rejected() -> None:
    adapter = task_adapter("elliptic")
    adapter.require_supported_head("transaction_risk")
    with pytest.raises(ValueError, match="unavailable"):
        adapter.require_supported_head("source_alert_subgraph")


def test_projection_dimension_and_missingness_contract() -> None:
    projection = DatasetInputProjection(3, 5)
    assert projection(torch.zeros(2, 3)).shape == (2, 5)
    with pytest.raises(ValueError, match="feature width"):
        projection(torch.zeros(2, 4))
    with pytest.raises(ValueError, match="finite"):
        projection(torch.tensor([[0.0, float("nan"), 0.0]]))


def test_availability_mask_assigns_exact_zero_gate_mass() -> None:
    fusion = AvailabilityAwareFusion(3)
    channels = torch.randn(5, 4, 3)
    available = torch.tensor([True, False, True, False])
    fused, gates = fusion(channels, available)
    assert fused.shape == (5, 3)
    assert torch.all(gates[:, 1] == 0)
    assert torch.all(gates[:, 3] == 0)
    assert torch.allclose(gates.sum(dim=1), torch.ones(5))


def test_numeric_zero_is_not_a_missing_channel_marker() -> None:
    fusion = AvailabilityAwareFusion(2)
    zero_channels = torch.zeros(1, 4, 2)
    _, gates = fusion(zero_channels, torch.tensor([True, False, False, False]))
    assert gates.tolist() == [[1.0, 0.0, 0.0, 0.0]]
    with pytest.raises(ValueError, match="at least one"):
        fusion(zero_channels, torch.zeros(4, dtype=torch.bool))


def test_portable_forward_backward_is_finite() -> None:
    model = PortableTransactionModel(
        3,
        4,
        2,
        2,
        latent_dim=4,
        available_channels=("temporal", "structural", "motif"),
        dropout=0.0,
    )
    logits, embedding, gates = model(
        torch.randn(6, 3), torch.randn(6, 4), torch.randn(6, 2), torch.randn(6, 2)
    )
    loss = torch.nn.functional.binary_cross_entropy_with_logits(
        logits, torch.tensor([0.0, 1.0, 0.0, 1.0, 0.0, 1.0])
    )
    loss.backward()  # type: ignore[no-untyped-call]
    assert torch.isfinite(loss)
    assert embedding.shape == (6, 4)
    assert torch.all(gates[:, 3] == 0)


@pytest.mark.parametrize("architecture", ["gcn", "graphsage", "gat"])
def test_sparse_node_ladder_forward_backward(architecture: str) -> None:
    model = SparseNodeClassifier(architecture, 3, 4, layers=1, dropout=0.0)  # type: ignore[arg-type]
    features = torch.randn(5, 3)
    edges = torch.tensor([[0, 1, 2], [1, 2, 3]], dtype=torch.long)
    logits = model(features, edges)
    logits.sum().backward()  # type: ignore[no-untyped-call]
    assert logits.shape == (5,)
    assert torch.isfinite(logits).all()
    assert edges.numel() < features.shape[0] ** 2


def test_strict_causal_context_rejects_future_nodes_edges_and_motifs() -> None:
    base_edges = np.asarray([[0], [1]], dtype=np.int64)
    base = _context(base_edges)
    future_successor = _context(np.asarray([[0, 0], [1, 2]], dtype=np.int64))
    future_predecessor = _context(np.asarray([[0, 2], [1, 1]], dtype=np.int64))
    future_cycle_closure = _context(np.asarray([[0, 1], [1, 0]], dtype=np.int64))
    np.testing.assert_array_equal(base.structural[:2], future_successor.structural[:2])
    np.testing.assert_array_equal(base.motif[:2], future_successor.motif[:2])
    np.testing.assert_array_equal(base.temporal[1], future_predecessor.temporal[1])
    np.testing.assert_array_equal(base.motif[:2], future_cycle_closure.motif[:2])


def test_causal_context_is_deterministic_and_chain_role_is_extension_invariant() -> None:
    edges = np.asarray([[0, 1], [1, 2]], dtype=np.int64)
    first = _context(edges)
    second = _context(edges)
    extended = _context(np.asarray([[0, 1, 2], [1, 2, 3]], dtype=np.int64))
    np.testing.assert_array_equal(first.temporal, second.temporal)
    np.testing.assert_array_equal(first.motif[:3], extended.motif[:3])


def test_unknown_labels_are_never_supervised_in_fixture() -> None:
    labels = np.asarray([1, 0, -1, -2], dtype=np.int8)
    supervised = np.flatnonzero(np.isin(labels, [0, 1]))
    assert labels[supervised].tolist() == [1, 0]
    assert -1 not in labels[supervised]


def test_strict_feature_policy_rejects_source_aggregates() -> None:
    assert _feature_view("elliptic", "elliptic_temporal_v1") == "STRICT_SOURCE_LOCAL_93"
    assert (
        _feature_view("elliptic_plus_plus", "elliptic_plus_plus_temporal_v1")
        == "STRICT_SOURCE_LOCAL_93"
    )
    assert "TRANSDUCTIVE" in _feature_view(
        "elliptic_plus_plus", "elliptic_plus_plus_stratified_random_v1"
    )


def test_preprocessing_is_fit_on_train_only() -> None:
    first = np.asarray([[1.0], [3.0], [100.0]], dtype=np.float32)
    second = np.asarray([[1.0], [3.0], [-1000.0]], dtype=np.float32)
    transformed_first, audit_first = _fit_transform(first, np.asarray([0, 1], dtype=np.int64))
    transformed_second, audit_second = _fit_transform(second, np.asarray([0, 1], dtype=np.int64))
    np.testing.assert_allclose(transformed_first[:2], transformed_second[:2])
    assert audit_first["mean_checksum"] == audit_second["mean_checksum"]
    assert audit_first["validation_or_test_statistics_used"] is False


def test_locked_test_index_requires_firewall_authorization(tmp_path: Path) -> None:
    with pytest.raises(PermissionError, match="inaccessible"):
        load_partition_indices("elliptic", "elliptic_temporal_v1", "test", root=tmp_path)


def _fixture_firewall(tmp_path: Path) -> dict[str, object]:
    directory = tmp_path / "evaluation_registry"
    directory.mkdir(parents=True)
    firewall = {
        "schema_version": "1.0.0",
        "sprint_id": "MULTI_DATASET_ACTIVATION_B",
        "status": "TEST_READY",
        "primary_dataset": "elliptic",
        "primary_split": "elliptic_temporal_v1",
        "selection_metric": "validation_illicit_pr_auc",
        "test_accessed_before_freeze": False,
        "methods": [
            {
                "model": "gcn",
                "dataset": "elliptic",
                "split": "elliptic_temporal_v1",
                "canonical_test_count": 0,
                "invalidated_test_runs": 0,
                "status": "TEST_READY",
            }
        ],
        "canonical_test_evaluations": [],
        "invalidated_test_runs": [],
    }
    (directory / "mda_b_test_firewall.yaml").write_text(
        yaml.safe_dump(firewall, sort_keys=False), encoding="utf-8"
    )
    return {
        "freeze_id": "fixture-freeze",
        "dataset_id": "elliptic",
        "model_name": "gcn",
        "split_id": "elliptic_temporal_v1",
        "configuration_fingerprint": "a" * 64,
    }


def test_duplicate_canonical_test_reservation_is_rejected(tmp_path: Path) -> None:
    frozen = _fixture_firewall(tmp_path)
    _reserve_test(tmp_path, frozen)
    with pytest.raises(PermissionError, match="duplicate"):
        _reserve_test(tmp_path, frozen)


def test_invalidated_test_retains_reason_and_requires_new_fingerprint(tmp_path: Path) -> None:
    frozen = _fixture_firewall(tmp_path)
    run_id = _reserve_test(tmp_path, frozen)
    _invalidate_test(tmp_path, frozen, run_id, "fixture software defect")
    firewall = yaml.safe_load(
        (tmp_path / "evaluation_registry/mda_b_test_firewall.yaml").read_text()
    )
    assert firewall["invalidated_test_runs"][0]["reason"] == "fixture software defect"
    assert firewall["invalidated_test_runs"][0]["requires_new_fingerprint"] is True


def test_rare_weights_and_hard_pairs_are_training_only_and_finite() -> None:
    labels = torch.tensor([0.0, 0.0, 1.0])
    weights = training_class_weights(
        labels, strategy="effective_number", beta=0.9999, split="train"
    )
    assert weights.positive_count == 1
    with pytest.raises(PermissionError, match="training"):
        training_class_weights(labels, strategy="effective_number", beta=0.9999, split="validation")
    ranking = pairwise_ranking_loss(torch.tensor([1.0]), torch.tensor([0.0]))
    assert torch.isfinite(ranking)


def test_frozen_rare_variants_have_distinct_fingerprints_and_fixed_threshold() -> None:
    root = Path(__file__).resolve().parents[1]
    frozen = yaml.safe_load((root / "evaluation_registry/mda_b_frozen_configs.yaml").read_text())[
        "frozen_configurations"
    ]
    temporal = {
        item["model_name"]: item for item in frozen if item["split_id"] == "elliptic_temporal_v1"
    }
    assert (
        temporal["cetra_rare_frozen"]["configuration_fingerprint"]
        != temporal["cetra_rare_adapted"]["configuration_fingerprint"]
    )
    config = yaml.safe_load((root / "configs/models/mda_b/canonical.yaml").read_text())
    assert config["threshold"] == 0.5


def test_unavailable_amlsim_only_motif_roles_remain_masked() -> None:
    root = Path(__file__).resolve().parents[1]
    registry = yaml.safe_load(
        (root / "evaluation_registry/mda_b_motif_portability.yaml").read_text()
    )
    unavailable = {
        item["role"]: item["availability"]
        for item in registry["roles"]
        if item["classification"] in {"UNAVAILABLE", "UNSUPPORTED"}
    }
    assert unavailable == {"repeated_counterparty": "MASKED", "rapid_pass_through": "MASKED"}


def test_immutable_split_fingerprints_match_mda_a_contract() -> None:
    root = Path(__file__).resolve().parents[1]
    temporal = json.loads(
        (root / "data_registry/split_indices/elliptic/elliptic_temporal_v1.json").read_text()
    )
    random = json.loads(
        (
            root / "data_registry/split_indices/elliptic/elliptic_stratified_random_v1.json"
        ).read_text()
    )
    assert (
        temporal["fingerprint"]
        == "e74501dfbe7974182a75b2e717757b0b8260500854d60f86ca7b9bbd19610b04"
    )
    assert (
        random["fingerprint"] == "ba6e9b66812229e33ca993ccd2e4f36b919b890f13ee303aec49c7cca4984563"
    )


@pytest.mark.parametrize(
    "dataset_id", ["elliptic2", "ethereum_fraud", "yelpchi", "amazon_fraud_graph"]
)
def test_secondary_adapter_smoke_never_accesses_test(dataset_id: str) -> None:
    result = secondary_adapter_smoke(dataset_id)
    assert result["status"] == "COMPATIBILITY_PASS_NO_SCIENTIFIC_CLAIM"
    assert result["test_accessed"] is False
