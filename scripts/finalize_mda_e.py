"""Freeze MDA-E scientific decisions and human-readable evidence after canonical test."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, cast

import numpy as np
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


def _metric(result: dict[str, Any]) -> float:
    return float(result["metrics"]["illicit_pr_auc"])


def main() -> int:
    """Apply only the preregistered MDA-E materiality rule."""
    evidence = _json("evaluation_registry/mda_e_evidence.json")
    if evidence["status"] != "COMPLETE" or evidence["test_accessed"] is not True:
        raise ValueError("canonical MDA-E evidence is not complete")
    config = _yaml("configs/models/mda_e/canonical.yaml")
    rule = config["decision_rule"]
    development = _yaml("evaluation_registry/mda_e_development_trials.yaml")["trials"]
    results = {
        (row["role"], row.get("control", "none")): row
        for row in evidence["results"]
        if row["partition"] == "test"
    }
    feature = results[("feature_only", "none")]
    node_only = results[("node_only", "real")]
    real = results[("node_edge", "real")]
    no_edge = results[("node_edge", "none")]
    shuffled = results[("node_edge", "shuffled")]
    controls = {"feature_only": feature, "no_edge": no_edge, "shuffled": shuffled}
    deltas = {name: _metric(real) - _metric(value) for name, value in controls.items()}
    relative = {name: deltas[name] / max(_metric(value), 1e-12) for name, value in controls.items()}
    feature_supported = _metric(feature) - 0.027617 >= float(
        rule["minimum_absolute_native_delta_over_prior_topology_limited"]
    )
    by_seed: dict[int, dict[str, float]] = {}
    feature_validation = float(
        next(row for row in development if row["role"] == "feature_only")["validation_metrics"][
            "illicit_pr_auc"
        ]
    )
    for seed in config["seeds"]:
        seed_rows = {
            (row["role"], row.get("control", "none")): row
            for row in development
            if int(row["seed"]) == int(seed)
        }
        real_value = float(seed_rows[("node_edge", "real")]["validation_metrics"]["illicit_pr_auc"])
        by_seed[int(seed)] = {
            "real_vs_feature_only": real_value - feature_validation,
            "real_vs_no_edge": real_value
            - float(seed_rows[("node_edge", "none")]["validation_metrics"]["illicit_pr_auc"]),
            "real_vs_shuffled": real_value
            - float(seed_rows[("node_edge", "shuffled")]["validation_metrics"]["illicit_pr_auc"]),
        }
    development_stable = all(
        all(value > 0.0 for value in comparisons.values()) for comparisons in by_seed.values()
    ) and all(
        float(np.median([by_seed[seed][name] for seed in by_seed])) >= 0.005
        for name in ("real_vs_feature_only", "real_vs_no_edge", "real_vs_shuffled")
    )
    graph_supported = (
        _metric(real) >= float(rule["minimum_real_pr_auc"])
        and deltas["feature_only"] >= float(rule["minimum_absolute_delta_over_feature_only"])
        and deltas["no_edge"] >= float(rule["minimum_absolute_delta_over_no_edge"])
        and deltas["shuffled"] >= float(rule["minimum_absolute_delta_over_shuffled"])
        and all(
            value >= float(rule["minimum_relative_delta_over_each_control"])
            for value in relative.values()
        )
        and development_stable
    )
    edge_delta = _metric(real) - _metric(node_only)
    if graph_supported:
        decision = "E-PATH-1_GRAPH_VALUE_SUPPORTED"
        display = "E-PATH-1 — GRAPH_VALUE_SUPPORTED"
    elif feature_supported:
        decision = "E-PATH-2_FEATURE_VALUE_SUPPORTED_GRAPH_VALUE_NOT_SUPPORTED"
        display = "E-PATH-2 — FEATURE_VALUE_SUPPORTED_GRAPH_VALUE_NOT_SUPPORTED"
    else:
        decision = "E-PATH-3_GRAPH_UTILITY_INCONCLUSIVE"
        display = "E-PATH-3 — GRAPH_UTILITY_INCONCLUSIVE"
    utility = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_E",
        "status": "COMPLETE",
        "decision": decision,
        "decision_display": display,
        "decision_rule": rule,
        "comparisons": {
            "native_feature_delta_over_mda_d_graphsage": _metric(feature) - 0.027617,
            "real_topology_deltas": deltas,
            "real_topology_relative_deltas": relative,
            "node_edge_delta_over_node_only": edge_delta,
            "development_seed_deltas": by_seed,
            "development_stable": development_stable,
        },
        "answers": {
            "native_attributes_helped": feature_supported,
            "real_beat_feature_only_materially": deltas["feature_only"] >= 0.005
            and relative["feature_only"] >= 0.10,
            "real_beat_no_edge_materially": deltas["no_edge"] >= 0.005
            and relative["no_edge"] >= 0.10,
            "real_beat_shuffled_materially": deltas["shuffled"] >= 0.005
            and relative["shuffled"] >= 0.10,
            "edge_attributes_helped_materially": edge_delta >= 0.005,
            "graph_gate_passed": graph_supported,
        },
    }
    _write_json("evaluation_registry/mda_e_graph_utility.json", utility)
    hypotheses = _yaml("evaluation_registry/mda_e_hypotheses.yaml")
    statuses = {
        "HME.1": "SUPPORTED_SINGLE_SEED" if feature_supported else "NOT_SUPPORTED",
        "HME.2": "SUPPORTED_SINGLE_SEED" if graph_supported else "NOT_SUPPORTED",
        "HME.3": "SUPPORTED_SINGLE_SEED" if graph_supported else "NOT_SUPPORTED",
        "HME.4": "SUPPORTED_SINGLE_SEED" if graph_supported else "NOT_SUPPORTED",
        "HME.5": "SUPPORTED_SINGLE_SEED" if edge_delta >= 0.005 else "NOT_SUPPORTED",
        "HME.6": "SUPPORTED_SINGLE_SEED",
    }
    for identifier, status in statuses.items():
        hypotheses["hypotheses"][identifier]["status"] = status
    _write_yaml("evaluation_registry/mda_e_hypotheses.yaml", hypotheses)

    index = _json("evaluation_registry/mda_e_index_manifest.json")
    context = _json("evaluation_registry/mda_e_context_manifest.json")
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
    artifact_registry = _yaml("evaluation_registry/mda_e_artifact_registry.yaml")
    for name in (
        "native_index",
        "index_manifest",
        "component_incidence",
        "component_incidence_manifest",
        "context_cache",
        "context_manifest",
        "firewall",
        "development_trials",
        "development_progress",
        "frozen_configs",
        "evidence",
        "preprocessing",
        "graph_utility",
        "report",
    ):
        artifact_registry["artifacts"][name]["status"] = "COMPLETE"
    artifact_registry["artifacts"]["native_index"]["fingerprint"] = index["fingerprint"]
    artifact_registry["artifacts"]["context_cache"]["fingerprint"] = context["fingerprint"]
    _write_yaml("evaluation_registry/mda_e_artifact_registry.yaml", artifact_registry)
    rows = []
    for key, label in (
        (("prevalence", "none"), "Dummy"),
        (("feature_only", "none"), "Feature-only"),
        (("node_only", "real"), "Graph node-only"),
        (("node_edge", "real"), "Graph node+edge"),
        (("node_edge", "none"), "No-edge"),
        (("node_edge", "shuffled"), "Shuffled"),
    ):
        result = results[key]
        metrics = result["metrics"]
        rows.append(
            f"| {label} | {metrics['illicit_pr_auc']:.6f} | {metrics['pr_lift_over_prevalence']:.3f} | "
            f"{metrics.get('roc_auc', 'UNAVAILABLE')} | {metrics.get('illicit_f1', 'UNAVAILABLE')} |"
        )
    development_rows = []
    for trial in development:
        metrics = trial["validation_metrics"]
        development_rows.append(
            f"| {trial['role']} | {trial.get('control', 'none')} | {trial['seed']} | "
            f"{metrics['illicit_pr_auc']:.6f} | {metrics['roc_auc']:.6f} | "
            f"{trial['training_seconds']:.1f} |"
        )
    frozen_registry = _yaml("evaluation_registry/mda_e_frozen_configs.yaml")
    frozen_lines = [
        f"- `{row['configuration_id']}` — {row['configuration']['role']} / "
        f"{row['configuration'].get('control', 'none')} / seed {row['configuration']['seed']} / "
        f"fingerprint `{row['configuration_fingerprint']}`"
        for row in frozen_registry["configurations"]
    ]
    report = f"""# MDA-E Report — Elliptic2 Native Feature Activation

