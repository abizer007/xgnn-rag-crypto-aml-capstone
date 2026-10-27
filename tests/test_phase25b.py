from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import torch

from cetra_aml.evaluation.phase7_data import _bounded_context
from cetra_aml.evaluation.phase25 import (
    load_phase25_config,
    topology_audit,
    topology_edges,
    validation_metrics,
)
from cetra_aml.models.cetra_motif import CetraMotifModel, build_cetra_motif_model


def _config_path() -> Path:
    return Path(__file__).parents[1] / "configs/models/phase25b/gcn_convergence_and_topology.yaml"


def _model_config(active_channels: list[str]) -> dict[str, Any]:
    return {
        "hidden_dim": 8,
        "fusion_dim": 8,
        "head_hidden_dim": 8,
        "history_size": 4,
        "time_encoding_dim": 4,
        "layers": 1,
        "attention_heads": 1,
        "wavelet_level": 1,
        "dropout": 0.0,
        "pooling": "motif_role_gated",
        "typology_enabled": True,
        "typology_classes": 2,
        "active_channels": active_channels,
    }


def _inputs() -> list[torch.Tensor]:
    generator = torch.Generator().manual_seed(25)
    count = 6
    history = 4
    source_history = torch.rand(count, history, 4, generator=generator)
    destination_history = torch.rand(count, history, 4, generator=generator)
    source_history[..., -1].abs_()
    destination_history[..., -1].abs_()
    return [
        torch.rand(3, 1, generator=generator),
        torch.tensor([[0, 0, 1, 1, 2, 2], [1, 2, 2, 0, 0, 1]]),
        torch.rand(count, 3, generator=generator),
        source_history,
        destination_history,
        torch.ones(count, history, dtype=torch.bool),
        torch.ones(count, history, dtype=torch.bool),
        torch.rand(count, 8, generator=generator),
        torch.rand(count, 10, generator=generator),
        torch.rand(count, 4, generator=generator),
        torch.tensor([0, 0, 0, 1, 1, 1]),
    ]


def _forward(model: CetraMotifModel, values: list[torch.Tensor]) -> Any:
    return model(*values[:10], values[10], 2)


def test_phase25b_configuration_freezes_cuda_convergence_contract() -> None:
    config = load_phase25_config(_config_path())
    assert config["phase"] == "PHASE_25B"
    assert config["seeds"] == [13, 29, 42, 71, 101]
    assert config["training"] == {
        "maximum_epochs": 200,
        "minimum_diagnostic_epochs": 100,
        "early_stopping_patience": 20,
        "learning_rate": 0.003,
        "weight_decay": 0.0001,
        "gradient_clip": 5.0,
        "amp": False,
        "pin_memory": True,
        "non_blocking_transfers": True,
    }
    assert config["execution"]["device"] == "cuda"
    assert config["execution"]["allow_cpu_fallback"] is False
    assert config["execution"]["test_partition_access"] == "forbidden"


def test_shuffled_topology_is_label_free_temporal_and_degree_preserving() -> None:
    edges = np.array([[0, 0, 1, 1, 2, 3], [2, 3, 2, 3, 4, 4]], dtype=np.int64)
    times = np.array([0, 0, 1, 1, 2], dtype=np.uint8)
    shuffled = topology_edges(edges, "shuffled", seed=29, node_time=times)
    repeated = topology_edges(edges, "shuffled", seed=29, node_time=times)
    audit = topology_audit(edges, shuffled, "shuffled", node_time=times)
    assert np.array_equal(shuffled, repeated)
    assert audit["real_edge_count"] == audit["controlled_edge_count"]
    assert audit["in_degree_preserved"] is True
    assert audit["out_degree_preserved"] is True
    assert audit["temporal_order_violation_count"] == 0
    assert audit["label_free"] is True
    empty = topology_edges(edges, "no_edge", seed=29, node_time=times)
    assert topology_audit(edges, empty, "no_edge", node_time=times)["literal_no_inter_node_edges"]


def test_validation_metrics_record_both_operating_points_f2_and_confusion() -> None:
    labels = np.array([0, 0, 1, 1], dtype=np.int64)
    scores = np.array([0.1, 0.6, 0.4, 0.9], dtype=np.float64)
    metrics = validation_metrics(labels, scores, threshold=0.4, bins=2, budgets=[1, 2])
    selected = metrics["decision_metrics"]["validation_selected_f1"]
    fixed = metrics["decision_metrics"]["historical_fixed_0_5"]
    assert selected["f2"] == pytest.approx(10 / 11)
    assert selected["confusion_matrix"] == {
        "true_negative": 1,
        "false_positive": 1,
        "false_negative": 0,
        "true_positive": 2,
    }
    assert fixed["threshold"] == 0.5


