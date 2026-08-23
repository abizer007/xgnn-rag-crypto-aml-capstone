"""Feature-anchored, bounded graph-utility residual fusion for MDA-C."""

from __future__ import annotations

from dataclasses import dataclass
from typing import cast

import torch
from torch import nn
from torch.nn import functional as F


@dataclass(frozen=True, slots=True)
class GuardOutput:
    """Branch-separated CETRA-GUARD output for later auditing and explanation."""

    feature_logit: torch.Tensor
    temporal_logit: torch.Tensor
    reliability: torch.Tensor
    gate: torch.Tensor
    correction: torch.Tensor
    final_logit: torch.Tensor


@dataclass(frozen=True, slots=True)
class GuardLoss:
    """Named MDA-C objective components."""

    total: torch.Tensor
    guard_bce: torch.Tensor
    feature_bce: torch.Tensor
    no_harm: torch.Tensor
    correction_regularizer: torch.Tensor


def binary_entropy(probability: torch.Tensor) -> torch.Tensor:
    """Return stable Bernoulli entropy without calibration interpretation."""
    value = probability.clamp(1e-6, 1.0 - 1e-6)
    return cast(torch.Tensor, -(value * value.log() + (1.0 - value) * (1.0 - value).log()))


def build_reliability_vector(
    feature_logit: torch.Tensor,
    temporal_logit: torch.Tensor,
    graph_support: torch.Tensor,
    feature_drift: torch.Tensor,
    structural_drift: torch.Tensor,
    native_time: torch.Tensor,
) -> torch.Tensor:
    """Build the label-free, online-safe gate vector in a fixed semantic order."""
    if feature_logit.shape != temporal_logit.shape or feature_logit.ndim != 1:
        raise ValueError("expert logits must be aligned one-dimensional tensors")
    count = len(feature_logit)
    if graph_support.ndim != 2 or graph_support.shape[0] != count:
        raise ValueError("graph support must align with expert logits")
    for name, values in (
        ("feature drift", feature_drift),
        ("structural drift", structural_drift),
        ("native time", native_time),
    ):
        if values.shape != feature_logit.shape:
            raise ValueError(f"{name} must align with expert logits")
    feature_probability = torch.sigmoid(feature_logit)
    temporal_probability = torch.sigmoid(temporal_logit)
    values = torch.column_stack(
        (
            feature_probability,
            temporal_probability,
            binary_entropy(feature_probability),
            binary_entropy(temporal_probability),
            torch.abs(feature_probability - temporal_probability),
            torch.tanh(temporal_logit - feature_logit),
            graph_support,
            feature_drift.unsqueeze(1),
            structural_drift.unsqueeze(1),
            native_time.unsqueeze(1),
        )
    )
    if not torch.isfinite(values).all():
        raise ValueError("reliability inputs must be finite")
    return values


class GraphUtilityGate(nn.Module):
    """Small graph-correction utility gate; its output is not a fraud probability."""

    def __init__(self, reliability_dim: int, hidden_dim: int) -> None:
        super().__init__()
        if reliability_dim < 1 or hidden_dim < 1:
            raise ValueError("gate dimensions must be positive")
        self.reliability_dim = reliability_dim
        self.network = nn.Sequential(
            nn.Linear(reliability_dim, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, 1),
        )

    def forward(self, reliability: torch.Tensor) -> torch.Tensor:
        """Return one bounded utility value per transaction."""
        if reliability.ndim != 2 or reliability.shape[1] != self.reliability_dim:
            raise ValueError("gate received an incompatible reliability vector")
        return torch.sigmoid(self.network(reliability).squeeze(1))


class CETRAGuard(nn.Module):
    """Apply graph evidence only as a bounded residual to an external feature expert."""

    def __init__(self, reliability_dim: int, hidden_dim: int, correction_bound: float) -> None:
        super().__init__()
        if correction_bound <= 0:
            raise ValueError("correction bound must be positive")
        self.correction_bound = float(correction_bound)
        self.gate = GraphUtilityGate(reliability_dim, hidden_dim)

    def forward(
        self,
        feature_logit: torch.Tensor,
        temporal_logit: torch.Tensor,
        reliability: torch.Tensor,
        *,
        graph_available: bool = True,
    ) -> GuardOutput:
        """Return branch evidence and an exact feature fallback when graph is unavailable."""
        if feature_logit.shape != temporal_logit.shape or feature_logit.ndim != 1:
            raise ValueError("expert logits must be aligned one-dimensional tensors")
        if reliability.shape[0] != len(feature_logit):
            raise ValueError("reliability rows must align with expert logits")
        raw_correction = self.correction_bound * torch.tanh(temporal_logit - feature_logit)
        if graph_available:
            gate = self.gate(reliability)
            correction = gate * raw_correction
        else:
            gate = torch.zeros_like(feature_logit)
            correction = torch.zeros_like(feature_logit)
        final_logit = feature_logit + correction
        return GuardOutput(
            feature_logit,
            temporal_logit,
            reliability,
            gate,
            correction,
            final_logit,
        )

    def parameter_count(self) -> int:
        """Return the deliberately small trainable gate parameter count."""
        return sum(parameter.numel() for parameter in self.parameters() if parameter.requires_grad)


def guard_loss(
    output: GuardOutput,
    labels: torch.Tensor,
    *,
    no_harm_margin: float,
    no_harm_weight: float,
    correction_weight: float,
) -> GuardLoss:
    """Compute sample-wise BCE no-harm anchoring plus a mild correction penalty."""
    if labels.shape != output.final_logit.shape:
        raise ValueError("labels must align with GUARD logits")
    guard_sample = F.binary_cross_entropy_with_logits(output.final_logit, labels, reduction="none")
    feature_sample = F.binary_cross_entropy_with_logits(
        output.feature_logit, labels, reduction="none"
    )
    no_harm = torch.relu(guard_sample - feature_sample - no_harm_margin).mean()
    correction = output.correction.abs().mean()
    guard_bce = guard_sample.mean()
    feature_bce = feature_sample.mean()
    total = guard_bce + no_harm_weight * no_harm + correction_weight * correction
    return GuardLoss(total, guard_bce, feature_bce, no_harm, correction)
