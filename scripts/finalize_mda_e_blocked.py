"""Finalize MDA-E through its preregistered compute-blocked exit path."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from statistics import median
from typing import Any, cast

import yaml

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cetra_aml.data.local import atomic_write_text  # noqa: E402


def _json(path: str) -> dict[str, Any]:
    return cast(dict[str, Any], json.loads((ROOT / path).read_text(encoding="utf-8")))


def _yaml(path: str) -> dict[str, Any]:
    return cast(dict[str, Any], yaml.safe_load((ROOT / path).read_text(encoding="utf-8")))


def _write_json(path: str, value: object) -> None:
    atomic_write_text(ROOT / path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def _write_yaml(path: str, value: object) -> None:
    atomic_write_text(ROOT / path, yaml.safe_dump(value, sort_keys=False, width=110))


def main() -> int:
    """Record partial development evidence without reading the reserved test partition."""
    firewall = _yaml("evaluation_registry/mda_e_firewall.yaml")
    if firewall["test_accessed_before_freeze"] or firewall["canonical_test_evaluations"]:
        raise ValueError("compute-blocked closure requires a pristine MDA-E test firewall")
    if any(method.get("test_accessed", False) for method in firewall["methods"]):
        raise ValueError("compute-blocked closure cannot contain a test-accessing method")

    progress = _yaml("evaluation_registry/mda_e_development_progress.yaml")
    if progress["test_accessed"] is not False:
        raise ValueError("development progress unexpectedly accessed test data")
    trials = progress["trials"]
    required = {
        ("feature_only", "none", 42),
        ("node_only", "real", 42),
        ("node_edge", "real", 42),
        ("node_edge", "real", 123),
        ("node_edge", "real", 3407),
    }
    present = {
        (str(row["role"]), str(row.get("control", "none")), int(row["seed"])) for row in trials
    }
    if not required <= present:
        raise ValueError("required durable MDA-E validation trials are incomplete")

    evidence_results = []
    for row in trials:
        role = str(row["role"])
        control = str(row.get("control", "none"))
        seed = int(row["seed"])
        evidence_results.append(
            {
                "configuration_id": f"mda-e-development-{role}-{control}-seed-{seed}",
                "role": role,
                "control": control,
                "seed": seed,
                "partition": "validation",
                "metrics": row["validation_metrics"],
                "training_seconds": row["training_seconds"],
                "test_accessed": False,
            }
        )
    evidence = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_E",
        "status": "BLOCKED_COMPUTE",
        "results": evidence_results,
        "test_accessed": False,
        "canonical_test_evaluation_count": 0,
        "blocker": (
            "The full-data no-edge and shuffled-topology controls require additional multi-hour "
            "GPU execution. Execution was interrupted before those controls completed, so the "
            "frozen exactly-once canonical test was not opened."
        ),
        "limitations": [
            "Validation-only results cannot establish the preregistered graph-utility decision.",
            "Native feature semantics are anonymized and remain SEMANTICS_UNVERIFIED.",
            "Dataset terms remain PENDING_VERIFICATION in the repository dataset card.",
        ],
    }
    _write_json("evaluation_registry/mda_e_evidence.json", evidence)

    feature = next(row for row in trials if row["role"] == "feature_only")
    node_only = next(row for row in trials if row["role"] == "node_only")
    real_trials = [
        row for row in trials if row["role"] == "node_edge" and row.get("control") == "real"
    ]
    feature_pr = float(feature["validation_metrics"]["illicit_pr_auc"])
    node_pr = float(node_only["validation_metrics"]["illicit_pr_auc"])
    real_by_seed = {
        str(row["seed"]): float(row["validation_metrics"]["illicit_pr_auc"]) for row in real_trials
    }
    utility = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_E",
        "status": "BLOCKED_COMPUTE",
        "decision": "E-PATH-4_DATA_OR_COMPUTE_BLOCKED",
        "decision_display": "E-PATH-4 — DATA_OR_COMPUTE_BLOCKED",
        "decision_rule": {
            "path": "configs/models/mda_e/canonical.yaml#decision_rule",
            "frozen_before_test": True,
        },
        "comparisons": {
            "validation_only": {
                "feature_only_seed_42_pr_auc": feature_pr,
                "node_only_real_seed_42_pr_auc": node_pr,
                "node_edge_real_pr_auc_by_seed": real_by_seed,
                "node_edge_real_median_pr_auc": median(real_by_seed.values()),
                "node_edge_minus_feature_only_seed_42": real_by_seed["42"] - feature_pr,
                "node_edge_minus_node_only_seed_42": real_by_seed["42"] - node_pr,
            },
            "unavailable": [
                "node_edge_no_edge_all_preregistered_seeds",
                "node_edge_shuffled_all_preregistered_seeds",
                "all_reserved_canonical_test_metrics",
            ],
        },
        "answers": {
            "native_attributes_helped": "INCONCLUSIVE_WITHOUT_CANONICAL_TEST",
            "real_beat_feature_only_materially": "INCONCLUSIVE_WITHOUT_CANONICAL_TEST",
            "real_beat_no_edge_materially": "UNAVAILABLE_CONTROL_NOT_COMPLETED",
            "real_beat_shuffled_materially": "UNAVAILABLE_CONTROL_NOT_COMPLETED",
            "edge_attributes_helped_materially": "INCONCLUSIVE_WITHOUT_CANONICAL_TEST",
            "graph_gate_passed": False,
        },
        "phase_9b_eligible": False,
    }
    _write_json("evaluation_registry/mda_e_graph_utility.json", utility)

    hypotheses = _yaml("evaluation_registry/mda_e_hypotheses.yaml")
    for identifier in ("HME.1", "HME.2", "HME.3", "HME.4", "HME.5"):
        hypotheses["hypotheses"][identifier]["status"] = "BLOCKED_COMPUTE"
    hypotheses["hypotheses"]["HME.6"]["status"] = "SUPPORTED_SINGLE_SEED"
    _write_yaml("evaluation_registry/mda_e_hypotheses.yaml", hypotheses)

    index = _json("evaluation_registry/mda_e_index_manifest.json")
    feature_registry = _yaml("evaluation_registry/mda_e_elliptic2_feature_registry.yaml")
    for row, missing in zip(
        feature_registry["node_fields"], index["selected_node_missing_counts"], strict=True
    ):
        row["missing_state"] = f"SELECTED_ONE_HOP_COUNT_{missing}"
    for row, missing in zip(
        feature_registry["edge_fields"], index["selected_edge_missing_counts"], strict=True
    ):
        row["missing_state"] = f"SELECTED_ONE_HOP_COUNT_{missing}"
    _write_yaml("evaluation_registry/mda_e_elliptic2_feature_registry.yaml", feature_registry)

    artifacts = _yaml("evaluation_registry/mda_e_artifact_registry.yaml")
    status_by_name = {
        "firewall": "COMPLETE_PRISTINE",
        "development_trials": "NOT_PRODUCED_COMPUTE_BLOCKED",
        "development_progress": "PARTIAL_VALIDATION_ONLY",
        "frozen_configs": "NOT_PRODUCED_COMPUTE_BLOCKED",
        "evidence": "BLOCKED_COMPUTE",
        "preprocessing": "COMPLETE_TRAIN_ONLY",
        "graph_utility": "COMPLETE_BLOCKED_DECISION",
        "report": "COMPLETE_BLOCKED_HANDOFF",
    }
    for name, status in status_by_name.items():
        artifacts["artifacts"][name]["status"] = status
    _write_yaml("evaluation_registry/mda_e_artifact_registry.yaml", artifacts)

    rows = []
    for row in trials:
        metrics = row["validation_metrics"]
        rows.append(
            f"| {row['role']} | {row.get('control', 'none')} | {row['seed']} | "
            f"{metrics['illicit_pr_auc']:.6f} | {metrics['roc_auc']:.6f} | "
            f"{metrics['illicit_f1']:.6f} | {row['training_seconds']:.1f} |"
        )
    report = f"""# MDA-E Report — Elliptic2 Native Feature Activation

