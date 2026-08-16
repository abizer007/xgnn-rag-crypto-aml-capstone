"""Phase 7 causal subgraph, model, robustness, and firewall tests."""

from __future__ import annotations

import copy
import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import torch
import yaml

from cetra_aml.evaluation.phase7 import (
    _frozen_config,
    _rank_correlation,
    freeze_canonical_configuration,
    phase7_development_requests,
)
from cetra_aml.evaluation.phase7_data import (
    MATCHED_NON_ALERT_SUBGRAPH,
    MOTIF_ROLE_NAMES,
    SOURCE_ALERT_SUBGRAPH,
    CamouflageConfig,
    EventRecord,
    HeterogeneousEventGraph,
    Phase7Partition,
    SubgraphRecord,
    _bounded_context,
    apply_camouflage,
    audit_subgraph_splits,
    build_heterogeneous_event_graph,
    generate_matched_non_alert_subgraphs,
)
from cetra_aml.evaluation.temporal_data import TemporalPartition
from cetra_aml.models.cetra_motif import (
    PHASE7_MODELS,
    bernoulli_jensen_shannon,
    build_cetra_motif_model,
    cross_scale_consistency,
    multitask_loss,
    phase7_model_metadata,
)
from cetra_aml.schema_validation import validate_record


def _positive_record() -> SubgraphRecord:
    return SubgraphRecord(
        subgraph_id="source_alert:7",
        member_transaction_ids=(1, 2),
        member_account_ids=(0, 1, 2),
        causal_timestamp=1,
        start_timestamp=0,
        end_timestamp=1,
        edge_count=2,
        node_count=3,
        source_label_type=SOURCE_ALERT_SUBGRAPH,
        source_provenance="fixture:alert",
        split_assignment="train",
        source_typology="cycle",
        matched_source_alert_id=None,
        overlap_audit={"contains_source_alert_transaction": True},
    )


def _partition() -> Phase7Partition:
    count = 6
    history_size = 4
    temporal = TemporalPartition(
        rows=np.arange(count, dtype=np.int64),
        identifiers=torch.arange(1, count + 1),
        timestamps=torch.arange(count),
        endpoints=torch.tensor([[0, 0, 1, 1, 2, 2], [1, 2, 2, 0, 0, 1]]),
        edge_features=torch.rand(count, 3),
        labels=torch.tensor([0.0, 1.0, 0.0, 0.0, 1.0, 0.0]),
        source_history=torch.rand(count, history_size, 4),
        destination_history=torch.rand(count, history_size, 4),
        source_mask=torch.ones(count, history_size, dtype=torch.bool),
        destination_mask=torch.ones(count, history_size, dtype=torch.bool),
        original_count=count,
        sampled=False,
    )
    temporal.source_history[..., -1].abs_()
    temporal.destination_history[..., -1].abs_()
    return Phase7Partition(
        temporal=temporal,
        motif_roles=torch.rand(count, len(MOTIF_ROLE_NAMES)),
        subgraph_features=torch.rand(count, 8),
        relation_features=torch.rand(count, 4),
    )


def _model_config(**overrides: Any) -> dict[str, Any]:
    config: dict[str, Any] = {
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
        "lambda_subgraph": 0.5,
        "lambda_typology": 0.2,
        "lambda_camouflage": 0.2,
        "lambda_cross_scale": 0.1,
    }
    config.update(overrides)
    return config


def _forward_fixture(model_name: str = "cetra_motif", **overrides: Any) -> tuple[Any, Any]:
    partition = _partition()
    model = build_cetra_motif_model(model_name, _model_config(**overrides))
    output = model(
        torch.ones(3, 1),
        partition.temporal.endpoints,
        partition.temporal.edge_features,
        partition.temporal.source_history,
        partition.temporal.destination_history,
        partition.temporal.source_mask,
        partition.temporal.destination_mask,
        partition.subgraph_features,
        partition.motif_roles,
        partition.relation_features,
        torch.tensor([0, 0, 0, 1, 1, 1]),
        2,
    )
    return model, output


