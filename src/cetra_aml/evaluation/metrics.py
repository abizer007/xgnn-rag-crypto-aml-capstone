"""Registered binary metrics for imbalanced Phase 4 evaluation."""

from __future__ import annotations

from typing import Any

import numpy as np
from numpy.typing import NDArray
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    fbeta_score,
    matthews_corrcoef,
    precision_score,
    recall_score,
    roc_auc_score,
)


def evaluate_binary(
    labels: NDArray[np.int64],
    scores: NDArray[np.float64],
    *,
    threshold: float,
    score_kind: str,
    inference_seconds: float,
) -> dict[str, Any]:
    """Evaluate both ranking and fixed-threshold metrics without calibration claims."""
    if set(np.unique(labels).tolist()) != {0, 1}:
        raise ValueError("binary supervised evaluation requires both classes")
    if len(labels) != len(scores) or not np.all(np.isfinite(scores)):
        raise ValueError("scores must be finite and aligned with labels")
    predictions = (scores >= threshold).astype(np.int64)
    tn, fp, fn, tp = confusion_matrix(labels, predictions, labels=[0, 1]).ravel()
    specificity = float(tn / (tn + fp)) if tn + fp else None
    false_positive_rate = float(fp / (fp + tn)) if fp + tn else None
    false_negative_rate = float(fn / (fn + tp)) if fn + tp else None
    return {
        "primary_metric": "illicit_pr_auc",
        "illicit_pr_auc": float(average_precision_score(labels, scores)),
        "roc_auc": float(roc_auc_score(labels, scores)),
        "precision": float(precision_score(labels, predictions, zero_division=0)),
        "recall": float(recall_score(labels, predictions, zero_division=0)),
        "illicit_f1": float(f1_score(labels, predictions, zero_division=0)),
        "f2": float(fbeta_score(labels, predictions, beta=2, zero_division=0)),
        "balanced_accuracy": float(balanced_accuracy_score(labels, predictions)),
        "mcc": float(matthews_corrcoef(labels, predictions)),
        "accuracy": float(accuracy_score(labels, predictions)),
        "specificity": specificity,
        "false_positive_rate": false_positive_rate,
        "false_negative_rate": false_negative_rate,
        "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
        "support_by_class": {"negative": int((labels == 0).sum()), "positive": int(labels.sum())},
        "total_predictions": len(labels),
        "positive_prediction_count": int(predictions.sum()),
        "negative_prediction_count": int(len(predictions) - predictions.sum()),
        "threshold": threshold,
        "threshold_policy": "fixed_default_no_test_optimization",
        "score_kind": score_kind,
        "score_summary": {
            "minimum": float(scores.min()),
            "maximum": float(scores.max()),
            "mean": float(scores.mean()),
            "standard_deviation": float(scores.std()),
            "quantiles": {
                "q01": float(np.quantile(scores, 0.01)),
                "q50": float(np.quantile(scores, 0.50)),
                "q99": float(np.quantile(scores, 0.99)),
            },
        },
        "inference_runtime_seconds": inference_seconds,
    }
