"""Immutable protocol, exact matching and result integrity for Phase22."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from cetra_aml.evaluation.phase21.contracts import (
    ROOT,
    Predictions,
    check_binding,
    digest,
    read,
)

SEEDS = [13, 29, 42, 71, 101]
TASKS = [f"P{i}" for i in range(169, 186)]
STATES = [
    "READY_CANONICAL_ABLATION",
    "READY_HISTORICAL_REPLAY_ONLY",
    "READY_FRAMEWORK_ONLY",
    "PARTIAL_COMPONENT_COVERAGE",
    "DEPENDENCY_BLOCKED",
    "NOT_EVALUABLE_COMPONENT_ABSENT",
    "NOT_APPLICABLE",
]


def protocol(root: Path = ROOT, *, local: bool = True) -> dict[str, Any]:
    """Verify preregistration and public bindings; optionally verify private inputs."""
    p: dict[str, Any] = read(root / "evaluation_registry/phase22_protocol.yaml")
    if digest({k: v for k, v in p.items() if k != "fingerprint"}) != p["fingerprint"]:
        raise ValueError("PHASE22_PROTOCOL_CHANGED_AMENDMENT_REQUIRED")
    if p["seeds"] != SEEDS or p["tasks"] != TASKS:
        raise ValueError("PHASE22_TASK_OR_SEED_MISMATCH")
    for b in p["bindings"]:
        check_binding(b, root)
    if local:
        for b in p["local_bindings"]:
            check_binding(b, root)
    return p


def match(a: dict[str, Any], b: dict[str, Any], comparison: dict[str, Any]) -> str:
    """Reject mismatched units, seeds, splits, features or undeclared config changes."""
    for key in (
        "dataset",
        "split",
        "split_fingerprint",
        "feature_fingerprint",
        "seed",
        "target_unit",
        "dataset_fingerprint",
    ):
        if a[key] != b[key]:
            raise ValueError("MATCHING_FAILURE:" + key)
    ca, cb = dict(a["configuration"]), dict(b["configuration"])
    # CPU seed42 reuse is disclosed; runtime device is not a scientific component.
    ca.pop("device", None)
    cb.pop("device", None)
    differences = {k for k in ca.keys() | cb.keys() if ca.get(k) != cb.get(k)}
    expected = set(comparison["changed_keys"])
    if differences != expected:
        raise ValueError(f"ONE_FACTOR_FAILURE:{sorted(differences)} != {sorted(expected)}")
    for key in expected:
        ca.pop(key, None)
    return digest(ca)


def paired_delta(a: Predictions, b: Predictions) -> dict[str, Any]:
    """Use Phase21 metrics exactly, retaining undefined values and collapsed runs."""
    from cetra_aml.evaluation.phase21.metrics import metrics

    a.aligned(b)
    ma, mb = metrics(a), metrics(b)
    return {
        k: None if ma[k] is None or mb[k] is None else mb[k] - ma[k]
        for k in (
            "illicit_pr_auc",
            "roc_auc",
            "illicit_f1",
            "mcc",
            "brier",
            "ece_10_equal_width",
            "predicted_positive_count",
        )
    }
