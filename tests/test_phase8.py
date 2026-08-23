from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
import torch
import yaml
from jsonschema import ValidationError
from torch.nn import functional as F

from cetra_aml.augmentation.rare_event import (
    OversamplingResult,
    apply_causal_augmentation,
    deterministic_scarcity_mask,
    graph_transmote_embeddings,
    smote_embeddings,
    smote_tomek_embeddings,
)
from cetra_aml.augmentation.realism import (
    RealismGraph,
    audit_synthetic_contamination,
    evaluate_synthetic_realism,
    graph_metric_vector,
    maximum_mean_discrepancy,
    realism_graph_from_compiled,
)
from cetra_aml.augmentation.synthesis import (
    ProviderUnavailableError,
    UnavailableScenarioProvider,
    compile_scenario,
    deterministic_fixture_scenarios,
    execute_provider_generation,
    scenario_from_json,
)
from cetra_aml.evaluation.phase7_data import Phase7Partition
from cetra_aml.evaluation.phase8 import (
    PHASE8_METHODS,
    _sampling_training_diagnostics,
    _transaction_loss,
    load_phase8_config,
)
from cetra_aml.evaluation.temporal_data import TemporalPartition
from cetra_aml.losses.rare_event import (
    asymmetric_focal_binary_cross_entropy,
    cetra_rare_transaction_loss,
    focal_binary_cross_entropy,
    mine_hard_negative_pairs,
    pairwise_ranking_loss,
    training_class_weights,
    weighted_binary_cross_entropy,
)
from cetra_aml.schema_validation import validate_record

ROOT = Path(__file__).resolve().parents[1]


def _binary() -> tuple[torch.Tensor, torch.Tensor]:
    return torch.tensor([-1.0, 0.5, 2.0, -3.0]), torch.tensor([0.0, 1.0, 1.0, 0.0])


def _partition() -> Phase7Partition:
    count = 8
    temporal = TemporalPartition(
        rows=np.arange(count, dtype=np.int64),
        identifiers=torch.arange(100, 100 + count),
        timestamps=torch.arange(count),
        endpoints=torch.tensor([[0, 0, 1, 1, 2, 2, 3, 3], [1, 2, 2, 3, 3, 0, 0, 1]]),
        edge_features=torch.arange(count * 3, dtype=torch.float32).reshape(count, 3),
        labels=torch.tensor([0.0, 1.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0]),
        source_history=torch.ones((count, 4, 4)),
        destination_history=torch.ones((count, 4, 4)),
        source_mask=torch.ones((count, 4), dtype=torch.bool),
        destination_mask=torch.ones((count, 4), dtype=torch.bool),
        original_count=count,
        sampled=False,
    )
    return Phase7Partition(
        temporal=temporal,
        motif_roles=torch.ones((count, 10)),
        subgraph_features=torch.ones((count, 8)),
        relation_features=torch.ones((count, 4)),
    )


def test_sampling_diagnostics_separate_real_and_synthetic_training_positives() -> None:
    class HeadContainer:
        def __init__(self) -> None:
            self.transaction_head = torch.nn.Linear(2, 1)

    model = HeadContainer()
    generated = OversamplingResult(
        embeddings=torch.tensor([[0.0, 0.0], [1.0, 1.0], [0.5, 0.5], [0.75, 0.75]]),
        labels=torch.tensor([0.0, 1.0, 1.0, 1.0]),
        sample_weights=torch.tensor([1.0, 1.0, 0.7, 0.7]),
        provenance=(),
        audit={},
    )
    diagnostics = _sampling_training_diagnostics(
        model,  # type: ignore[arg-type]
        generated,
        batch_size=2,
        device=torch.device("cpu"),
    )
    assert diagnostics["real_training_positive_loss"] >= 0.0
    assert diagnostics["synthetic_training_positive_loss"] >= 0.0
    assert diagnostics["mean_nearest_real_positive_embedding_distance"] > 0.0


def _graph(identifier: str, split: str, amount_shift: float = 0.0) -> RealismGraph:
    return RealismGraph(
        graph_id=identifier,
        split=split,
        account_ids=(f"{identifier}:a", f"{identifier}:b", f"{identifier}:c"),
        transaction_ids=(f"{identifier}:t0", f"{identifier}:t1", f"{identifier}:t2"),
        source_accounts=(f"{identifier}:a", f"{identifier}:b", f"{identifier}:c"),
        destination_accounts=(f"{identifier}:b", f"{identifier}:c", f"{identifier}:a"),
        timestamps=(0, 1, 2),
        amounts=(10.0 + amount_shift, 20.0 + amount_shift, 30.0 + amount_shift),
        transaction_types=(0, 0, 0),
        motif_roles=("cycle_participant",),
    )


