"""Read-only AP parity and exact parent binding checks, without scientific fitting."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np

from .contracts import read, safe_path, sha


def average_precision(labels: Any, scores: Any) -> float | None:
    """Recompute grouped-score average precision solely for frozen audit parity."""
    y, p = np.asarray(labels), np.asarray(scores)
    if (
        y.ndim != 1
        or y.shape != p.shape
        or not np.isin(y, [0, 1]).all()
        or not np.isfinite(p).all()
    ):
        raise ValueError("Invalid frozen prediction arrays")
    positives = int(y.sum())
    if not positives:
        return None
    order = np.argsort(-p, kind="stable")
    sorted_y, sorted_p = y[order], p[order]
    ends = np.r_[np.flatnonzero(np.diff(sorted_p)), len(y) - 1]
    tp = np.cumsum(sorted_y)[ends]
    precision = tp / (ends + 1)
    return float(np.sum(np.diff(np.r_[0, tp]) * precision) / positives)


def audit(root: Path) -> dict[str, Any]:
    """Check saved prediction hashes and recompute AP without importing model code."""
    records = read(root, "evaluation_registry/phase21_predictive_results.json")["results"]
    for phase in (21, 22):
        for study in read(root, f"evaluation_registry/phase{phase}_seed_results.json")["studies"]:
            records += study["per_seed"]
    checked = []
    critical = []
    missing = []
    seen = set()
    for row in records:
        binding = row["prediction"]
        path = binding["path"]
        if path in seen:
            continue
        seen.add(path)
        target = safe_path(root, path)
        if not target.is_file():
            missing.append(path)
            continue
        if sha(target) != binding["sha256"]:
            critical.append(f"prediction hash mismatch: {path}")
            continue
        with np.load(target, allow_pickle=False) as arrays:
            if "label" in arrays.files:
                ap = average_precision(arrays["label"], arrays["probability"])
            elif "test_label" in arrays.files:
                ap = average_precision(arrays["test_label"], arrays["test_score"])
            elif row["dataset"] == "amlsim" and "test_tx_id" in arrays.files:
                with np.load(
                    root / "data/prepared/amlsim/transactions.npz", allow_pickle=False
                ) as parent:
                    ids, labels = parent["tx_id"], parent["fraud"]
                    order = np.argsort(ids)
                    indices = np.searchsorted(ids[order], arrays["test_tx_id"])
                    if not np.array_equal(ids[order][indices], arrays["test_tx_id"]):
                        raise ValueError("Prediction target IDs unresolved")
                    ap = average_precision(labels[order][indices], arrays["test_score"])
            else:
                missing.append(path + ": labels unavailable")
                continue
        expected = row["metrics"]["illicit_pr_auc"]
        difference = None if ap is None or expected is None else abs(ap - expected)
        if (ap is None) != (expected is None) or (difference is not None and difference > 1e-12):
            critical.append(f"AP audit parity failed: {path}")
        checked.append(
            {
                "path": path,
                "sha256": binding["sha256"],
                "dataset": row["dataset"],
                "split": row["split"],
                "model": row["model"],
                "seed": row.get("seed"),
                "registered_ap": expected,
                "audit_ap": ap,
                "absolute_difference": difference,
            }
        )
    return {
        "schema_version": "1.0.0",
        "purpose": "READ_ONLY_AUDIT_PARITY_NOT_NEW_EXPERIMENT",
        "records": checked,
        "verified_predictions": len(checked),
        "missing": missing,
        "critical_findings": critical,
    }
