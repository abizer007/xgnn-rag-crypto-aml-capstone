"""MDA-D account, subgraph, topology-control, and firewall contract tests."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
import torch
import yaml

from cetra_aml.data.mda_d import (
    Elliptic2Core,
    boundary_roles,
    controlled_component_edges,
    fit_train_preprocessing,
    load_ethereum_accounts,
    load_partition_indices,
    split_manifest,
    split_safety_audit,
)
from cetra_aml.evaluation.mda_d import iter_subgraph_batches
from cetra_aml.models.subgraph import DeepSetsSubgraphClassifier, SparseSubgraphClassifier

ROOT = Path(__file__).resolve().parents[1]


def _small_core() -> Elliptic2Core:
    component_ids = np.asarray([10, 11, 12], dtype=np.uint32)
    labels = np.asarray([0, 1, 0], dtype=np.int8)
    node_ids = np.arange(100, 106, dtype=np.uint64)
    node_component = np.asarray([0, 0, 0, 1, 1, 2], dtype=np.int64)
    node_offsets = np.asarray([0, 3, 5, 6], dtype=np.int64)
    edge_source = np.asarray([0, 1, 0, 3, 3], dtype=np.int64)
    edge_target = np.asarray([1, 2, 1, 4, 4], dtype=np.int64)
    edge_component = np.asarray([0, 0, 0, 1, 1], dtype=np.int64)
    edge_offsets = np.asarray([0, 3, 5, 5], dtype=np.int64)
    roles = boundary_roles(node_ids.size, edge_source, edge_target)
    features = np.column_stack(
        (np.ones(node_ids.size), roles == 0, roles == 1, roles == 2, roles == 3)
    ).astype(np.float32)
    return Elliptic2Core(
        component_ids=component_ids,
        labels=labels,
        node_ids=node_ids,
        node_component=node_component,
        node_offsets=node_offsets,
        node_features=features,
        roles=roles,
        edge_source=edge_source,
        edge_target=edge_target,
        edge_component=edge_component,
        edge_offsets=edge_offsets,
        summaries=np.zeros((3, 2), dtype=np.float32),
        summary_names=("node_count", "edge_count"),
        dataset_fingerprint="fixture",
        prepared_checksum="fixture",
    )


def test_ethereum_quarantine_unique_account_and_no_fabricated_graph() -> None:
    data = load_ethereum_accounts(ROOT)
    manifest = json.loads(
        (ROOT / "data/prepared/ethereum_fraud/manifest.json").read_text(encoding="utf-8")
    )
    assert data.identifiers.size == 4671
    assert np.unique(data.identifiers).size == data.identifiers.size
    assert manifest["ambiguity_audit"]["quarantined_source_rows"] == 10
    assert manifest["ambiguity_audit"]["conflicting_label_addresses"] == 1
    assert manifest["target_contract"]["target_unit"] == "account_address"
    assert manifest["features"]["graph"] == "UNAVAILABLE_SOURCE_HAS_NO_EDGE_TABLE"


def test_train_only_preprocessing_is_immune_to_future_values() -> None:
    first = np.asarray([[1.0, 2.0], [3.0, 4.0], [100.0, 200.0]], dtype=np.float32)
    second = first.copy()
    second[2] = [-1000.0, -2000.0]
    transformed_first, audit_first = fit_train_preprocessing(
        first, np.asarray([0, 1], dtype=np.int64)
    )
    transformed_second, audit_second = fit_train_preprocessing(
        second, np.asarray([0, 1], dtype=np.int64)
    )
    np.testing.assert_array_equal(transformed_first[:2], transformed_second[:2])
    assert audit_first["fingerprint"] == audit_second["fingerprint"]
    assert audit_first["validation_or_test_statistics_used"] is False


def test_locked_test_inaccessible_before_freeze_and_split_is_deterministic() -> None:
    with pytest.raises(PermissionError, match="TEST_READY"):
        load_partition_indices(
            "ethereum_fraud",
            "ethereum_fraud_stratified_address_v1",
            "test",
            root=ROOT,
        )
    first = split_manifest("elliptic2", "elliptic2_subgraph_random_v1", ROOT)["fingerprint"]
    second = split_manifest("elliptic2", "elliptic2_subgraph_random_v1", ROOT)["fingerprint"]
    assert first == second == "f558075bbacfe9c3f8360cc3bdf26d020569cf5ab72ebfcf9c3cb4492a94da6c"


def test_boundary_roles_cover_source_sink_interior_cycle_and_degenerate() -> None:
    source = np.asarray([0, 1, 3, 4], dtype=np.int64)
    target = np.asarray([1, 2, 4, 3], dtype=np.int64)
    roles = boundary_roles(6, source, target)
    assert roles.tolist() == [0, 2, 1, 2, 2, 3]
    single_edge = boundary_roles(
        2, np.asarray([0], dtype=np.int64), np.asarray([1], dtype=np.int64)
    )
    assert single_edge.tolist() == [0, 1]
    assert boundary_roles(1, np.empty(0, dtype=np.int64), np.empty(0, dtype=np.int64)).tolist() == [
        3
    ]


def test_topology_controls_are_deterministic_feature_and_membership_preserving() -> None:
    core = _small_core()
    real_source, real_target, real = controlled_component_edges(core, "real", seed=42)
    none_source, none_target, none = controlled_component_edges(core, "none", seed=42)
    shuffled_source, shuffled_target, shuffled = controlled_component_edges(
        core, "shuffled", seed=42
    )
    repeated_source, repeated_target, repeated = controlled_component_edges(
        core, "shuffled", seed=42
    )
    assert real["edge_count"] == shuffled["edge_count"] == 5
    assert none["edge_count"] == 0
    assert none_source.size == none_target.size == 0
    np.testing.assert_array_equal(real_source, shuffled_source)
    np.testing.assert_array_equal(shuffled_source, repeated_source)
    np.testing.assert_array_equal(shuffled_target, repeated_target)
    assert shuffled["checksum"] == repeated["checksum"]
    assert shuffled["cross_subgraph_edges"] == 0
    assert real["node_features_changed"] is False
    np.testing.assert_array_equal(core.labels, core.labels.copy())
    assert real_target.size == shuffled_target.size
    before = shuffled["checksum"]
    core.labels[:] = 1 - core.labels
    _, _, after_label_mutation = controlled_component_edges(core, "shuffled", seed=42)
    assert after_label_mutation["checksum"] == before
    assert after_label_mutation["labels_used"] is False


def test_subgraph_batches_handle_variable_singleton_zero_edge_directed_multiedges() -> None:
    core = _small_core()
    source, target, _ = controlled_component_edges(core, "real", seed=42)
    batches = iter_subgraph_batches(
        core,
        np.asarray([0, 1, 2], dtype=np.int64),
        core.node_features,
        source,
        target,
        batch_size=3,
        shuffle=False,
        seed=42,
    )
    batch = batches[0]
    assert batch.node_features.shape[0] == 6
    assert batch.edge_index.shape == (2, 5)
    assert int((batch.batch == 2).sum()) == 1
    assert int((batch.edge_index[0] == 3).sum()) == 2
    no_source, no_target, _ = controlled_component_edges(core, "none", seed=42)
    no_edge = iter_subgraph_batches(
        core,
        np.asarray([2], dtype=np.int64),
        core.node_features,
        no_source,
        no_target,
        batch_size=1,
        shuffle=False,
        seed=42,
    )[0]
    assert no_edge.edge_index.shape == (2, 0)


def test_deepsets_is_permutation_invariant_and_all_pooling_is_finite() -> None:
    torch.manual_seed(7)
    features = torch.randn(5, 4)
    batch = torch.tensor([0, 0, 0, 1, 1])
    roles = torch.tensor([0, 2, 1, 0, 1])
    edges = torch.tensor([[0, 1, 3], [1, 2, 4]], dtype=torch.long)
    model = DeepSetsSubgraphClassifier(4, 8, dropout=0.0).eval()
    expected = model(features, edges, batch, roles, 2)[0]
    permutation = torch.tensor([2, 0, 1, 4, 3])
    actual = model(
        features[permutation],
        torch.empty((2, 0), dtype=torch.long),
        batch[permutation],
        roles[permutation],
        2,
    )[0]
    torch.testing.assert_close(expected, actual)
    for architecture in ("gin", "graphsage"):
        graph_model = SparseSubgraphClassifier(
            architecture, 4, 8, layers=2, dropout=0.0, boundary_pooling=True
        )
        logits, pooled = graph_model(features, edges, batch, roles, 2)
        assert torch.isfinite(logits).all()
        assert torch.isfinite(pooled).all()


def test_split_safety_declares_disjoint_core_and_unmaterialized_background() -> None:
    core = _small_core()
    audit = split_safety_audit(
        core,
        {
            "train": np.asarray([0], dtype=np.int64),
            "validation": np.asarray([1], dtype=np.int64),
            "test": np.asarray([2], dtype=np.int64),
        },
    )
    assert all(
        values["subgraph_ids"] == values["core_nodes"] == values["core_edges"] == 0
        for values in audit["overlaps"].values()
    )
    assert audit["background_overlap"] == "SOURCE_INHERENT_NOT_MATERIALIZED_CORE_ONLY"


def test_registry_contracts_keep_candidate_thesis_and_phase9_unstarted() -> None:
    novelty = yaml.safe_load(
        (ROOT / "evaluation_registry/mda_d_candidate_novelty.yaml").read_text(encoding="utf-8")
    )
    firewall = yaml.safe_load(
        (ROOT / "evaluation_registry/mda_d_test_firewall.yaml").read_text(encoding="utf-8")
    )
    assert novelty["candidate_thesis"]["status"] == "CANDIDATE_THESIS"
    assert "NOVEL" in novelty["candidate_thesis"]["prohibited_claims"]
    assert firewall["test_accessed_before_freeze"] is False
    feature_policy = yaml.safe_load(
        (ROOT / "evaluation_registry/mda_d_feature_policy.yaml").read_text(encoding="utf-8")
    )
    assert any(
        value["classification"] == "LABEL_DERIVED_PROHIBITED"
        for value in feature_policy["policies"]["elliptic2"]["features"]
    )
    config = yaml.safe_load(
        (ROOT / "configs/models/mda_d/canonical.yaml").read_text(encoding="utf-8")
    )
    assert config["elliptic2"]["background_context"]["status"] == "NOT_EXECUTED"
    assert config["elliptic2"]["background_context"]["maximum_added_nodes"] == 128


@pytest.mark.skipif(not torch.cuda.is_available(), reason="CUDA subgraph smoke needs NVIDIA")
def test_cuda_subgraph_forward_backward_and_peak_memory() -> None:
    core = _small_core()
    source, target, _ = controlled_component_edges(core, "real", seed=42)
    batch = iter_subgraph_batches(
        core,
        np.asarray([0, 1, 2], dtype=np.int64),
        core.node_features,
        source,
        target,
        batch_size=3,
        shuffle=False,
        seed=42,
    )[0]
    model = SparseSubgraphClassifier("gin", core.node_features.shape[1], 8, layers=2).cuda()
    torch.cuda.reset_peak_memory_stats()
    logits, pooled = model(
        batch.node_features.cuda(),
        batch.edge_index.cuda(),
        batch.batch.cuda(),
        batch.roles.cuda(),
        3,
    )
    (logits.square().mean() + pooled.square().mean()).backward()  # type: ignore[no-untyped-call]
    assert torch.isfinite(logits).all()
    assert all(
        torch.isfinite(parameter.grad).all()
        for parameter in model.parameters()
        if parameter.grad is not None
    )
    assert torch.cuda.max_memory_allocated() > 0