def test_subgraph_contract_rejects_empty_malformed_and_invalid_labels() -> None:
    valid = _positive_record()
    validate_record(valid.to_dict(), "subgraph_manifest")
    with pytest.raises(ValueError, match="require identifiers"):
        replace(valid, member_transaction_ids=(), edge_count=0)
    with pytest.raises(ValueError, match="invalid subgraph source label"):
        replace(valid, source_label_type="PROVEN_MONEY_LAUNDERING")
    with pytest.raises(ValueError, match="unverified typology"):
        replace(valid, source_typology="transfer_chain")
    with pytest.raises(ValueError, match="causal cutoff"):
        replace(valid, causal_timestamp=0, end_timestamp=1)


def test_deterministic_matched_negatives_exclude_alert_edges() -> None:
    transaction = {
        "tx_id": np.arange(1, 9, dtype=np.int64),
        "source_index": np.array([0, 1, 3, 4, 5, 6, 7, 8], dtype=np.int64),
        "target_index": np.array([1, 2, 4, 5, 6, 7, 8, 9], dtype=np.int64),
        "timestamp": np.array([0, 1, 0, 1, 0, 1, 0, 1], dtype=np.int64),
        "alert_id": np.array([7, 7, -1, -1, -1, -1, -1, -1], dtype=np.int64),
    }
    first = generate_matched_non_alert_subgraphs(transaction, [_positive_record()], seed=42)
    second = generate_matched_non_alert_subgraphs(transaction, [_positive_record()], seed=42)
    assert first == second
    assert first[0].source_label_type == MATCHED_NON_ALERT_SUBGRAPH
    assert first[0].edge_count == 2
    assert not set(first[0].member_transaction_ids) & {1, 2}
    validate_record(first[0].to_dict(), "negative_subgraph_manifest")


def test_subgraph_overlap_audit_prohibits_edges_but_quantifies_accounts() -> None:
    positive = _positive_record()
    negative = SubgraphRecord(
        subgraph_id="matched_non_alert:7",
        member_transaction_ids=(3, 4),
        member_account_ids=(0, 3, 4),
        causal_timestamp=1,
        start_timestamp=0,
        end_timestamp=1,
        edge_count=2,
        node_count=3,
        source_label_type=MATCHED_NON_ALERT_SUBGRAPH,
        source_provenance="fixture:negative",
        split_assignment="validation",
        source_typology=None,
        matched_source_alert_id=positive.subgraph_id,
        overlap_audit={"contains_source_alert_transaction": False},
    )
    # Add a disjoint test record so all declared partitions are present.
    test_record = replace(
        negative,
        subgraph_id="matched_non_alert:8",
        member_transaction_ids=(5,),
        member_account_ids=(5, 6),
        edge_count=1,
        node_count=2,
        split_assignment="test",
    )
    audit = audit_subgraph_splits([positive, negative, test_record])
    assert audit["status"] == "PASS"
    assert audit["split_pair_overlap"]["train__validation"]["shared_account_count"] == 1
    assert audit["split_pair_overlap"]["train__validation"]["shared_transaction_count"] == 0
    assert audit["entity_disjoint_claimed"] is False


def test_heterogeneous_graph_has_verified_types_relations_and_bounds() -> None:
    events = [
        EventRecord(1, 0, 1, 0, 10.0),
        EventRecord(2, 1, 2, 1, 11.0),
        EventRecord(3, 2, 0, 2, 12.0),
        EventRecord(4, 9, 0, 3, 99.0),
    ]
    graph = build_heterogeneous_event_graph(
        events,
        target_transaction_id=3,
        maximum_events=3,
        maximum_accounts=4,
        maximum_native_step_history=5,
    )
    assert graph.transaction_ids.tolist() == [1, 2, 3]
    assert graph.sends_edge_index.shape == (2, 3)
    assert graph.received_by_edge_index.shape == (2, 3)
    assert graph.event_features.shape == (3, 3)
    graph.validate()


