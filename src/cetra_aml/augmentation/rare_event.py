"""Training-only sampling, graph augmentation, and label-scarcity contracts."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np
import torch
from sklearn.neighbors import NearestNeighbors

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.evaluation.phase7_data import Phase7Partition

SamplingStrategy = Literal[
    "none",
    "smote",
    "smote_tomek",
    "graph_transmote",
    "causal_augmentation",
    "synthetic_subgraph",
]

SAMPLING_STRATEGIES: tuple[SamplingStrategy, ...] = (
    "none",
    "smote",
    "smote_tomek",
    "graph_transmote",
    "causal_augmentation",
    "synthetic_subgraph",
)


@dataclass(frozen=True, slots=True)
class SyntheticVectorProvenance:
    """Lineage for one namespaced latent-space synthetic training example."""

    synthetic_id: str
    parent_positive_ids: tuple[int, int]
    interpolation_coefficient: float
    structural_neighborhood_source: str
    generated_feature_fingerprint: str
    generated_context_fingerprint: str
    split: str
    generation_seed: int
    provenance_type: str


@dataclass(frozen=True, slots=True)
class OversamplingResult:
    """Augmented frozen embeddings, labels, confidence weights, and audit metadata."""

    embeddings: torch.Tensor
    labels: torch.Tensor
    sample_weights: torch.Tensor
    provenance: tuple[SyntheticVectorProvenance, ...]
    audit: dict[str, object]


@dataclass(frozen=True, slots=True)
class ScarcityMask:
    """Deterministic labelled-training mask that leaves graph context untouched."""

    mask: torch.Tensor
    retention: float
    labelled_positive_count: int
    labelled_negative_count: int
    fingerprint: str


def _training_only(split: str) -> None:
    if split != "train":
        raise PermissionError("sampling, augmentation, and masking are training-only")


def _validate_oversampling_inputs(
    embeddings: torch.Tensor,
    labels: torch.Tensor,
    identifiers: torch.Tensor,
    *,
    split: str,
    ratio: float,
) -> tuple[torch.Tensor, int]:
    _training_only(split)
    if embeddings.ndim != 2 or labels.ndim != 1 or identifiers.ndim != 1:
        raise ValueError("oversampling requires aligned embeddings, labels, and identifiers")
    if len(embeddings) != len(labels) or len(labels) != len(identifiers):
        raise ValueError("oversampling inputs are not aligned")
    if not 0.0 < ratio <= 2.0:
        raise ValueError("synthetic ratio must remain in the registered (0, 2] budget")
    positive_indices = torch.nonzero(labels == 1, as_tuple=False).flatten()
    if positive_indices.numel() < 2:
        raise ValueError("oversampling requires at least two real training positives")
    count = max(1, round(float(positive_indices.numel()) * ratio))
    return positive_indices, count


def _positive_neighbors(
    embeddings: torch.Tensor,
    positive_indices: torch.Tensor,
    *,
    neighbors: int,
) -> torch.Tensor:
    positive = embeddings[positive_indices].detach().cpu().numpy().astype(np.float32)
    count = min(neighbors + 1, len(positive))
    search = NearestNeighbors(n_neighbors=count, algorithm="auto").fit(positive)
    indices = search.kneighbors(positive, return_distance=False)
    return torch.from_numpy(indices[:, 1:] if count > 1 else indices).long()


def smote_embeddings(
    embeddings: torch.Tensor,
    labels: torch.Tensor,
    identifiers: torch.Tensor,
    *,
    split: str,
    ratio: float,
    neighbors: int,
    seed: int,
    synthetic_confidence_weight: float,
) -> OversamplingResult:
    """Interpolate only real training-positive frozen embeddings with deterministic SMOTE."""
    positive_indices, synthetic_count = _validate_oversampling_inputs(
        embeddings, labels, identifiers, split=split, ratio=ratio
    )
    if neighbors < 1 or not 0.0 < synthetic_confidence_weight <= 1.0:
        raise ValueError("SMOTE neighbor or confidence configuration is invalid")
    nearest = _positive_neighbors(embeddings, positive_indices, neighbors=neighbors)
    generator = torch.Generator(device="cpu")
    generator.manual_seed(seed)
    anchor_offsets = torch.arange(synthetic_count) % positive_indices.numel()
    neighbor_choices = torch.randint(0, nearest.shape[1], (synthetic_count,), generator=generator)
    coefficients = torch.rand(synthetic_count, generator=generator)
    anchor_indices = positive_indices[anchor_offsets]
    neighbor_indices = positive_indices[nearest[anchor_offsets, neighbor_choices]]
    coefficients_device = coefficients.to(embeddings).unsqueeze(1)
    synthetic = embeddings[anchor_indices] + coefficients_device * (
        embeddings[neighbor_indices] - embeddings[anchor_indices]
    )
    provenance: list[SyntheticVectorProvenance] = []
    for offset in range(synthetic_count):
        parents = (
            int(identifiers[anchor_indices[offset]].item()),
            int(identifiers[neighbor_indices[offset]].item()),
        )
        vector = synthetic[offset].detach().cpu().tolist()
        provenance.append(
            SyntheticVectorProvenance(
                synthetic_id=f"synthetic:smote:s{seed}:{offset:06d}",
                parent_positive_ids=parents,
                interpolation_coefficient=float(coefficients[offset]),
                structural_neighborhood_source="embedding_positive_knn_training_only",
                generated_feature_fingerprint=stable_sha256(vector),
                generated_context_fingerprint=stable_sha256(list(parents)),
                split="train",
                generation_seed=seed,
                provenance_type="SMOTE_SYNTHETIC",
            )
        )
    combined_embeddings = torch.cat((embeddings, synthetic), dim=0)
    combined_labels = torch.cat(
        (labels, torch.ones(synthetic_count, dtype=labels.dtype, device=labels.device))
    )
    confidence = torch.cat(
        (
            torch.ones(len(labels), dtype=embeddings.dtype, device=embeddings.device),
            torch.full(
                (synthetic_count,),
                synthetic_confidence_weight,
                dtype=embeddings.dtype,
                device=embeddings.device,
            ),
        )
    )
    return OversamplingResult(
        combined_embeddings,
        combined_labels,
        confidence,
        tuple(provenance),
        {
            "strategy": "smote",
            "split": "train",
            "real_positive_count": int(positive_indices.numel()),
            "synthetic_positive_count": synthetic_count,
            "neighbors": min(neighbors, int(positive_indices.numel()) - 1),
            "ratio": ratio,
            "synthetic_fingerprint": stable_sha256(
                [item.generated_feature_fingerprint for item in provenance]
            ),
            "neighbor_search_partitions": ["train"],
            "validation_or_test_neighbor_search": False,
        },
    )


def smote_tomek_embeddings(
    embeddings: torch.Tensor,
    labels: torch.Tensor,
    identifiers: torch.Tensor,
    *,
    split: str,
    ratio: float,
    neighbors: int,
    seed: int,
    synthetic_confidence_weight: float,
) -> OversamplingResult:
    """Apply SMOTE then majority-only reciprocal Tomek-link removal in frozen space."""
    generated = smote_embeddings(
        embeddings,
        labels,
        identifiers,
        split=split,
        ratio=ratio,
        neighbors=neighbors,
        seed=seed,
        synthetic_confidence_weight=synthetic_confidence_weight,
    )
    values = generated.embeddings.detach().cpu().numpy().astype(np.float32)
    targets = generated.labels.detach().cpu().numpy().astype(np.int64)
    positive = np.flatnonzero(targets == 1)
    negative = np.flatnonzero(targets == 0)
    negative_search = NearestNeighbors(n_neighbors=1, algorithm="auto").fit(values[negative])
    positive_to_negative = negative[
        negative_search.kneighbors(values[positive], return_distance=False)[:, 0]
    ]
    positive_search = NearestNeighbors(n_neighbors=1, algorithm="auto").fit(values[positive])
    candidate_negative = np.unique(positive_to_negative)
    negative_to_positive = positive[
        positive_search.kneighbors(values[candidate_negative], return_distance=False)[:, 0]
    ]
    nearest_for_positive = dict(zip(positive.tolist(), positive_to_negative.tolist(), strict=True))
    tomek_negatives = [
        int(negative_index)
        for negative_index, positive_index in zip(
            candidate_negative.tolist(), negative_to_positive.tolist(), strict=True
        )
        if nearest_for_positive[int(positive_index)] == int(negative_index)
    ]
    keep = torch.ones(len(generated.labels), dtype=torch.bool, device=generated.labels.device)
    if tomek_negatives:
        keep[torch.tensor(tomek_negatives, dtype=torch.long, device=keep.device)] = False
    audit = {
        **generated.audit,
        "strategy": "smote_tomek",
        "tomek_policy": "exact_reciprocal_cross_class_nearest_neighbor_majority_only",
        "tomek_pairs_identified": len(tomek_negatives),
        "points_removed": len(tomek_negatives),
        "removed_positive_count": 0,
        "final_negative_count": int((generated.labels[keep] == 0).sum().item()),
        "final_positive_count": int((generated.labels[keep] == 1).sum().item()),
    }
    return OversamplingResult(
        generated.embeddings[keep],
        generated.labels[keep],
        generated.sample_weights[keep],
        generated.provenance,
        audit,
    )


def graph_transmote_embeddings(
    embeddings: torch.Tensor,
    labels: torch.Tensor,
    identifiers: torch.Tensor,
    structure_features: torch.Tensor,
    endpoints: torch.Tensor,
    timestamps: torch.Tensor,
    *,
    split: str,
    ratio: float,
    neighbors: int,
    seed: int,
    synthetic_confidence_weight: float,
) -> OversamplingResult:
    """Adapt graph-aware positive interpolation using latent and causal-context proximity."""
    positive_indices, synthetic_count = _validate_oversampling_inputs(
        embeddings, labels, identifiers, split=split, ratio=ratio
    )
    if structure_features.ndim != 2 or len(structure_features) != len(embeddings):
        raise ValueError("Graph Tran-SMOTE structure features must align")
    if endpoints.shape != (2, len(embeddings)) or timestamps.shape != labels.shape:
        raise ValueError("Graph Tran-SMOTE causal endpoint/timestamp lineage is not aligned")
    positive_embeddings = embeddings[positive_indices]
    positive_structure = structure_features[positive_indices].to(embeddings)
    structure_scale = positive_structure.std(dim=0, unbiased=False).clamp_min(1e-6)
    standardized = (positive_structure - positive_structure.mean(dim=0)) / structure_scale
    combined = torch.cat((positive_embeddings, standardized), dim=1)
    nearest = _positive_neighbors(combined, torch.arange(len(combined)), neighbors=neighbors)
    generator = torch.Generator(device="cpu")
    generator.manual_seed(seed)
    anchor_offsets = torch.arange(synthetic_count) % positive_indices.numel()
    neighbor_choices = torch.randint(0, nearest.shape[1], (synthetic_count,), generator=generator)
    coefficients = torch.rand(synthetic_count, generator=generator)
    anchor_indices = positive_indices[anchor_offsets]
    neighbor_indices = positive_indices[nearest[anchor_offsets, neighbor_choices]]
    coefficient_tensor = coefficients.to(embeddings).unsqueeze(1)
    synthetic = embeddings[anchor_indices] + coefficient_tensor * (
        embeddings[neighbor_indices] - embeddings[anchor_indices]
    )
    provenance: list[SyntheticVectorProvenance] = []
    for offset in range(synthetic_count):
        anchor = int(anchor_indices[offset])
        neighbor = int(neighbor_indices[offset])
        parents = (int(identifiers[anchor]), int(identifiers[neighbor]))
        context = {
            "parent_endpoints": [
                endpoints[:, anchor].detach().cpu().tolist(),
                endpoints[:, neighbor].detach().cpu().tolist(),
            ],
            "parent_timestamps": [int(timestamps[anchor]), int(timestamps[neighbor])],
            "causal_cutoff": max(int(timestamps[anchor]), int(timestamps[neighbor])),
        }
        provenance.append(
            SyntheticVectorProvenance(
                synthetic_id=f"synthetic:graph_transmote:s{seed}:{offset:06d}",
                parent_positive_ids=parents,
                interpolation_coefficient=float(coefficients[offset]),
                structural_neighborhood_source="joint_fused_embedding_and_causal_context_knn",
                generated_feature_fingerprint=stable_sha256(
                    synthetic[offset].detach().cpu().tolist()
                ),
                generated_context_fingerprint=stable_sha256(context),
                split="train",
                generation_seed=seed,
                provenance_type="GRAPH_SYNTHETIC",
            )
        )
    combined_embeddings = torch.cat((embeddings, synthetic), dim=0)
    combined_labels = torch.cat(
        (labels, torch.ones(synthetic_count, dtype=labels.dtype, device=labels.device))
    )
    weights = torch.cat(
        (
            torch.ones(len(labels), dtype=embeddings.dtype, device=embeddings.device),
            torch.full(
                (synthetic_count,),
                synthetic_confidence_weight,
                dtype=embeddings.dtype,
                device=embeddings.device,
            ),
        )
    )
    return OversamplingResult(
        combined_embeddings,
        combined_labels,
        weights,
        tuple(provenance),
        {
            "strategy": "graph_transmote_adapted",
            "exact_paper_reproduction_claimed": False,
            "split": "train",
            "real_positive_count": int(positive_indices.numel()),
            "synthetic_positive_count": synthetic_count,
            "synthetic_edge_context_count": synthetic_count,
            "neighbors": min(neighbors, int(positive_indices.numel()) - 1),
            "ratio": ratio,
            "structural_consistency": "joint_embedding_context_neighbor_constraint",
            "future_edges_generated": 0,
            "validation_or_test_neighbor_search": False,
            "synthetic_fingerprint": stable_sha256(
                [item.generated_feature_fingerprint for item in provenance]
            ),
        },
    )


def apply_causal_augmentation(
    partition: Phase7Partition,
    *,
    augmentation: str,
    probability: float,
    seed: int,
    split: str,
) -> Phase7Partition:
    """Return an ephemeral training view while preserving target, label, and cutoff tensors."""
    _training_only(split)
    allowed = {
        "historical_edge_dropout",
        "history_truncation",
        "relation_masking",
        "feature_masking",
        "transaction_context_dropout",
        "motif_role_masking",
        "local_neighborhood_dropout",
    }
    if augmentation not in allowed or not 0.0 <= probability <= 0.5:
        raise ValueError("unsupported augmentation or perturbation budget")
    generator = torch.Generator(device="cpu")
    generator.manual_seed(seed)
    temporal = partition.temporal
    source_history = temporal.source_history.clone()
    destination_history = temporal.destination_history.clone()
    source_mask = temporal.source_mask.clone()
    destination_mask = temporal.destination_mask.clone()
    edge_features = temporal.edge_features.clone()
    subgraph = partition.subgraph_features.clone()
    motif = partition.motif_roles.clone()
    relation = partition.relation_features.clone()

    if augmentation in {"historical_edge_dropout", "local_neighborhood_dropout"}:
        drop_source = torch.rand(source_mask.shape, generator=generator) < probability
        drop_destination = torch.rand(destination_mask.shape, generator=generator) < probability
        source_history[drop_source] = 0.0
        destination_history[drop_destination] = 0.0
        source_mask[drop_source] = False
        destination_mask[drop_destination] = False
    elif augmentation == "history_truncation":
        keep = max(1, round(source_history.shape[1] * (1.0 - probability)))
        source_history[:, keep:] = 0.0
        destination_history[:, keep:] = 0.0
        source_mask[:, keep:] = False
        destination_mask[:, keep:] = False
    elif augmentation == "relation_masking":
        mask = torch.rand(relation.shape, generator=generator) < probability
        relation[mask] = 0.0
    elif augmentation == "feature_masking":
        mask = torch.rand(edge_features.shape, generator=generator) < probability
        edge_features[mask] = 0.0
    elif augmentation == "transaction_context_dropout":
        mask = torch.rand(subgraph.shape, generator=generator) < probability
        subgraph[mask] = 0.0
    elif augmentation == "motif_role_masking":
        mask = torch.rand(motif.shape, generator=generator) < probability
        motif[mask] = 0.0

    augmented_temporal = type(temporal)(
        rows=temporal.rows,
        identifiers=temporal.identifiers,
        timestamps=temporal.timestamps,
        endpoints=temporal.endpoints,
        edge_features=edge_features,
        labels=temporal.labels,
        source_history=source_history,
        destination_history=destination_history,
        source_mask=source_mask,
        destination_mask=destination_mask,
        original_count=temporal.original_count,
        sampled=temporal.sampled,
    )
    return Phase7Partition(augmented_temporal, motif, subgraph, relation)


def deterministic_scarcity_mask(
    labels: torch.Tensor,
    *,
    retention: float,
    seed: int,
    split: str,
) -> ScarcityMask:
    """Retain a deterministic stratified fraction of training supervision only."""
    _training_only(split)
    if not 0.0 < retention <= 1.0:
        raise ValueError("label retention must be in (0, 1]")
    if labels.ndim != 1 or not torch.all((labels == 0) | (labels == 1)):
        raise ValueError("scarcity masks require binary training labels")
    generator = torch.Generator(device="cpu")
    generator.manual_seed(seed)
    mask = torch.zeros(len(labels), dtype=torch.bool)
    for value in (0, 1):
        indices = torch.nonzero(labels.detach().cpu() == value, as_tuple=False).flatten()
        retain = len(indices) if retention == 1.0 else max(1, round(len(indices) * retention))
        chosen = indices[torch.randperm(len(indices), generator=generator)[:retain]]
        mask[chosen] = True
    selected = labels.detach().cpu()[mask]
    fingerprint = stable_sha256(
        {
            "retention": retention,
            "seed": seed,
            "retained_indices": torch.nonzero(mask, as_tuple=False).flatten().tolist(),
        }
    )
    return ScarcityMask(
        mask=mask.to(labels.device),
        retention=retention,
        labelled_positive_count=int((selected == 1).sum()),
        labelled_negative_count=int((selected == 0).sum()),
        fingerprint=fingerprint,
    )