def test_weighted_bce_matches_manual_element_weights() -> None:
    logits, labels = _binary()
    weights = training_class_weights(
        labels, strategy="weighted_bce", positive_multiplier=3.0, split="train"
    )
    observed = weighted_binary_cross_entropy(logits, labels, weights)
    raw = F.binary_cross_entropy_with_logits(logits, labels, reduction="none")
    expected = (
        raw
        * torch.where(
            labels > 0.5,
            torch.tensor(weights.positive),
            torch.tensor(weights.negative),
        )
    ).mean()
    assert torch.allclose(observed, expected)


def test_effective_number_weights_are_normalized_and_training_only() -> None:
    labels = torch.tensor([0.0] * 20 + [1.0] * 2)
    weights = training_class_weights(labels, strategy="effective_number", beta=0.99, split="train")
    mean_weight = (20 * weights.negative + 2 * weights.positive) / 22
    assert mean_weight == pytest.approx(1.0)
    assert weights.positive > weights.negative
    with pytest.raises(PermissionError):
        training_class_weights(labels, strategy="effective_number", split="test")


def test_focal_loss_matches_gamma_zero_alpha_bce() -> None:
    logits, labels = _binary()
    observed = focal_binary_cross_entropy(logits, labels, alpha=0.5, gamma=0.0)
    assert observed == pytest.approx(
        float(0.5 * F.binary_cross_entropy_with_logits(logits, labels))
    )


def test_asymmetric_focal_suppresses_easy_negatives() -> None:
    logits = torch.tensor([-8.0, 0.0])
    labels = torch.zeros(2)
    focused = asymmetric_focal_binary_cross_entropy(
        logits,
        labels,
        alpha_positive=0.9,
        alpha_negative=0.1,
        gamma_positive=1.0,
        gamma_negative=4.0,
    )
    assert torch.isfinite(focused)
    assert focused < F.binary_cross_entropy_with_logits(logits, labels)


@pytest.mark.parametrize("value", [-1000.0, 1000.0])
def test_rare_losses_have_finite_gradients_at_extreme_logits(value: float) -> None:
    logits = torch.tensor([value, -value], requires_grad=True)
    labels = torch.tensor([1.0, 0.0])
    loss = asymmetric_focal_binary_cross_entropy(logits, labels)
    loss.backward()
    assert torch.isfinite(loss)
    assert logits.grad is not None and torch.isfinite(logits.grad).all()


def test_zero_positive_minibatch_is_finite() -> None:
    logits = torch.zeros(6, requires_grad=True)
    loss = focal_binary_cross_entropy(logits, torch.zeros(6))
    loss.backward()
    assert torch.isfinite(loss)


def test_ranking_loss_decreases_with_larger_positive_margin() -> None:
    negative = torch.tensor([0.0, 0.0])
    assert pairwise_ranking_loss(torch.tensor([2.0, 3.0]), negative) < pairwise_ranking_loss(
        torch.tensor([-2.0, -1.0]), negative
    )


def test_hard_negative_mining_is_training_only_bounded_and_deterministic() -> None:
    logits = torch.tensor([2.0, 1.0, 0.9, 0.8, -1.0, -2.0])
    labels = torch.tensor([1.0, 1.0, 0.0, 0.0, 0.0, 0.0])
    structure = torch.arange(18, dtype=torch.float32).reshape(6, 3)
    first = mine_hard_negative_pairs(
        logits, labels, structure, split="train", maximum_pairs=2, hard_fraction=0.5, seed=7
    )
    second = mine_hard_negative_pairs(
        logits, labels, structure, split="train", maximum_pairs=2, hard_fraction=0.5, seed=7
    )
    assert torch.equal(first.negative_indices, second.negative_indices)
    assert len(first.negative_indices) <= 2
    assert first.hard_count == 1 and first.random_count == 1
    with pytest.raises(PermissionError):
        mine_hard_negative_pairs(
            logits,
            labels,
            structure,
            split="validation",
            maximum_pairs=2,
            hard_fraction=0.5,
            seed=7,
        )


