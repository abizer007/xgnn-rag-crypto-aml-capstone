"""Numerically stable rare-event objectives for Phase 8.

The functions in this module operate only on caller-supplied tensors.  Dataset
partition enforcement lives at the hard-negative boundary so validation or test
examples cannot accidentally become training pairs.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, cast

import torch
from torch import nn
from torch.nn import functional as F

LossStrategy = Literal[
    "unweighted_bce",
    "weighted_bce",
    "inverse_frequency",
    "effective_number",
    "focal",
    "asymmetric_focal",
    "cetra_rare",
]

LOSS_STRATEGIES: tuple[LossStrategy, ...] = (
    "unweighted_bce",
    "weighted_bce",
    "inverse_frequency",
    "effective_number",
    "focal",
    "asymmetric_focal",
    "cetra_rare",
)


@dataclass(frozen=True, slots=True)
class ClassWeights:
    """Normalized negative and positive weights derived from training labels."""

    negative: float
    positive: float
    negative_count: int
    positive_count: int
    source: str


@dataclass(frozen=True, slots=True)
class HardNegativeSelection:
    """Bounded positive-negative logit pairs and auditable selection counts."""

    positive_indices: torch.Tensor
    negative_indices: torch.Tensor
    hard_count: int
    random_count: int
    average_positive_logit: float
    average_hard_negative_logit: float
    average_easy_negative_logit: float


def _validate_binary_labels(labels: torch.Tensor) -> torch.Tensor:
    values = labels.to(dtype=torch.float32)
    if values.ndim != 1 or not torch.all((values == 0) | (values == 1)):
        raise ValueError("rare-event objectives require a one-dimensional binary label tensor")
    return values


def training_class_weights(
    labels: torch.Tensor,
    *,
    strategy: Literal["weighted_bce", "inverse_frequency", "effective_number"],
    positive_multiplier: float = 1.0,
    beta: float = 0.9999,
    split: str = "train",
) -> ClassWeights:
    """Derive stable class weights from training labels and normalize mean weight to one."""
    if split != "train":
        raise PermissionError("class weights may be derived only from training labels")
    values = _validate_binary_labels(labels)
    positive_count = int(values.sum().item())
    negative_count = len(values) - positive_count
    if positive_count <= 0 or negative_count <= 0:
        raise ValueError("class weighting requires both training classes")
    if strategy == "weighted_bce":
        if not 0.0 < positive_multiplier <= 10_000.0:
            raise ValueError("positive multiplier must be finite and in (0, 10000]")
        raw_negative, raw_positive = 1.0, float(positive_multiplier)
    elif strategy == "inverse_frequency":
        raw_negative = 1.0 / negative_count
        raw_positive = 1.0 / positive_count
    elif strategy == "effective_number":
        if not 0.0 <= beta < 1.0:
            raise ValueError("effective-number beta must be in [0, 1)")
        raw_negative = (1.0 - beta) / (1.0 - beta**negative_count)
        raw_positive = (1.0 - beta) / (1.0 - beta**positive_count)
    else:
        raise ValueError(f"unsupported class-weight strategy: {strategy}")
    normalizer = (negative_count * raw_negative + positive_count * raw_positive) / len(values)
    return ClassWeights(
        negative=raw_negative / normalizer,
        positive=raw_positive / normalizer,
        negative_count=negative_count,
        positive_count=positive_count,
        source=strategy,
    )


def weighted_binary_cross_entropy(
    logits: torch.Tensor,
    labels: torch.Tensor,
    weights: ClassWeights,
    *,
    sample_weights: torch.Tensor | None = None,
) -> torch.Tensor:
    """Return element-weighted BCE with optional provenance confidence weights."""
    targets = _validate_binary_labels(labels).to(device=logits.device, dtype=logits.dtype)
    if logits.shape != targets.shape:
        raise ValueError("weighted BCE logits and labels must align")
    class_weights = torch.where(
        targets > 0.5,
        logits.new_tensor(weights.positive),
        logits.new_tensor(weights.negative),
    )
    if sample_weights is not None:
        if sample_weights.shape != logits.shape or torch.any(sample_weights <= 0):
            raise ValueError("sample weights must be positive and aligned")
        class_weights = class_weights * sample_weights.to(logits)
    return (
        F.binary_cross_entropy_with_logits(logits, targets, reduction="none") * class_weights
    ).mean()


def focal_binary_cross_entropy(
    logits: torch.Tensor,
    labels: torch.Tensor,
    *,
    alpha: float = 0.75,
    gamma: float = 2.0,
    sample_weights: torch.Tensor | None = None,
) -> torch.Tensor:
    """Compute standard alpha-balanced focal BCE directly from stable BCE logits."""
    if not 0.0 <= alpha <= 1.0 or not 0.0 <= gamma <= 8.0:
        raise ValueError("focal alpha/gamma are outside the bounded Phase 8 domain")
    targets = _validate_binary_labels(labels).to(device=logits.device, dtype=logits.dtype)
    bce = F.binary_cross_entropy_with_logits(logits, targets, reduction="none")
    probability = torch.sigmoid(logits)
    probability_true = torch.where(targets > 0.5, probability, 1.0 - probability)
    alpha_true = torch.where(
        targets > 0.5, logits.new_tensor(alpha), logits.new_tensor(1.0 - alpha)
    )
    values = alpha_true * (1.0 - probability_true).pow(gamma) * bce
    if sample_weights is not None:
        values = values * sample_weights.to(logits)
    return cast(torch.Tensor, values.mean())


def asymmetric_focal_binary_cross_entropy(
    logits: torch.Tensor,
    labels: torch.Tensor,
    *,
    alpha_positive: float = 0.8,
    alpha_negative: float = 0.2,
    gamma_positive: float = 1.0,
    gamma_negative: float = 4.0,
    sample_weights: torch.Tensor | None = None,
) -> torch.Tensor:
    """Compute positive/negative asymmetric focal BCE with stable logits."""
    if not 0.0 <= alpha_positive <= 1.0 or not 0.0 <= alpha_negative <= 1.0:
        raise ValueError("asymmetric focal alphas must be in [0, 1]")
    if not 0.0 <= gamma_positive <= 8.0 or not 0.0 <= gamma_negative <= 8.0:
        raise ValueError("asymmetric focal gammas are outside the bounded domain")
    targets = _validate_binary_labels(labels).to(device=logits.device, dtype=logits.dtype)
    positive_bce = F.softplus(-logits)
    negative_bce = F.softplus(logits)
    probability = torch.sigmoid(logits)
    values = (
        targets * alpha_positive * (1.0 - probability).pow(gamma_positive) * positive_bce
        + (1.0 - targets) * alpha_negative * probability.pow(gamma_negative) * negative_bce
    )
    if sample_weights is not None:
        values = values * sample_weights.to(logits)
    return cast(torch.Tensor, values.mean())


def _standardized_cosine(features: torch.Tensor) -> torch.Tensor:
    centered = features - features.mean(dim=0, keepdim=True)
    scale = centered.std(dim=0, keepdim=True, unbiased=False).clamp_min(1e-6)
    return F.normalize(centered / scale, p=2, dim=1, eps=1e-8)


def mine_hard_negative_pairs(
    logits: torch.Tensor,
    labels: torch.Tensor,
    structure_features: torch.Tensor,
    *,
    split: str,
    maximum_pairs: int,
    hard_fraction: float,
    seed: int,
) -> HardNegativeSelection:
    """Select deterministic score/structure hard negatives plus retained random negatives."""
    if split != "train":
        raise PermissionError("hard-negative mining is training-only")
    targets = _validate_binary_labels(labels).to(device=logits.device)
    if structure_features.ndim != 2 or len(structure_features) != len(logits):
        raise ValueError("structure features must align with logits")
    if maximum_pairs < 1 or not 0.0 <= hard_fraction < 1.0:
        raise ValueError("hard-negative pair budget is invalid")
    positives = torch.nonzero(targets > 0.5, as_tuple=False).flatten()
    negatives = torch.nonzero(targets < 0.5, as_tuple=False).flatten()
    if positives.numel() == 0 or negatives.numel() == 0:
        empty = torch.empty(0, dtype=torch.long, device=logits.device)
        mean = float(logits.detach().mean().cpu()) if logits.numel() else 0.0
        return HardNegativeSelection(empty, empty, 0, 0, mean, mean, mean)
    pair_count = min(maximum_pairs, max(int(positives.numel()), 1), int(negatives.numel()))
    hard_count = min(round(pair_count * hard_fraction), pair_count - 1)
    random_count = pair_count - hard_count
    normalized = _standardized_cosine(structure_features.detach().to(dtype=torch.float32))
    positive_centroid = normalized[positives].mean(dim=0)
    structural_similarity = normalized[negatives] @ positive_centroid
    score = logits.detach()[negatives].to(dtype=torch.float32)
    score = (score - score.mean()) / score.std(unbiased=False).clamp_min(1e-6)
    combined = score + structural_similarity
    order = torch.argsort(combined, descending=True, stable=True)
    hard_negatives = negatives[order[:hard_count]]
    remaining = negatives[order[hard_count:]]
    generator = torch.Generator(device="cpu")
    generator.manual_seed(seed)
    permutation = torch.randperm(int(remaining.numel()), generator=generator).to(logits.device)
    random_negatives = remaining[permutation[:random_count]]
    selected_negatives = torch.cat((hard_negatives, random_negatives))
    positive_order = torch.argsort(logits.detach()[positives], stable=True)
    selected_positives = positives[
        positive_order[torch.arange(pair_count, device=logits.device) % positives.numel()]
    ]
    unselected = negatives[order[hard_count:]]
    easy_mean = float(logits.detach()[unselected].mean().cpu()) if unselected.numel() else 0.0
    return HardNegativeSelection(
        positive_indices=selected_positives,
        negative_indices=selected_negatives,
        hard_count=hard_count,
        random_count=random_count,
        average_positive_logit=float(logits.detach()[positives].mean().cpu()),
        average_hard_negative_logit=(
            float(logits.detach()[hard_negatives].mean().cpu()) if hard_count else 0.0
        ),
        average_easy_negative_logit=easy_mean,
    )


def pairwise_ranking_loss(
    positive_logits: torch.Tensor,
    negative_logits: torch.Tensor,
    *,
    temperature: float = 1.0,
) -> torch.Tensor:
    """Penalize positive logits that fail to exceed paired negative logits."""
    if positive_logits.shape != negative_logits.shape:
        raise ValueError("ranking logits must form aligned positive-negative pairs")
    if not 0.0 < temperature <= 10.0:
        raise ValueError("ranking temperature must be in (0, 10]")
    if positive_logits.numel() == 0:
        return positive_logits.new_zeros(())
    return F.softplus(-(positive_logits - negative_logits) / temperature).mean()


def cetra_rare_transaction_loss(
    logits: torch.Tensor,
    labels: torch.Tensor,
    structure_features: torch.Tensor,
    weights: ClassWeights,
    *,
    split: str,
    alpha_positive: float,
    alpha_negative: float,
    gamma_positive: float,
    gamma_negative: float,
    lambda_ranking: float,
    ranking_temperature: float,
    maximum_pairs: int,
    hard_fraction: float,
    seed: int,
) -> tuple[dict[str, torch.Tensor], HardNegativeSelection]:
    """Compute rarity-weighted asymmetric focal loss plus ranking preservation."""
    targets = _validate_binary_labels(labels).to(logits)
    probability = torch.sigmoid(logits)
    positive_term = (
        targets
        * alpha_positive
        * weights.positive
        * (1.0 - probability).pow(gamma_positive)
        * F.softplus(-logits)
    )
    negative_term = (
        (1.0 - targets)
        * alpha_negative
        * weights.negative
        * probability.pow(gamma_negative)
        * F.softplus(logits)
    )
    rarity_focal = (positive_term + negative_term).mean()
    selection = mine_hard_negative_pairs(
        logits,
        targets,
        structure_features,
        split=split,
        maximum_pairs=maximum_pairs,
        hard_fraction=hard_fraction,
        seed=seed,
    )
    ranking = pairwise_ranking_loss(
        logits[selection.positive_indices],
        logits[selection.negative_indices],
        temperature=ranking_temperature,
    )
    total = rarity_focal + lambda_ranking * ranking
    return {"rarity_focal": rarity_focal, "ranking": ranking, "total": total}, selection


class RareEventHead(nn.Module):
    """Small transaction head used for frozen-encoder sampling/scarcity baselines."""

    def __init__(self, dimension: int, hidden_dimension: int = 16) -> None:
        super().__init__()
        self.network = nn.Sequential(
            nn.Linear(dimension, hidden_dimension),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_dimension, 1),
        )

    def forward(self, embeddings: torch.Tensor) -> torch.Tensor:
        """Return one transaction logit per frozen fused embedding."""
        return cast(torch.Tensor, self.network(embeddings).squeeze(1))