def test_heterogeneous_graph_rejects_missing_endpoints_and_is_deterministic() -> None:
    events = [EventRecord(2, 1, 2, 1, 1.0), EventRecord(1, 0, 1, 0, 1.0)]
    first = build_heterogeneous_event_graph(
        events,
        target_transaction_id=2,
        maximum_events=2,
        maximum_accounts=3,
        maximum_native_step_history=2,
    )
    second = build_heterogeneous_event_graph(
        list(reversed(events)),
        target_transaction_id=2,
        maximum_events=2,
        maximum_accounts=3,
        maximum_native_step_history=2,
    )
    assert torch.equal(first.sends_edge_index, second.sends_edge_index)
    broken = HeterogeneousEventGraph(
        first.account_ids,
        first.transaction_ids,
        first.event_features,
        torch.tensor([[99, 0], [0, 1]]),
        first.received_by_edge_index,
        first.target_event_index,
        first.causal_cutoff_timestamp,
    )
    with pytest.raises(ValueError, match="missing endpoint"):
        broken.validate()


def test_causal_motif_roles_hide_future_cycle_fanout_and_chain_extension() -> None:
    source = np.array([0, 1, 2, 0], dtype=np.int64)
    destination = np.array([1, 2, 0, 3], dtype=np.int64)
    timestamps = np.array([0, 1, 2, 3], dtype=np.int64)
    identifiers = np.array([1, 2, 3, 4], dtype=np.int64)
    selected = (
        np.arange(4, dtype=np.int64),
        np.array([], dtype=np.int64),
        np.array([], dtype=np.int64),
    )
    contexts = _bounded_context(
        source=source,
        destination=destination,
        timestamps=timestamps,
        identifiers=identifiers,
        log_amount=np.ones(4, dtype=np.float32),
        tx_type=np.zeros(4, dtype=np.float32),
        selected_rows=selected,
        history_size=4,
    )
    roles = contexts[0][0]
    cycle_index = MOTIF_ROLE_NAMES.index("cycle_participant")
    disperser_index = MOTIF_ROLE_NAMES.index("potential_disperser")
    assert roles[0, cycle_index] == 0
    assert roles[1, cycle_index] == 0
    assert roles[2, cycle_index] == 1
    assert roles[0, disperser_index] == 0
    # Removing the future extension cannot change an earlier representation.
    shorter = _bounded_context(
        source=source[:3],
        destination=destination[:3],
        timestamps=timestamps[:3],
        identifiers=identifiers[:3],
        log_amount=np.ones(3, dtype=np.float32),
        tx_type=np.zeros(3, dtype=np.float32),
        selected_rows=(
            np.arange(3, dtype=np.int64),
            np.array([], dtype=np.int64),
            np.array([], dtype=np.int64),
        ),
        history_size=4,
    )[0][0]
    np.testing.assert_array_equal(roles[:3], shorter)


@pytest.mark.parametrize(
    "perturbation",
    ["historical_edge_masking", "feature_attenuation", "relation_masking", "history_truncation"],
)
def test_camouflage_is_deterministic_causal_label_safe_and_non_mutating(perturbation: str) -> None:
    partition = _partition()
    original = copy.deepcopy(partition)
    first = apply_camouflage(partition, CamouflageConfig(perturbation, 0.5, 42))
    second = apply_camouflage(partition, CamouflageConfig(perturbation, 0.5, 42))
    assert torch.equal(first.temporal.labels, partition.temporal.labels)
    assert torch.equal(first.temporal.source_history, second.temporal.source_history)
    assert torch.equal(first.relation_features, second.relation_features)
    assert torch.equal(partition.temporal.source_history, original.temporal.source_history)
    assert torch.equal(partition.relation_features, original.relation_features)