@pytest.mark.parametrize("active_channels", [["temporal"], ["temporal", "subgraph"]])
def test_motif_gate_normalizes_only_across_active_channels(
    active_channels: list[str],
) -> None:
    model = build_cetra_motif_model("cetra_motif", _model_config(active_channels))
    model.eval()
    output = _forward(model, _inputs())
    active_indices = [{"temporal": 0, "subgraph": 1}[name] for name in active_channels]
    inactive_indices = sorted(set(range(4)) - set(active_indices))
    assert torch.allclose(output.channel_gates[:, active_indices].sum(dim=1), torch.ones(6))
    assert torch.count_nonzero(output.channel_gates[:, inactive_indices]) == 0


@pytest.mark.parametrize("disabled", ["temporal", "subgraph", "motif", "relation"])
def test_disabled_motif_channel_is_output_invariant_and_gradient_isolated(disabled: str) -> None:
    channels = [name for name in ("temporal", "subgraph", "motif", "relation") if name != disabled]
    model = build_cetra_motif_model("cetra_motif", _model_config(channels))
    model.eval()
    baseline_inputs = _inputs()
    perturbed_inputs = copy.deepcopy(baseline_inputs)
    exclusive_indices = {
        "temporal": (0, 2),
        "subgraph": (7,),
        "motif": (8,),
        "relation": (9,),
    }[disabled]
    for index in exclusive_indices:
        perturbed_inputs[index] = perturbed_inputs[index] + 1000
    baseline = _forward(model, baseline_inputs)
    perturbed = _forward(model, perturbed_inputs)
    assert torch.equal(baseline.transaction_logits, perturbed.transaction_logits)
    assert torch.equal(baseline.channel_gates, perturbed.channel_gates)
    assert torch.equal(baseline.subgraph_logits, perturbed.subgraph_logits)
    assert torch.equal(baseline.typology_logits, perturbed.typology_logits)

    assert baseline.subgraph_logits is not None and baseline.typology_logits is not None
    objective = (
        baseline.transaction_logits.sum()
        + baseline.subgraph_logits.sum()
        + baseline.typology_logits.sum()
    )
    objective.backward()
    modules = {
        "temporal": [model.temporal_encoder, model.event_feature_projection, model.event_norm],
        "subgraph": [model.subgraph_encoder],
        "motif": [model.motif_encoder],
        "relation": [model.relation_encoder],
    }[disabled]
    gradients = [parameter.grad for module in modules for parameter in module.parameters()]
    assert gradients
    assert all(gradient is None or torch.count_nonzero(gradient) == 0 for gradient in gradients)


def test_all_enabled_motif_forward_preserves_legacy_full_model_computation() -> None:
    model = build_cetra_motif_model(
        "cetra_motif", _model_config(["temporal", "subgraph", "motif", "relation"])
    )
    model.eval()
    values = _inputs()
    actual_fused, actual_motif, actual_gates = model.encode_channels(*values[:10])
    event = model.temporal_encoder.encode_events(
        values[0], values[1], values[3], values[4], values[5], values[6]
    )
    event = model.event_norm(event + model.event_feature_projection(values[2]))
    subgraph = model.subgraph_encoder(values[7])
    motif = model.motif_encoder(values[8])
    relation = model.relation_encoder(values[3], values[4], values[5], values[6], values[9])
    channels = torch.stack((event, subgraph, motif, relation), dim=1)
    legacy_logits = model.fusion_gate(torch.cat((event, subgraph, motif, relation), dim=1))
    legacy_gates = torch.softmax(legacy_logits, dim=1)
    legacy_fused = model.fusion_norm((channels * legacy_gates.unsqueeze(-1)).sum(dim=1))
    assert torch.equal(actual_motif, motif)
    assert torch.equal(actual_gates, legacy_gates)
    assert torch.equal(actual_fused, legacy_fused)


def test_motif_and_relation_contexts_are_unchanged_by_future_extension() -> None:
    source = np.array([0, 1, 2, 0], dtype=np.int64)
    destination = np.array([1, 2, 0, 3], dtype=np.int64)
    timestamps = np.array([0, 1, 2, 3], dtype=np.int64)
    identifiers = np.array([1, 2, 3, 4], dtype=np.int64)

    def contexts(length: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        empty = np.array([], dtype=np.int64)
        return _bounded_context(
            source=source[:length],
            destination=destination[:length],
            timestamps=timestamps[:length],
            identifiers=identifiers[:length],
            log_amount=np.ones(length, dtype=np.float32),
            tx_type=np.zeros(length, dtype=np.float32),
            selected_rows=(np.arange(length, dtype=np.int64), empty, empty),
            history_size=4,
        )[0]

    extended = contexts(4)
    bounded = contexts(3)
    for extended_view, bounded_view in zip(extended, bounded, strict=True):
        np.testing.assert_array_equal(extended_view[:3], bounded_view)