def test_cetra_rare_gradients_reach_input_head_and_components_disable() -> None:
    encoder = torch.nn.Linear(3, 4)
    head = torch.nn.Linear(4, 1)
    inputs = torch.randn(8, 3)
    labels = torch.tensor([1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0])
    logits = head(encoder(inputs)).squeeze(1)
    weights = training_class_weights(labels, strategy="effective_number", beta=0.99, split="train")
    losses, selection = cetra_rare_transaction_loss(
        logits,
        labels,
        inputs,
        weights,
        split="train",
        alpha_positive=0.9,
        alpha_negative=0.1,
        gamma_positive=1.0,
        gamma_negative=4.0,
        lambda_ranking=0.0,
        ranking_temperature=1.0,
        maximum_pairs=4,
        hard_fraction=0.5,
        seed=2,
    )
    losses["total"].backward()
    assert selection.random_count > 0
    assert encoder.weight.grad is not None and head.weight.grad is not None


@pytest.mark.parametrize(
    "component",
    [
        "rarity_only",
        "focal_only",
        "ranking_only",
        "rarity_focal",
        "rarity_ranking",
        "focal_ranking",
        "full",
    ],
)
def test_cetra_rare_component_diagnostics_execute_independently(component: str) -> None:
    logits = torch.tensor([0.2, -0.3, 0.8, -1.0], requires_grad=True)
    labels = torch.tensor([1.0, 0.0, 0.0, 0.0])
    config, _ = load_phase8_config("cetra_rare", "smoke", overrides={"rare_component": component})
    weights = training_class_weights(labels, strategy="effective_number", beta=0.99, split="train")
    loss, _ = _transaction_loss(logits, labels, torch.randn(4, 5), config, weights, seed=3)
    loss.backward()
    assert torch.isfinite(loss)


def test_smote_is_train_only_deterministic_and_records_lineage() -> None:
    embeddings = torch.tensor([[0.0, 0.0], [1.0, 1.0], [2.0, 2.0], [-1.0, -1.0]])
    labels = torch.tensor([1.0, 1.0, 0.0, 0.0])
    identifiers = torch.tensor([10, 11, 12, 13])
    kwargs = dict(split="train", ratio=1.0, neighbors=1, seed=9, synthetic_confidence_weight=0.5)
    first = smote_embeddings(embeddings, labels, identifiers, **kwargs)
    second = smote_embeddings(embeddings, labels, identifiers, **kwargs)
    assert torch.equal(first.embeddings, second.embeddings)
    assert len(first.labels) == 6 and int(first.labels.sum()) == 4
    assert all(0.0 <= item.interpolation_coefficient <= 1.0 for item in first.provenance)
    assert all(item.split == "train" for item in first.provenance)
    with pytest.raises(PermissionError):
        smote_embeddings(embeddings, labels, identifiers, **{**kwargs, "split": "test"})


def test_smote_tomek_never_removes_validation_or_positive_examples() -> None:
    embeddings = torch.tensor([[0.0], [0.1], [0.11], [2.0], [3.0]])
    labels = torch.tensor([1.0, 1.0, 0.0, 0.0, 0.0])
    result = smote_tomek_embeddings(
        embeddings,
        labels,
        torch.arange(5),
        split="train",
        ratio=0.5,
        neighbors=1,
        seed=2,
        synthetic_confidence_weight=0.5,
    )
    assert result.audit["removed_positive_count"] == 0
    assert result.audit["validation_or_test_neighbor_search"] is False


def test_graph_transmote_has_structural_lineage_and_no_future_edges() -> None:
    partition = _partition()
    result = graph_transmote_embeddings(
        torch.randn(8, 4),
        partition.temporal.labels,
        partition.temporal.identifiers,
        torch.randn(8, 5),
        partition.temporal.endpoints,
        partition.temporal.timestamps,
        split="train",
        ratio=0.5,
        neighbors=1,
        seed=4,
        synthetic_confidence_weight=0.5,
    )
    assert result.audit["future_edges_generated"] == 0
    assert result.audit["exact_paper_reproduction_claimed"] is False
    assert all(
        item.synthetic_id.startswith("synthetic:graph_transmote") for item in result.provenance
    )