def test_zero_camouflage_is_identity_and_budget_is_enforced() -> None:
    partition = _partition()
    identity = apply_camouflage(partition, CamouflageConfig("historical_edge_masking", 0.0, 42))
    assert torch.equal(identity.temporal.source_history, partition.temporal.source_history)
    assert torch.equal(identity.temporal.source_mask, partition.temporal.source_mask)
    with pytest.raises(ValueError, match=r"\[0, 1\]"):
        CamouflageConfig("relation_masking", 1.1, 42)


@pytest.mark.parametrize("model_name", PHASE7_MODELS)
def test_phase7_models_have_transaction_and_subgraph_outputs(model_name: str) -> None:
    model, output = _forward_fixture(
        model_name,
        typology_enabled=model_name == "cetra_motif",
        pooling="attention" if model_name == "subgraph_temporal_baseline" else "motif_role_gated",
    )
    assert output.transaction_logits.shape == (6,)
    assert output.subgraph_logits is not None and output.subgraph_logits.shape == (2,)
    assert output.transaction_embeddings.shape == (6, 8)
    assert output.channel_gates.shape == (6, 4)
    assert torch.allclose(output.channel_gates.sum(dim=1), torch.ones(6))
    assert (
        output.typology_logits is not None
        if model_name == "cetra_motif"
        else output.typology_logits is None
    )
    metadata = phase7_model_metadata(
        model, _model_config(typology_enabled=model_name == "cetra_motif")
    )
    assert metadata.relation_parameter_count > 0
    assert metadata.parameter_count > metadata.transaction_head_parameter_count


def test_multitask_losses_are_finite_configurable_and_share_gradients() -> None:
    model, clean = _forward_fixture()
    _, camouflage = _forward_fixture()
    group_index = torch.tensor([0, 0, 0, 1, 1, 1])
    losses = multitask_loss(
        clean,
        transaction_labels=torch.tensor([0.0, 1.0, 0.0, 0.0, 1.0, 0.0]),
        subgraph_labels=torch.tensor([1.0, 0.0]),
        typology_labels=torch.tensor([0, -1]),
        group_index=group_index,
        camouflage=camouflage,
        config=_model_config(),
    )
    assert all(torch.isfinite(value) for value in losses.values())
    losses["total"].backward()
    assert model.event_feature_projection.weight.grad is not None
    assert model.subgraph_head[0].weight.grad is not None
    assert model.typology_head.weight.grad is not None
    disabled = multitask_loss(
        clean,
        transaction_labels=torch.tensor([0.0, 1.0, 0.0, 0.0, 1.0, 0.0]),
        config={"lambda_subgraph": 0.0, "lambda_typology": 0.0},
    )
    assert disabled["total"] == disabled["transaction"]


def test_consistency_losses_are_finite_and_cross_scale_is_bounded() -> None:
    first = torch.tensor([-2.0, 0.0, 2.0], requires_grad=True)
    second = torch.tensor([-1.5, 0.1, 1.5], requires_grad=True)
    js = bernoulli_jensen_shannon(first, second)
    cross = cross_scale_consistency(
        first,
        torch.tensor([0.0, 0.5]),
        torch.tensor([0, 0, 1]),
        2,
    )
    assert torch.isfinite(js) and js >= 0
    assert torch.isfinite(cross) and cross >= 0


def test_checkpoint_round_trip_embedding_export_and_fresh_state(tmp_path: Path) -> None:
    model, first = _forward_fixture()
    checkpoint = tmp_path / "model.pt"
    torch.save(model.state_dict(), checkpoint)
    restored, second_before = _forward_fixture()
    restored.load_state_dict(torch.load(checkpoint, weights_only=True))
    partition = _partition()
    restored.eval()
    second = restored(
        torch.ones(3, 1),
        partition.temporal.endpoints,
        partition.temporal.edge_features,
        partition.temporal.source_history,
        partition.temporal.destination_history,
        partition.temporal.source_mask,
        partition.temporal.destination_mask,
        partition.subgraph_features,
        partition.motif_roles,
        partition.relation_features,
        torch.tensor([0, 0, 0, 1, 1, 1]),
        2,
    )
    model.eval()
    _, repeated = _forward_fixture()
    assert second_before.transaction_logits.shape == first.transaction_logits.shape
    assert torch.isfinite(second.transaction_logits).all()
    exported = restored.export_embeddings(second)
    assert exported["transaction"].shape == (6, 8)
    assert exported["subgraph"].shape == (2, 8)
    assert torch.isfinite(repeated.transaction_logits).all()


