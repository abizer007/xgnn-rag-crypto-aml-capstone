"""Explicit binary metrics with undefined cases preserved."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score

from .contracts import Predictions


def metrics(p: Predictions, threshold: float = 0.5) -> dict[str, Any]:
    """Compute AP, minority decisions and probability quality at a frozen threshold."""
    if not 0 <= threshold <= 1 or not math.isfinite(threshold):
        raise ValueError("invalid frozen threshold")
    y, s = p.labels, p.scores
    z = s >= threshold
    tp, fp = int(np.sum(z & (y == 1))), int(np.sum(z & (y == 0)))
    fn, tn = int(np.sum(~z & (y == 1))), int(np.sum(~z & (y == 0)))
    denominator = (tp + fp) * (tp + fn) * (tn + fp) * (tn + fn)
    ece = 0.0
    bins = np.minimum((s * 10).astype(int), 9)
    for k in range(10):
        mask = bins == k
        if mask.any():
            ece += float(mask.mean() * abs(s[mask].mean() - y[mask].mean()))
    return {
        "illicit_pr_auc": float(average_precision_score(y, s)) if tp + fn else None,
        "roc_auc": float(roc_auc_score(y, s)) if len(np.unique(y)) == 2 else None,
        "precision": tp / (tp + fp) if tp + fp else None,
        "recall": tp / (tp + fn) if tp + fn else None,
        "illicit_f1": 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None,
        "mcc": (tp * tn - fp * fn) / math.sqrt(denominator) if denominator else None,
        "brier": float(np.mean((s - y) ** 2)),
        "ece_10_equal_width": ece,
        "predicted_positive_count": tp + fp,
        "actual_positive_count": tp + fn,
        "prevalence": float(y.mean()),
        "sample_count": len(y),
        "threshold": threshold,
        "confusion_matrix": {"tp": tp, "fp": fp, "tn": tn, "fn": fn},
        "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO",
    }
