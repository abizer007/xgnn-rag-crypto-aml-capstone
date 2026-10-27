"""Complete metric and matched-comparison contracts for Phase 25H."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any, cast

import numpy as np
import numpy.typing as npt
from sklearn.metrics import average_precision_score, roc_auc_score

FloatArray = npt.NDArray[np.float64]
IntArray = npt.NDArray[np.int64]


def _ratio(numerator: int, denominator: int) -> float | None:
    return float(numerator / denominator) if denominator else None


def _f_score(precision: float | None, recall: float | None, beta: float) -> float | None:
    if precision is None or recall is None:
        return None
    denominator = beta * beta * precision + recall
    if denominator == 0.0:
        return None
    return float((1.0 + beta * beta) * precision * recall / denominator)


def complete_metrics(
    labels: npt.NDArray[np.integer[Any]],
    scores: npt.NDArray[np.floating[Any]],
    *,
    threshold: float,
    alert_budgets: Sequence[int] = (100, 500),
) -> dict[str, Any]:
    """Compute ranking, frozen-threshold, and alert-budget metrics without fake zeros."""
    y = np.asarray(labels, dtype=np.int64)
    probability = np.asarray(scores, dtype=np.float64)
    if y.ndim != 1 or probability.shape != y.shape or not len(y):
        raise ValueError("labels and scores must be aligned non-empty vectors")
    if np.any(~np.isin(y, [0, 1])):
        raise ValueError("metrics accept known binary labels only")
    if not np.isfinite(probability).all():
        raise ValueError("metric scores must be finite")
    if not math.isfinite(threshold):
        raise ValueError("threshold must be finite")

    predicted = probability >= threshold
    positive = y == 1
    negative = ~positive
    tp = int(np.sum(predicted & positive))
    fp = int(np.sum(predicted & negative))
    tn = int(np.sum(~predicted & negative))
    fn = int(np.sum(~predicted & positive))
    positives = int(positive.sum())
    negatives = int(negative.sum())
    precision = _ratio(tp, tp + fp)
    recall = _ratio(tp, positives)
    undefined: list[str] = []
    if positives:
        average_precision: float | None = float(average_precision_score(y, probability))
    else:
        average_precision = None
        undefined.append("average_precision:no_positive_labels")
    if positives and negatives:
        roc_auc: float | None = float(roc_auc_score(y, probability))
    else:
        roc_auc = None
        undefined.append("roc_auc:single_class_population")
    if precision is None:
        undefined.append("precision:no_predicted_positives")
    if recall is None:
        undefined.append("recall:no_positive_labels")
    f1 = _f_score(precision, recall, 1.0)
    f2 = _f_score(precision, recall, 2.0)
    if f1 is None:
        undefined.append("f1:undefined_precision_recall_combination")
    if f2 is None:
        undefined.append("f2:undefined_precision_recall_combination")

    order = np.argsort(-probability, kind="stable")
    budgets: dict[str, Any] = {}
    for requested in alert_budgets:
        if requested < 1:
            raise ValueError("alert budgets must be positive")
        effective = min(int(requested), len(y))
        selected_positives = int(y[order[:effective]].sum())
        budget_recall = _ratio(selected_positives, positives)
        if budget_recall is None:
            undefined.append(f"recall_at_{requested}:no_positive_labels")
        budgets[str(requested)] = {
            "requested_budget": int(requested),
            "effective_budget": effective,
            "selected_positives": selected_positives,
            "precision": float(selected_positives / effective),
            "recall": budget_recall,
        }

    return {
        "evaluated_rows": len(y),
        "positive_count": positives,
        "negative_count": negatives,
        "positive_prevalence": float(positives / len(y)),
        "average_precision": average_precision,
        "roc_auc": roc_auc,
        "threshold": float(threshold),
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "f2": f2,
        "confusion_matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
        "alert_budgets": budgets,
        "undefined_metrics": sorted(set(undefined)),
    }


def temporal_metrics(
    labels: npt.NDArray[np.integer[Any]],
    scores: npt.NDArray[np.floating[Any]],
    time_steps: npt.NDArray[np.integer[Any]],
    *,
    threshold: float,
    alert_budgets: Sequence[int] = (100, 500),
) -> list[dict[str, Any]]:
    """Compute one complete metric record per native step."""
    y = np.asarray(labels, dtype=np.int64)
    probability = np.asarray(scores, dtype=np.float64)
    steps = np.asarray(time_steps, dtype=np.int64)
    if steps.shape != y.shape or probability.shape != y.shape:
        raise ValueError("temporal metric vectors are not aligned")
    output: list[dict[str, Any]] = []
    for step in sorted(int(value) for value in np.unique(steps)):
        mask = steps == step
        output.append(
            {
                "native_time_step": step,
                **complete_metrics(
                    y[mask],
                    probability[mask],
                    threshold=threshold,
                    alert_budgets=alert_budgets,
                ),
            }
        )
    return output


def aggregate_run_metrics(records: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Aggregate per-run AP while preserving deterministic single-fit families."""
    families: dict[str, list[Mapping[str, Any]]] = {}
    for record in records:
        families.setdefault(str(record["model_key"]), []).append(record)
    output: dict[str, Any] = {}
    for key, family in sorted(families.items()):
        values = np.asarray(
            [
                float(cast(Mapping[str, Any], item["metrics"])["average_precision"])
                for item in family
                if cast(Mapping[str, Any], item["metrics"])["average_precision"] is not None
            ],
            dtype=np.float64,
        )
        output[key] = {
            "run_count": len(family),
            "defined_average_precision_count": len(values),
            "average_precision_mean": float(values.mean()) if len(values) else None,
            "average_precision_sample_standard_deviation": (
                float(values.std(ddof=1)) if len(values) > 1 else None
            ),
            "per_seed": {
                str(item["seed"] if item["seed"] is not None else "deterministic"): cast(
                    Mapping[str, Any], item["metrics"]
                )["average_precision"]
                for item in family
            },
        }
    return output