**Status:** `BLOCKED_COMPUTE`
**Decision:** `E-PATH-4 — DATA_OR_COMPUTE_BLOCKED`
**Phase 9B:** remains evidence-gated and was not started

## Outcome

The native-feature and bounded-context data path is implemented and verified on the full registered
Elliptic2 sources. Development execution produced the feature-only result, the node-only result,
and the real node+edge result for all three preregistered seeds. The required no-edge and
shuffled-topology controls did not finish. Therefore no configuration was frozen, the reserved test
partition was never opened, and graph utility is not claimed.

## Validation-only evidence

| Role | Control | Seed | PR-AUC | ROC-AUC | F1 | Training seconds |
|---|---|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

These values are development evidence only. They must not be described as canonical test results.
At seed 42, node+edge minus feature-only validation PR-AUC is
`{real_by_seed["42"] - feature_pr:.6f}`, and node+edge minus node-only is
`{real_by_seed["42"] - node_pr:.6f}`. The median real node+edge validation PR-AUC across seeds is
`{median(real_by_seed.values()):.6f}`. Without the matched no-edge and shuffled controls, these
deltas cannot establish topology utility.

## Canonical test and firewall

- Test accessed: **false**
- Canonical test evaluations: **0**
- Frozen configurations: **none**
- Feature-only test metrics: **UNAVAILABLE**
- Real graph test metrics: **UNAVAILABLE**
- No-edge test metrics: **UNAVAILABLE**
- Shuffled-topology test metrics: **UNAVAILABLE**

## Native data and graph context

The streaming audit confirmed 49,299,864 background-node rows with 43 native fields and
196,215,606 background-edge rows with 95 native fields. Identifiers and `ccLabel` are excluded from
model inputs. The deterministic disk-backed one-hop view covers 121,810 source-defined component
prediction units, with at most 16 added nodes and 64 incident edges per component. Cache labels are
absent, endpoint integrity checks passed, and preprocessing was fit on training data only.

## Limitations and gate

Native field meanings remain `SEMANTICS_UNVERIFIED`, dataset terms remain
`PENDING_VERIFICATION`, portable peak RSS was not formally instrumented, and the complete control
matrix is unavailable. HME.1-HME.5 are therefore `BLOCKED_COMPUTE`; HME.6 is
`SUPPORTED_SINGLE_SEED` based on the completed index and context builds. This checkpoint authorizes
no graph explainer, Phase 10 work, calibrated deployment claim, retrieval system, report generator,
or dashboard.
"""
    atomic_write_text(ROOT / "docs/mda_e_report.md", report)
    print("MDA-E compute-blocked handoff finalized without test access")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
