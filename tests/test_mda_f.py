"""Contract tests for MDA-F topology-free confirmation."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
import torch

from cetra_aml.data.mda_e_packed import PackedContext
from cetra_aml.evaluation.mda_f import (
    complete_test_access,
    direct_proxy_hits,
    hashed_component_ids,
    load_firewall,
    reserve_test_access,
    topology_free_edge_index,
    validate_prediction_arrays,
    write_frozen_firewall,
)
from cetra_aml.models.subgraph import EdgeAwareSubgraphClassifier, SparseSubgraphClassifier


def test_topology_free_control_removes_declared_target_connectivity() -> None:
    original = torch.tensor([[0, 1, 2], [1, 2, 0]])
    targets_changed = torch.tensor([[0, 1, 2], [2, 0, 1]])
    assert torch.equal(
        topology_free_edge_index(original), topology_free_edge_index(targets_changed)
    )
    assert torch.equal(topology_free_edge_index(original)[0], original[0])


def test_topology_free_model_reaches_node_and_edge_attributes_but_not_targets() -> None:
    torch.manual_seed(42)
    model = EdgeAwareSubgraphClassifier(2, 2, 4, layers=2, dropout=0.0).eval()
    nodes = torch.tensor([[0.2, -0.3], [0.7, 1.1], [-0.5, 0.4]])
    edge_features = torch.tensor([[0.1, 0.8], [-0.4, 0.3], [0.6, -0.2]])
    first = torch.tensor([[0, 1, 2], [1, 2, 0]])
    second = torch.tensor([[0, 1, 2], [2, 0, 1]])
    batch = torch.zeros(3, dtype=torch.int64)

    def logit(node_values: torch.Tensor, edge_values: torch.Tensor, index: torch.Tensor) -> float:
        with torch.no_grad():
            value, _ = model(
                node_values,
                topology_free_edge_index(index),
                edge_values,
                batch,
                1,
            )
        return float(value.item())

    baseline = logit(nodes, edge_features, first)
    assert logit(nodes, edge_features, second) == baseline
    node_perturbed = nodes.clone()
    node_perturbed[0, 0] += 1.0
    assert logit(node_perturbed, edge_features, first) != baseline
    edge_perturbed = edge_features.clone()
    edge_perturbed[0, 0] += 1.0
    assert logit(nodes, edge_perturbed, first) != baseline


def test_firewall_rejects_duplicate_canonical_access(tmp_path: Path) -> None:
    path = tmp_path / "firewall.yaml"
    write_frozen_firewall(
        path,
        methods=[
            {
                "candidate_id": "F0",
                "configuration": {"model": "hgb", "seed": 42},
            }
        ],
        metadata={"provenance_audit_status": "NO_DIRECT_KNOWN_PROXY_FOUND"},
    )
    run_id = reserve_test_access(path, "F0")
    with pytest.raises(PermissionError, match="duplicate"):
        reserve_test_access(path, "F0")
    complete_test_access(path, run_id, "a" * 64)
    firewall = load_firewall(path)
    assert firewall["status"] == "CANONICAL_TEST_EXECUTED"
    assert firewall["methods"][0]["canonical_test_count"] == 1


def test_prediction_artifact_contract_hashes_ids() -> None:
    identifiers = np.asarray([2, 7, 11], dtype=np.int64)
    hashes = hashed_component_ids(identifiers, "b" * 64)
    labels = np.asarray([0, 1, 0], dtype=np.int64)
    probabilities = np.asarray([0.1, 0.8, 0.3], dtype=np.float64)
    raw_scores = np.asarray([-2.2, 1.4, -0.8], dtype=np.float64)
    validate_prediction_arrays(hashes, labels, probabilities, raw_scores)
    assert hashes.shape == identifiers.shape
    assert all(len(value) == 64 for value in hashes.tolist())
    assert not any(
        str(identifier) == value for identifier, value in zip(identifiers, hashes, strict=True)
    )


def test_direct_proxy_audit_is_fail_closed() -> None:
    assert direct_proxy_hits(["feat#1", "feat#2"]) == []
    assert direct_proxy_hits(["feat#1", "component_id", "train_partition"]) == [
        "component_id",
        "train_partition",
    ]


def test_packed_label_and_component_id_perturbations_do_not_change_prediction(
    tmp_path: Path,
) -> None:
    arrays = {
        "component_index": np.array([0, 1]),
        "node_offsets": np.array([0, 2, 4]),
        "edge_offsets": np.array([0, 1, 2]),
        "node_features": np.arange(8, dtype=np.float32).reshape(4, 2),
        "edge_features": np.ones((2, 2), dtype=np.float32),
        "edge_index": np.array([[0, 0], [1, 1]]),
        "core_mask": np.array([True, False, True, False]),
    }
    packed = PackedContext(tmp_path, {}, arrays)
    first = packed._collate(
        np.array([0, 1]), np.array([0.0, 1.0], dtype=np.float32), seed=42, control="none"
    )
    packed.arrays["component_index"] = np.array([1, 0])
    second = packed._collate(
        np.array([0, 1]), np.array([0.0, 1.0], dtype=np.float32), seed=42, control="none"
    )
    assert not torch.equal(first["component_ids"], second["component_ids"])
    assert not torch.equal(first["labels"], second["labels"])
    model = SparseSubgraphClassifier("graphsage", 2, 4, dropout=0.0).eval()
    with torch.no_grad():
        outputs = [
            model(b["nodes"], b["edges"], b["batch"], torch.zeros_like(b["batch"]), 2)[0]
            for b in (first, second)
        ]
    assert torch.equal(*outputs)


@pytest.mark.parametrize("device_name", ["cpu", "cuda:0"])
def test_selected_node_only_path_and_device(device_name: str) -> None:
    if device_name == "cuda:0" and not torch.cuda.is_available():
        pytest.skip("CUDA unavailable on this CI host")
    device = torch.device(device_name)
    model = SparseSubgraphClassifier("graphsage", 2, 4, dropout=0.0).to(device).eval()
    with torch.no_grad():
        for parameter in model.parameters():
            parameter.fill_(0.1)
    nodes = torch.tensor([[1.0, 2.0], [3.0, 4.0]], device=device)
    batch = torch.zeros(2, dtype=torch.long, device=device)
    first = torch.tensor([[0, 1], [1, 0]], device=device)
    second = torch.tensor([[0, 1], [0, 1]], device=device)
    base = model(nodes, topology_free_edge_index(first), batch, batch, 1)[0]
    assert torch.equal(base, model(nodes, topology_free_edge_index(second), batch, batch, 1)[0])
    assert not torch.equal(base, model(nodes + 1, second, batch, batch, 1)[0])
    # Roles/core indicators are ignored in the registered global pooling path.
    assert torch.equal(base, model(nodes, second, batch, batch + 9, 1)[0])
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
    loss = torch.nn.functional.binary_cross_entropy_with_logits(base, torch.ones_like(base))
    loss.backward()
    optimizer.step()
    assert loss.device == device
    assert all(
        p.device == device and p.grad is not None and p.grad.device == device
        for p in model.parameters()
    )
    assert all(
        state["exp_avg"].device == device and state["exp_avg_sq"].device == device
        for state in optimizer.state.values()
    )


def test_firewall_rejects_unfrozen_and_bad_readiness(tmp_path: Path) -> None:
    import yaml

    path = tmp_path / "firewall.yaml"
    path.write_text(yaml.safe_dump({"freeze_status": "NOT_FROZEN", "methods": []}))
    with pytest.raises(PermissionError):
        reserve_test_access(path, "F0")
    assert load_firewall(path)["test_accessed_before_freeze"] is True


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), -0.1, 1.1])
def test_reject_malformed_prediction_scores(bad: float) -> None:
    hashes = hashed_component_ids(np.array([1], dtype=np.int64), "b" * 64)
    with pytest.raises(ValueError):
        validate_prediction_arrays(
            hashes, np.array([0], dtype=np.int64), np.array([bad]), np.array([0.0])
        )