def paired_comparison(
    records: Sequence[Mapping[str, Any]],
    *,
    comparison_id: str,
    left_model_key: str,
    right_model_key: str,
) -> dict[str, Any]:
    """Describe an AP contrast over exactly matched random-initialization seeds."""
    left = {
        int(item["seed"]): float(cast(Mapping[str, Any], item["metrics"])["average_precision"])
        for item in records
        if item["model_key"] == left_model_key
        and item["seed"] is not None
        and cast(Mapping[str, Any], item["metrics"])["average_precision"] is not None
    }
    right = {
        int(item["seed"]): float(cast(Mapping[str, Any], item["metrics"])["average_precision"])
        for item in records
        if item["model_key"] == right_model_key
        and item["seed"] is not None
        and cast(Mapping[str, Any], item["metrics"])["average_precision"] is not None
    }
    if set(left) != set(right) or not left:
        raise ValueError(f"paired comparison {comparison_id} lacks exact matched seeds")
    seeds = sorted(left)
    differences = np.asarray([left[seed] - right[seed] for seed in seeds], dtype=np.float64)
    mean = float(differences.mean())
    if mean > 0:
        direction = "LEFT_HIGHER"
    elif mean < 0:
        direction = "RIGHT_HIGHER"
    else:
        direction = "NO_MEAN_DIFFERENCE"
    standard_error = (
        float(differences.std(ddof=1) / np.sqrt(len(differences))) if len(seeds) > 1 else None
    )
    return {
        "comparison_id": comparison_id,
        "left_model_key": left_model_key,
        "right_model_key": right_model_key,
        "matched_seeds": seeds,
        "per_seed_average_precision_difference": {
            str(seed): float(value) for seed, value in zip(seeds, differences, strict=True)
        },
        "mean_paired_difference": mean,
        "sample_standard_deviation": (
            float(differences.std(ddof=1)) if len(differences) > 1 else None
        ),
        "descriptive_standard_error": standard_error,
        "effect_direction": direction,
        "uncertainty_interpretation": (
            "Descriptive optimization-seed variability on one graph and one immutable split; "
            "not an independent-dataset confidence interval or population significance test."
        ),
    }


def disposition_for_comparison(comparison: Mapping[str, Any], *, development_direction: str) -> str:
    """Derive a conservative frozen-hypothesis status from matched evidence."""
    values = np.asarray(
        list(
            cast(Mapping[str, float], comparison["per_seed_average_precision_difference"]).values()
        ),
        dtype=np.float64,
    )
    if not len(values) or not np.isfinite(values).all():
        return "INCONCLUSIVE"
    signs = np.sign(values[np.abs(values) > 1e-12])
    if not len(signs):
        return "NOT_SUPPORTED"
    if np.any(signs != signs[0]):
        return "PARTIALLY_SUPPORTED"
    observed = "POSITIVE" if float(values.mean()) > 0 else "NEGATIVE"
    if observed != development_direction:
        return "DIRECTION_REVERSED"
    return "SUPPORTED_IN_RETROSPECTIVE_ASSESSMENT"


def temporal_ranking_disposition(records: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Derive H4 from whether model-family AP rankings change across time steps."""
    by_family_step: dict[str, dict[int, list[float]]] = {}
    for record in records:
        family = str(record["model_key"])
        for row in cast(Sequence[Mapping[str, Any]], record["temporal_metrics"]):
            value = row["average_precision"]
            if value is not None:
                by_family_step.setdefault(family, {}).setdefault(
                    int(row["native_time_step"]), []
                ).append(float(value))
    steps = sorted(
        set.intersection(*(set(values) for values in by_family_step.values()))
        if by_family_step
        else set()
    )
    rankings: dict[str, list[str]] = {}
    for step in steps:
        ranking = sorted(
            by_family_step,
            key=lambda family: float(np.mean(by_family_step[family][step])),
            reverse=True,
        )
        rankings[str(step)] = ranking
    unique = {tuple(value) for value in rankings.values()}
    if len(rankings) < 2:
        status = "INCONCLUSIVE"
    elif len(unique) > 1:
        status = "SUPPORTED_IN_RETROSPECTIVE_ASSESSMENT"
    else:
        status = "NOT_SUPPORTED"
    return {
        "status": status,
        "eligible_steps": steps,
        "family_rankings_by_step": rankings,
        "interpretation": (
            "Descriptive per-step ranking variation; step 43 is an inspection boundary, not a "
            "proven causal intervention."
        ),
    }