@pytest.mark.parametrize(
    "augmentation",
    [
        "historical_edge_dropout",
        "history_truncation",
        "relation_masking",
        "feature_masking",
        "transaction_context_dropout",
        "motif_role_masking",
        "local_neighborhood_dropout",
    ],
)
def test_causal_augmentation_preserves_target_label_cutoff_and_raw_data(augmentation: str) -> None:
    original = _partition()
    raw_history = original.temporal.source_history.clone()
    first = apply_causal_augmentation(
        original, augmentation=augmentation, probability=0.25, seed=8, split="train"
    )
    second = apply_causal_augmentation(
        original, augmentation=augmentation, probability=0.25, seed=8, split="train"
    )
    assert torch.equal(original.temporal.identifiers, first.temporal.identifiers)
    assert torch.equal(original.temporal.labels, first.temporal.labels)
    assert torch.equal(original.temporal.timestamps, first.temporal.timestamps)
    assert torch.equal(original.temporal.source_history, raw_history)
    assert torch.equal(first.temporal.source_history, second.temporal.source_history)
    with pytest.raises(ValueError):
        apply_causal_augmentation(
            original, augmentation=augmentation, probability=0.75, seed=8, split="train"
        )


def test_synthesis_schema_rejects_malformed_and_unsupported_typology() -> None:
    with pytest.raises(ValueError):
        scenario_from_json("not-json")
    record = deterministic_fixture_scenarios()[0].to_record()
    record["intended_source_typology"] = "detector_motif"
    with pytest.raises(ValidationError):
        scenario_from_json(json.dumps(record))


def test_scenario_compilation_is_deterministic_training_conditioned_and_namespaced() -> None:
    scenario = deterministic_fixture_scenarios()[0]
    kwargs = dict(
        training_amounts=np.array([10.0, 20.0, 30.0]),
        training_step_gaps=np.array([1, 2, 3]),
        training_transaction_types=np.array([0, 1]),
        split="train",
        seed=5,
        provider_metadata={"semantic_source": "FIXTURE", "provider_model": "FIXTURE"},
    )
    first = compile_scenario(scenario, **kwargs)
    second = compile_scenario(scenario, **kwargs)
    assert first == second
    assert set(first.amounts) <= {10.0, 20.0, 30.0}
    assert all(value.startswith("synthetic:") for value in first.transaction_ids)
    assert first.provenance["llm_numeric_values_used"] is False
    assert first.provenance["credentials_recorded"] is False
    with pytest.raises(PermissionError):
        compile_scenario(scenario, **{**kwargs, "split": "validation"})


def test_provider_unavailable_is_honest_and_writes_no_credentials() -> None:
    provider = UnavailableScenarioProvider()
    with pytest.raises(ProviderUnavailableError):
        provider.generate("{}", seed=1)
    scenario, evidence = execute_provider_generation(provider, schema_text="{}", seed=1)
    assert scenario is None
    assert evidence["real_llm_execution_status"] == "EXECUTION_BLOCKED_NO_PROVIDER"
    assert evidence["credentials_recorded"] is False


def test_realism_metrics_and_embedding_distances_are_finite() -> None:
    real = [_graph(f"r{i}", "train", float(i)) for i in range(6)]
    synthetic = [_graph(f"s{i}", "train", float(i) + 0.5) for i in range(4)]
    result = evaluate_synthetic_realism(
        real,
        synthetic,
        real_embeddings=np.arange(24, dtype=np.float64).reshape(6, 4),
        synthetic_embeddings=np.arange(16, dtype=np.float64).reshape(4, 4) + 0.2,
        seed=2,
    )
    assert np.isfinite(result["summary"]["embedding_mmd"])
    assert "native_step_span" in result["per_dimension"]
    assert len(graph_metric_vector(real[0])) == 18
    assert maximum_mean_discrepancy(np.ones((2, 2)), np.ones((2, 2))) == pytest.approx(0.0)


def test_contamination_rejects_exact_validation_copy_and_admits_distinct_graph() -> None:
    exact = _graph("x", "validation")
    distinct = _graph("different", "train", 100.0)
    references = {"train": [distinct], "validation": [exact], "test": [_graph("z", "test", 50.0)]}
    embeddings = {
        "train": np.array([[0.0, 1.0]]),
        "validation": np.array([[1.0, 0.0]]),
        "test": np.array([[0.5, 0.5]]),
    }
    result = audit_synthetic_contamination(
        [exact],
        references,
        synthetic_embeddings=np.array([[1.0, 0.0]]),
        reference_embeddings=embeddings,
        near_feature_distance_threshold=0.001,
        near_embedding_cosine_threshold=0.999,
    )
    assert result["status"] == "FAIL"
    assert result["rejected_count"] == 1