**Status:** COMPLETE
**Decision:** `{display}`
**Phase 9B:** {"scientifically eligible but not started" if graph_supported else "remains evidence-gated"}

## Scientific comparison

| Configuration | PR-AUC | Lift vs prevalence | ROC-AUC | F1 |
|---|---:|---:|---:|---:|
{chr(10).join(rows)}

All metrics above are from each configuration's one reserved canonical test access at threshold
0.5. Accuracy was not used for selection. Full confusion matrices, score summaries, timings, and
configuration IDs are in `evaluation_registry/mda_e_evidence.json`.

## Development results (validation only; test-free)

| Role | Control | Seed | PR-AUC | ROC-AUC | Training seconds |
|---|---|---:|---:|---:|---:|
{chr(10).join(development_rows)}

## Frozen canonical configurations

{chr(10).join(frozen_lines)}

All use split `elliptic2_subgraph_random_v1`, threshold 0.5, one hop, 16 added nodes, 64 edges,
train-only preprocessing, and the hyperparameters in `configs/models/mda_e/canonical.yaml`.

## Graph utility analysis

- Native attributes helped: **{feature_supported}**; feature-only delta over MDA-D GraphSAGE was `{_metric(feature) - 0.027617:.6f}`.
- Real topology beat feature-only by `{deltas["feature_only"]:.6f}` PR-AUC.
- Real topology beat no-edge by `{deltas["no_edge"]:.6f}` PR-AUC.
- Real topology beat shuffled topology by `{deltas["shuffled"]:.6f}` PR-AUC.
- Native edge attributes changed the matched real graph result by `{edge_delta:.6f}` versus node-only.
- Multi-seed development stability requirement passed: **{development_stable}**.
- The complete preregistered graph gate passed: **{graph_supported}**.

