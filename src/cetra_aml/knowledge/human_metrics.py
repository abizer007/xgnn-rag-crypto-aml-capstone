"""Offline retrieval metric and agreement primitives; no automatic relevance labels."""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

import numpy as np

from cetra_aml.knowledge.provenance import require


def dcg(grades: Sequence[int]) -> float:
    """Compute exponential gain with one-based logarithmic position discount."""
    require(all(type(g) is int and 0 <= g <= 3 for g in grades), "invalid final grade")
    return float(sum((2**g - 1) / math.log2(i + 2) for i, g in enumerate(grades)))


def metrics(ranking: list[str], qrels: dict[str, int]) -> dict[str, Any]:
    """Compute preregistered top-5 metrics, rejecting missing or duplicate results."""
    require(len(ranking) == len(set(ranking)), "duplicate ranked ID")
    require(all(cid in qrels for cid in ranking[:5]), "missing top5 judgments")
    require(all(type(g) is int and 0 <= g <= 3 for g in qrels.values()), "invalid qrels")
    relevant = sum(g >= 2 for g in qrels.values())
    out: dict[str, Any] = {
        "pooled_recall_state": "OK" if relevant else "NO_RELEVANT_POOLED_ITEM",
        "no_positive_gain": not any(qrels.values()),
    }
    for k in (1, 3, 5):
        grades = [qrels[c] for c in ranking[:k]]
        found = sum(g >= 2 for g in grades)
        ideal = dcg(sorted(qrels.values(), reverse=True)[:k])
        out.update(
            {
                f"Precision@{k}": found / k,
                f"POOLED_RECALL@{k}": found / relevant if relevant else None,
                f"nDCG@{k}": dcg(grades) / ideal if ideal else 0.0,
            }
        )
    out["MRR@5"] = next((1 / i for i, cid in enumerate(ranking[:5], 1) if qrels[cid] >= 2), 0.0)
    out["judged_coverage"] = {
        str(k): sum(c in qrels for c in ranking[:k]) / len(ranking[:k]) if ranking[:k] else None
        for k in (1, 3, 5, 10, 20)
    }
    return out


def agreement(a: list[int | str], b: list[int | str]) -> dict[str, Any]:
    """Ordinal alpha uses pooled marginal distances; X is excluded and counted."""
    require(len(a) == len(b) and bool(a), "unpaired empty agreement")
    require(all((type(g) is int and g in range(4)) or g == "X" for g in a + b), "invalid raw grade")
    pairs = [(int(x), int(y)) for x, y in zip(a, b, strict=True) if x != "X" and y != "X"]
    confusion = np.zeros((4, 4), dtype=np.int64)
    for x, y in pairs:
        confusion[x, y] += 1
    n = len(pairs)
    marginal = confusion.sum(axis=0) + confusion.sum(axis=1)
    distance = np.zeros((4, 4), dtype=float)
    quadratic = np.zeros((4, 4), dtype=float)
    for i in range(4):
        for j in range(4):
            lo, hi = sorted((i, j))
            distance[i, j] = (
                (sum(marginal[lo : hi + 1]) - (marginal[lo] + marginal[hi]) / 2) ** 2
                if i != j
                else 0
            )
            quadratic[i, j] = (i - j) ** 2 / 9
    observed = float((confusion * distance).sum() / n) if n else 0
    total = 2 * n
    expected = (
        float((np.outer(marginal, marginal) * distance).sum() / (total * (total - 1)))
        if total > 1
        else 0
    )
    k_observed = float((confusion * quadratic).sum() / n) if n else 0
    k_expected = (
        float((np.outer(confusion.sum(axis=1), confusion.sum(axis=0)) * quadratic).sum() / n**2)
        if n
        else 0
    )
    return {
        "pair_count": len(a),
        "valid_pairs": n,
        "X_pairs": len(a) - n,
        "confusion_matrix": confusion.tolist(),
        "exact": sum(x == y for x, y in pairs) / n if n else None,
        "binary": sum((x >= 2) == (y >= 2) for x, y in pairs) / n if n else None,
        "ordinal_alpha": 1 - observed / expected if expected else None,
        "quadratic_kappa": 1 - k_observed / k_expected if k_expected else None,
        "undefined_policy": "null when no variation or no valid pairs",
    }