def test_compiled_fixture_converts_to_realism_graph() -> None:
    scenario = deterministic_fixture_scenarios()[1]
    compiled = compile_scenario(
        scenario,
        training_amounts=np.array([1.0, 2.0]),
        training_step_gaps=np.array([1]),
        training_transaction_types=np.array([0]),
        split="train",
        seed=1,
        provider_metadata={"semantic_source": "FIXTURE"},
    )
    graph = realism_graph_from_compiled(compiled)
    assert graph.graph_id.startswith("synthetic:")
    assert len(graph.account_ids) == 4


@pytest.mark.parametrize("retention", [1.0, 0.5, 0.25, 0.1, 0.05])
def test_label_scarcity_mask_is_deterministic_stratified_and_context_neutral(
    retention: float,
) -> None:
    labels = torch.tensor([0.0] * 100 + [1.0] * 20)
    first = deterministic_scarcity_mask(labels, retention=retention, seed=42, split="train")
    second = deterministic_scarcity_mask(labels, retention=retention, seed=42, split="train")
    assert torch.equal(first.mask, second.mask)
    assert first.labelled_positive_count >= 1 and first.labelled_negative_count >= 1
    if retention == 1.0:
        assert torch.all(first.mask)
        assert first.labelled_positive_count == 20
        assert first.labelled_negative_count == 100
    with pytest.raises(PermissionError):
        deterministic_scarcity_mask(labels, retention=retention, seed=42, split="test")


def test_phase8_configs_registries_and_schemas_are_versioned() -> None:
    expected = {
        "models",
        "smoke",
        "development",
        "canonical",
        "scarcity",
        "synthesis",
        "realism",
        "unified_benchmark",
    }
    directory = ROOT / "configs" / "models" / "phase8"
    assert expected <= {path.stem for path in directory.glob("*.yaml")}
    models = yaml.safe_load((directory / "models.yaml").read_text(encoding="utf-8"))
    assert tuple(models["methods"]) == PHASE8_METHODS
    hypotheses = yaml.safe_load(
        (ROOT / "evaluation_registry" / "research_hypotheses_phase8.yaml").read_text(
            encoding="utf-8"
        )
    )
    claims = yaml.safe_load(
        (ROOT / "evaluation_registry" / "research_claims_phase8.yaml").read_text(encoding="utf-8")
    )
    novelty = yaml.safe_load(
        (ROOT / "evaluation_registry" / "candidate_novelty_phase8.yaml").read_text(encoding="utf-8")
    )
    validate_record(hypotheses, "research_hypothesis_phase8")
    validate_record(claims, "research_claims_phase8")
    validate_record(novelty, "candidate_novelty_phase8")
    assert "PROVEN" not in json.dumps((hypotheses, claims, novelty))
    assert novelty["literature_audit_still_required"] is True


def test_frozen_phase8_evidence_and_figure_tables_validate() -> None:
    evidence = json.loads(
        (ROOT / "evaluation_registry" / "phase8_evidence.json").read_text(encoding="utf-8")
    )
    figures = json.loads(
        (ROOT / "evaluation_registry" / "phase8_figure_data.json").read_text(encoding="utf-8")
    )
    validate_record(evidence, "phase8_evidence")
    validate_record(figures, "phase8_figure_data")
    assert len(evidence["canonical_runs"]) == 20
    assert len(evidence["development_trials"]) == 32
    assert evidence["primary_effect"]["decision_collapse_resolved"] is False
    assert evidence["synthesis"]["real_llm_execution"]["real_llm_execution_status"] == (
        "EXECUTION_BLOCKED_NO_PROVIDER"
    )
    assert len(figures["tables"]["label_retention_curves"]) == 30


def test_phase8_firewalls_record_exactly_once_matrices() -> None:
    main = yaml.safe_load(
        (ROOT / "evaluation_registry" / "phase8_test_firewall.yaml").read_text(encoding="utf-8")
    )
    scarcity = yaml.safe_load(
        (ROOT / "evaluation_registry" / "phase8_scarcity_firewall.yaml").read_text(encoding="utf-8")
    )
    assert len(main["canonical_test_evaluations"]) == 20
    assert len(scarcity["canonical_test_evaluations"]) == 30
    assert not main["invalidated_tests"] and not scarcity["invalidated_tests"]
    assert all(item["status"] == "EXECUTED_ONCE" for item in main["canonical_test_evaluations"])
    assert all(item["status"] == "EXECUTED_ONCE" for item in scarcity["canonical_test_evaluations"])
