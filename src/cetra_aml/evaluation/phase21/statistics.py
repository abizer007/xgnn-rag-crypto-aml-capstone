"""Deterministic grouped paired bootstrap and permutation inference."""

from __future__ import annotations

from typing import Any

import numpy as np

from .contracts import Array, Predictions
from .metrics import metrics


def group_indices(groups: Array, rng: np.random.Generator) -> Array:
    """Resample whole groups with replacement, retaining every within-group row."""
    units = np.unique(groups)
    return np.concatenate(
        [np.flatnonzero(groups == unit) for unit in rng.choice(units, len(units), replace=True)]
    )


def bootstrap(
    a: Predictions,
    groups: Array,
    *,
    seed: int,
    resamples: int = 2000,
    b: Predictions | None = None,
    confidence: float = 0.95,
) -> dict[str, Any]:
    """Percentile intervals; report degenerate resamples without silent replacement."""
    if (
        groups.shape != a.labels.shape
        or len(np.unique(groups)) < 2
        or resamples < 2
        or not 0 < confidence < 1
    ):
        raise ValueError("invalid bootstrap contract")
    if b is not None:
        a.aligned(b)
    rng = np.random.default_rng(seed)
    names = ("illicit_pr_auc", "illicit_f1", "mcc")
    samples: dict[str, list[float]] = {name: [] for name in names}
    for _ in range(resamples):
        idx = group_indices(groups, rng)
        # Resampled rows legitimately repeat; assign occurrence IDs only inside replicate.
        left = metrics(Predictions(np.arange(len(idx)), a.labels[idx], a.scores[idx]))
        right = (
            metrics(Predictions(np.arange(len(idx)), b.labels[idx], b.scores[idx]))
            if b is not None
            else None
        )
        for name in names:
            if left[name] is not None and (right is None or right[name] is not None):
                samples[name].append(float(left[name] - right[name] if right else left[name]))
    alpha = (1 - confidence) / 2
    return {
        "method": "PAIRED_GROUP_PERCENTILE" if b else "GROUP_PERCENTILE",
        "seed": seed,
        "resamples": resamples,
        "confidence": confidence,
        "group_count": len(np.unique(groups)),
        "intervals": {
            name: {
                "low": float(np.quantile(v, alpha)) if v else None,
                "high": float(np.quantile(v, 1 - alpha)) if v else None,
                "valid_resamples": len(v),
                "undefined_resamples": resamples - len(v),
            }
            for name, v in samples.items()
        },
    }


def permutation(
    a: Predictions, b: Predictions, groups: Array, *, seed: int, resamples: int = 2000
) -> dict[str, Any]:
    """Two-sided groupwise paired score swaps; raw AP difference is the effect."""
    a.aligned(b)
    if groups.shape != a.labels.shape or len(np.unique(groups)) < 2 or resamples < 1:
        raise ValueError("invalid paired units")
    observed_a, observed_b = metrics(a)["illicit_pr_auc"], metrics(b)["illicit_pr_auc"]
    if observed_a is None or observed_b is None:
        raise ValueError("undefined primary statistic")
    effect = float(observed_a - observed_b)
    rng = np.random.default_rng(seed)
    units, inverse = np.unique(groups, return_inverse=True)
    extreme = 0
    for _ in range(resamples):
        mask = rng.integers(0, 2, len(units)).astype(bool)[inverse]
        x = Predictions(a.ids, a.labels, np.where(mask, a.scores, b.scores))
        y = Predictions(a.ids, a.labels, np.where(mask, b.scores, a.scores))
        delta = metrics(x)["illicit_pr_auc"] - metrics(y)["illicit_pr_auc"]
        extreme += abs(delta) >= abs(effect) - 1e-15
    return {
        "test": "PAIRED_GROUP_PERMUTATION",
        "alternative": "two-sided",
        "raw_p": (extreme + 1) / (resamples + 1),
        "effect_size_ap": effect,
        "relative_ap_difference": effect / observed_b if observed_b else None,
        "resamples": resamples,
        "seed": seed,
        "sample_count": len(a.ids),
        "paired_unit_count": len(units),
        "assumption": "model-score exchangeability within independently sampled groups",
        "interpretation": "non-significance does not establish equivalence",
    }


def holm(values: list[float]) -> list[float]:
    """Holm family-wise correction in original comparison order."""
    if any(not np.isfinite(p) or not 0 <= p <= 1 for p in values):
        raise ValueError("invalid p-value")
    order = np.argsort(values)
    adjusted = [0.0] * len(values)
    running = 0.0
    for rank, index in enumerate(order):
        running = max(running, min(1.0, (len(values) - rank) * values[index]))
        adjusted[index] = running
    return adjusted