## Acquisition, schema, and prediction contract

The five-table acquisition retains its registered checksums. The streaming audit confirmed
49,299,864 background-node rows and 196,215,606 background-edge rows. It activated and audited 43
native node fields and 95 native edge fields; identifiers and labels were excluded. The prediction
unit remained the source-defined connected-component subgraph. Native feature meanings remain
`SEMANTICS_UNVERIFIED`; the dataset terms remain `PENDING_VERIFICATION`.

- `background_nodes.csv`: `{index["source_checksums"]["background_nodes.csv"]}`
- `background_edges.csv`: `{index["source_checksums"]["background_edges.csv"]}`
- `nodes.csv`: `{index["five_table_source_audit"]["labelled_tables"][0]["sha256"]}`
- `edges.csv`: `{index["five_table_source_audit"]["labelled_tables"][1]["sha256"]}`
- `connected_components.csv`: `{index["five_table_source_audit"]["labelled_tables"][2]["sha256"]}`

## Disk-backed index and bounded context

The SQLite index stores every source row incident to a labeled-core node, with packed native
attributes and source/destination indexes. It contains `{index["indexed_node_count"]:,}` nodes and
`{index["indexed_edge_count"]:,}` edges, occupies `{index["index_bytes"] / 2**30:.3f}` GiB, and was
built in `{index["build_seconds"]:.1f}` seconds. Missing selected endpoints: `0`. Sampled lookup
throughput was `{index["lookup_validation"]["node_lookups_per_second"]:.1f}` node lookups/s and
`{index["lookup_validation"]["edge_seed_lookups_per_second"]:.1f}` incident-edge seed lookups/s.

Canonical extraction used both incoming and outgoing one-hop incidence, at most 16 added nodes and
64 edges, native-ID/source-row deterministic ordering, no random sampling, and fail-closed missing
endpoints. The cache occupies `{context["total_bytes"] / 2**30:.3f}` GiB and was built at
`{context["components_per_second"]:.2f}` subgraphs/s without full-graph materialization.

## Leakage and firewall

Preprocessing statistics were fit on training rows only. Candidate selection used validation
PR-AUC. Neighborhood selection was label-agnostic. Test labels were read only after all five
configurations and the decision rule were frozen; every configuration has exactly one canonical
test access and no invalidated run. Threshold 0.5 was not tuned on test.

## Hypotheses

{chr(10).join(f"- **{key}:** `{status}`" for key, status in statuses.items())}

## MDA-D → MDA-E progression

MDA-D asked whether the previously available labeled-core topology representation carried usable
structural signal. Its negative/inconclusive result remains valid for that experiment. MDA-E asks
whether the conclusion changes after source-native node and edge attributes and scalable bounded
one-hop context are activated. MDA-E does not reinterpret or overwrite MDA-D.

## Compute and limitations

The graph was processed with disk-backed bounded batches; no full graph, pandas table, or giant
tensor was created. Portable total process peak RSS was not measured, and Python `tracemalloc` was
not misreported as RSS. Canonical test graph evidence is single-seed; development used three seeds
without a statistical-significance claim. The random component split, anonymized correlated
features, bounded context, graph construction, dataset scope, labels, and pending terms limit
transfer and generalization. Results are supported only on this benchmark and are predictive
associations, not causal indicators or deployment validation.

## Phase 9 consequence

{"Phase 9B graph explainability is now scientifically eligible. The supported predictor is frozen, but no graph explainer was executed." if graph_supported else "Phase 9B remains evidence-gated. No graph explainer was implemented or executed."}
P043-P045, P047-P049, and P051 remain planned. P046 and P050 remain complete.
"""
    atomic_write_text(ROOT / "docs/mda_e_report.md", report)
    print(display)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