def test_rank_correlation_identity() -> None:
    values = np.array([0.4, 0.1, 0.3, 0.2], dtype=np.float64)
    assert _rank_correlation(values, values) == pytest.approx(1.0)


def _write_firewall_fixture(root: Path) -> None:
    config_dir = root / "configs" / "models" / "phase7"
    config_dir.mkdir(parents=True)
    common = _model_config()
    (config_dir / "models.yaml").write_text(
        yaml.safe_dump({"common": common, "models": {"cetra_motif": {}}}), encoding="utf-8"
    )
    (config_dir / "full.yaml").write_text(
        yaml.safe_dump({"training": {"maximum_epochs": 2}, "row_limits": {}}),
        encoding="utf-8",
    )
    registry_dir = root / "evaluation_registry"
    registry_dir.mkdir()
    trials = {
        "trials": [
            {
                "experiment_id": "low-validation-high-test",
                "model_name": "cetra_motif",
                "variant": "full",
                "profile": "development",
                "status": "SUCCEEDED",
                "test_accessed": False,
                "validation_metrics": {"illicit_pr_auc": 0.1},
                "test_metrics": {"illicit_pr_auc": 0.99},
            },
            {
                "experiment_id": "high-validation-low-test",
                "model_name": "cetra_motif",
                "variant": "full",
                "profile": "development",
                "status": "SUCCEEDED",
                "test_accessed": False,
                "validation_metrics": {"illicit_pr_auc": 0.2},
                "test_metrics": {"illicit_pr_auc": 0.01},
            },
        ]
    }
    (registry_dir / "phase7_development_trials.yaml").write_text(
        yaml.safe_dump(trials), encoding="utf-8"
    )


def test_firewall_requires_freeze_and_selects_only_validation(tmp_path: Path) -> None:
    with pytest.raises(PermissionError, match="frozen"):
        _frozen_config(tmp_path)
    _write_firewall_fixture(tmp_path)
    frozen = freeze_canonical_configuration(root=tmp_path)
    assert frozen["selected_development_trial_id"] == "high-validation-low-test"
    assert frozen["test_accessed_before_freeze"] is False
    validate_record(frozen, "cetra_motif_config")


def test_development_search_never_requests_test_evaluation() -> None:
    requests = phase7_development_requests()
    assert len(requests) == 10
    assert all(request.mode == "development" for request in requests)
    assert {request.variant for request in requests} >= {
        "without_motif",
        "without_subgraph",
        "without_relation",
        "without_camouflage_consistency",
        "without_auxiliary_losses",
    }


def test_hypothesis_claim_novelty_and_camouflage_schemas() -> None:
    root = Path(__file__).resolve().parents[1]
    for path, schema in (
        ("evaluation_registry/research_hypotheses_phase7.yaml", "research_hypothesis"),
        ("evaluation_registry/research_claims_phase7.yaml", "research_claims_phase7"),
        ("evaluation_registry/candidate_novelty_phase7.yaml", "candidate_novelty"),
        ("configs/models/phase7/camouflage.yaml", "camouflage_config"),
    ):
        validate_record(yaml.safe_load((root / path).read_text(encoding="utf-8")), schema)


def test_phase7_experiment_schema_accepts_smoke_record_if_present() -> None:
    root = Path(__file__).resolve().parents[1]
    paths = sorted((root / "experiments" / "registry").glob("phase7-development-smoke-*.json"))
    if not paths:
        pytest.skip("ignored local AMLSim smoke evidence is not present")
    validate_record(json.loads(paths[-1].read_text(encoding="utf-8")), "phase7_experiment")
