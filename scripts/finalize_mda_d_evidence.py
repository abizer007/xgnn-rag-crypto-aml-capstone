"""Derive MDA-D summaries, diagnostics, failure registries, and claim decisions."""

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
from cetra_aml.data.mda_d import (  # noqa: E402
    load_elliptic2_core,
    load_partition_indices,
    split_safety_audit,
)


def _json(path: str) -> dict[str, Any]:
    return cast(dict[str, Any], json.loads((ROOT / path).read_text(encoding="utf-8")))


def _yaml(path: str) -> dict[str, Any]:
    return cast(dict[str, Any], yaml.safe_load((ROOT / path).read_text(encoding="utf-8")))


def _write_json(path: str, value: object) -> None:
    atomic_write_text(ROOT / path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def _write_yaml(path: str, value: object) -> None:
    atomic_write_text(ROOT / path, yaml.safe_dump(value, sort_keys=False, width=110))


def _trial_key(value: dict[str, Any]) -> tuple[str, str, str]:
    return (str(value["dataset_id"]), str(value["model_name"]), str(value["graph_control"]))


def _result_key(value: dict[str, Any]) -> tuple[str, str]:
    return (str(value["dataset_id"]), str(value["model_name"]))


def _metric_row(value: dict[str, Any], metric_key: str) -> dict[str, Any]:
    metrics = cast(dict[str, Any], value[metric_key])
    return {
        "model": value["model_name"],
        "graph_control": value["graph_control"],
        "context_regime": value["context_regime"],
        "pr_auc": metrics["illicit_pr_auc"],
        "pr_lift": metrics["pr_lift_over_prevalence"],
        "roc_auc": metrics["roc_auc"],
        "precision": metrics["precision"],
        "recall": metrics["recall"],
        "f1": metrics["illicit_f1"],
        "mcc": metrics["mcc"],
        "balanced_accuracy": metrics["balanced_accuracy"],
        "predicted_positives": metrics["positive_prediction_count"],
        "prevalence": metrics["positive_prevalence"],
    }


def _load_predictions(result: dict[str, Any]) -> dict[str, np.ndarray[Any, Any]]:
    with np.load(ROOT / result["artifacts"]["predictions"], allow_pickle=False) as arrays:
        return {name: arrays[name].copy() for name in arrays.files}


def _case(array: dict[str, np.ndarray[Any, Any]], index: int) -> dict[str, Any]:
    return {
        "identifier_hash": array["identifier_hash"][index].decode("ascii"),
        "label": int(array["label"][index]),
        "probability": float(array["probability"][index]),
        "prediction": int(array["prediction"][index]),
    }


def _ranked_cases(
    array: dict[str, np.ndarray[Any, Any]], mask: np.ndarray[Any, np.dtype[np.bool_]], *, high: bool
) -> list[dict[str, Any]]:
    indices = np.flatnonzero(mask)
    order = np.argsort(array["probability"][indices])
    if high:
        order = order[::-1]
    return [_case(array, int(index)) for index in indices[order[:10]]]


def _failure_registry(results: dict[tuple[str, str], dict[str, Any]]) -> dict[str, Any]:
    ethereum_arrays = {
        model: _load_predictions(results[("ethereum_fraud", model)])
        for model in ("logistic_regression", "random_forest", "histogram_gradient_boosting", "mlp")
    }
    eth = ethereum_arrays["histogram_gradient_boosting"]
    prediction_matrix = np.column_stack(
        [ethereum_arrays[model]["prediction"] for model in ethereum_arrays]
    )
    disagreements = np.flatnonzero(prediction_matrix.min(1) != prediction_matrix.max(1))[:20]
    eth_disagreements: list[dict[str, Any]] = []
    for index in disagreements:
        eth_disagreements.append(
            {
                "identifier_hash": eth["identifier_hash"][index].decode("ascii"),
                "label": int(eth["label"][index]),
                "probabilities": {
                    model: float(array["probability"][index])
                    for model, array in ethereum_arrays.items()
                },
            }
        )
    elliptic_arrays = {
        model: _load_predictions(results[("elliptic2", model)])
        for model in ("summary_hgb", "deepsets", "graphsage_subgraph", "boundary_gin")
    }
    summary = elliptic_arrays["summary_hgb"]
    graph = elliptic_arrays["graphsage_subgraph"]
    boundary = elliptic_arrays["boundary_gin"]
    summary_correct = summary["prediction"] == summary["label"]
    graph_correct = graph["prediction"] == graph["label"]
    boundary_correct = boundary["prediction"] == boundary["label"]

    def comparisons(mask: np.ndarray[Any, np.dtype[np.bool_]]) -> list[dict[str, Any]]:
        values: list[dict[str, Any]] = []
        for index in np.flatnonzero(mask)[:20]:
            values.append(
                {
                    "identifier_hash": summary["identifier_hash"][index].decode("ascii"),
                    "label": int(summary["label"][index]),
                    "summary_probability": float(summary["probability"][index]),
                    "graph_probability": float(graph["probability"][index]),
                    "boundary_probability": float(boundary["probability"][index]),
                }
            )
        return values

    return {
        "schema_version": "1.0.0",
        "sprint_id": "MULTI_DATASET_ACTIVATION_D",
        "identifier_policy": "SHA256_PREFIX_16_ONLY",
        "ethereum_fraud": {
            "highest_scoring_false_positives": _ranked_cases(
                eth, (eth["label"] == 0) & (eth["prediction"] == 1), high=True
            ),
            "lowest_scoring_positives": _ranked_cases(eth, eth["label"] == 1, high=False),
            "high_confidence_false_negatives": _ranked_cases(
                eth, (eth["label"] == 1) & (eth["prediction"] == 0), high=False
            ),
            "model_family_disagreements": eth_disagreements,
        },
        "elliptic2": {
            "highest_scoring_licit_subgraphs": _ranked_cases(graph, graph["label"] == 0, high=True),
            "lowest_scoring_suspicious_subgraphs": _ranked_cases(
                graph, graph["label"] == 1, high=False
            ),
            "summary_correct_graph_wrong": comparisons(summary_correct & ~graph_correct),
            "graph_correct_summary_wrong": comparisons(graph_correct & ~summary_correct),
            "boundary_sensitive_cases": comparisons(graph_correct != boundary_correct),
            "real_topology_correct_shuffled_wrong": {
                "status": "UNAVAILABLE_VALIDATION_CONTROL_PREDICTIONS_NOT_EXPORTED",
                "metrics_available": True,
            },
            "shuffled_correct_real_wrong": {
                "status": "UNAVAILABLE_VALIDATION_CONTROL_PREDICTIONS_NOT_EXPORTED",
                "metrics_available": True,
            },
            "background_context_sensitive_cases": {"status": "NOT_EXECUTED"},
        },
    }


def main() -> int:
    """Write deterministic post-test MDA-D synthesis without rerunning any model."""
    development = _yaml("evaluation_registry/mda_d_development_trials.yaml")
    evidence = _json("evaluation_registry/mda_d_evidence.json")
    trials = {_trial_key(value): value for value in development["trials"]}
    results = {_result_key(value): value for value in evidence["results"]}
    gin_real = trials[("elliptic2", "gin_subgraph", "real")]["validation_metrics"]["illicit_pr_auc"]
    gin_none = trials[("elliptic2", "gin_subgraph", "none")]["validation_metrics"]["illicit_pr_auc"]
    gin_shuffled = trials[("elliptic2", "gin_subgraph", "shuffled")]["validation_metrics"][
        "illicit_pr_auc"
    ]
    graph_falsification = {
        "schema_version": "1.0.0",
        "sprint_id": "MULTI_DATASET_ACTIVATION_D",
        "dataset": "elliptic2",
        "task": "CONNECTED_COMPONENT_SUBGRAPH_CLASSIFICATION",
        "partition": "validation",
        "model": "gin_subgraph",
        "real_pr_auc": gin_real,
        "no_edge_pr_auc": gin_none,
        "shuffled_pr_auc": gin_shuffled,
        "subgraph_topology_delta": gin_real - gin_none,
        "real_vs_shuffled_delta": gin_real - gin_shuffled,
        "conclusion": "SUBGRAPH_TOPOLOGY_VALUE_NOT_SUPPORTED",
        "reason": "positive deltas are small, single-seed development diagnostics and not a clear material gain",
    }
    _write_json("evaluation_registry/mda_d_graph_falsification.json", graph_falsification)

    core = load_elliptic2_core(ROOT)
    partitions = {
        name: load_partition_indices(
            "elliptic2",
            "elliptic2_subgraph_random_v1",
            cast(Any, name),
            test_authorized=name == "test",
            root=ROOT,
        )
        for name in ("train", "validation", "test")
    }
    split_audit = split_safety_audit(core, partitions)
    split_audit.update(
        {
            "schema_version": "1.0.0",
            "sprint_id": "MULTI_DATASET_ACTIVATION_D",
            "split_id": "elliptic2_subgraph_random_v1",
            "split_fingerprint": "f558075bbacfe9c3f8360cc3bdf26d020569cf5ab72ebfcf9c3cb4492a94da6c",
            "label_counts": {
                name: {
                    "positive": int(core.labels[indices].sum()),
                    "negative": int((core.labels[indices] == 0).sum()),
                    "prevalence": float(core.labels[indices].mean()),
                }
                for name, indices in partitions.items()
            },
            "test_usage": "COUNTS_AND_MEMBERSHIP_AUDIT_ONLY_BEFORE_CANONICAL_EXECUTION; METRICS_AFTER_FREEZE",
        }
    )
    _write_json("evaluation_registry/mda_d_elliptic2_split_audit.json", split_audit)

    shape: dict[str, Any] = {
        "schema_version": "1.0.0",
        "sprint_id": "MULTI_DATASET_ACTIVATION_D",
        "role": "DESCRIPTIVE_EXPLORATORY_NOT_CAUSAL",
        "features": {},
    }
    for feature_index, name in enumerate(core.summary_names):
        shape["features"][name] = {}
        for label, label_name in ((0, "licit"), (1, "suspicious")):
            values = core.summaries[core.labels == label, feature_index].astype(np.float64)
            shape["features"][name][label_name] = {
                "mean": float(values.mean()),
                "median": float(np.median(values)),
                "q25": float(np.quantile(values, 0.25)),
                "q75": float(np.quantile(values, 0.75)),
            }
    _write_json("evaluation_registry/mda_d_shape_diagnostics.json", shape)
    _write_yaml("evaluation_registry/mda_d_failure_cases.yaml", _failure_registry(results))

    eth_models = [
        "logistic_regression",
        "random_forest",
        "histogram_gradient_boosting",
        "mlp",
    ]
    ell_models = ["summary_hgb", "deepsets", "graphsage_subgraph", "boundary_gin"]
    results_summary = {
        "schema_version": "1.0.0",
        "sprint_id": "MULTI_DATASET_ACTIVATION_D",
        "status": "CANONICAL_SINGLE_SEED_COMPLETE",
        "ethereum_validation": [
            _metric_row(trials[("ethereum_fraud", model, "real")], "validation_metrics")
            for model in eth_models
        ],
        "ethereum_test": [
            _metric_row(results[("ethereum_fraud", model)], "metrics") for model in eth_models
        ],
        "elliptic2_validation": [
            _metric_row(
                trials[("elliptic2", model, "none" if model == "deepsets" else "real")],
                "validation_metrics",
            )
            for model in ell_models
        ],
        "elliptic2_test": [
            _metric_row(results[("elliptic2", model)], "metrics") for model in ell_models
        ],
        "graph_falsification": graph_falsification,
        "background_context": "NOT_EXECUTED",
        "cetra_shape": "NOT_IMPLEMENTED_DEVELOPMENT_GATE_NOT_PASSED",
        "graph_utility_conclusion": "SUBGRAPH_TOPOLOGY_VALUE_NOT_SUPPORTED",
        "d_path_decision": "D-PATH-4",
    }
    _write_yaml("evaluation_registry/mda_d_results_summary.yaml", results_summary)

    best_eth = results[("ethereum_fraud", "histogram_gradient_boosting")]["metrics"]
    best_graph = results[("elliptic2", "graphsage_subgraph")]["metrics"]
    summary_metric = results[("elliptic2", "summary_hgb")]["metrics"]
    granularity = {
        "schema_version": "1.0.0",
        "sprint_id": "MULTI_DATASET_ACTIVATION_D",
        "interpretation_rule": "DESCRIPTIVE_ONLY_DIFFERENT_TARGET_SEMANTICS",
        "tasks": [
            {
                "dataset": "elliptic",
                "blockchain": "Bitcoin",
                "target_unit": "transaction_node",
                "graph_semantics": "transaction_flow",
                "feature_richness": "93 native transaction attributes",
                "positive_prevalence": None,
                "feature_baseline_pr_auc": 0.948054,
                "graph_baseline_pr_auc": 0.946494,
                "real_vs_shuffled_delta": 0.00002704768150563197,
                "best_supported_architecture_family": "feature_first",
                "graph_utility_supported": False,
                "evidence_source": "frozen_mda_c",
            },
            {
                "dataset": "ethereum_fraud",
                "blockchain": "Ethereum",
                "target_unit": "account_address",
                "graph_semantics": "UNAVAILABLE_SOURCE_HAS_NO_EDGE_TABLE",
                "feature_richness": "34 train-available numeric account KPIs",
                "positive_prevalence": best_eth["positive_prevalence"],
                "feature_baseline_pr_auc": best_eth["illicit_pr_auc"],
                "graph_baseline_pr_auc": None,
                "real_vs_shuffled_delta": None,
                "best_supported_architecture_family": "feature_first_hgb",
                "graph_utility_supported": "INAPPLICABLE",
                "evidence_source": "mda_d_canonical_single_seed",
            },
            {
                "dataset": "elliptic2",
                "blockchain": "Bitcoin",
                "target_unit": "connected_component_subgraph",
                "graph_semantics": "directed_labelled_core",
                "feature_richness": "27 deterministic structural summaries and 8 structural node fields; background-native attributes not activated",
                "positive_prevalence": best_graph["positive_prevalence"],
                "feature_baseline_pr_auc": summary_metric["illicit_pr_auc"],
                "graph_baseline_pr_auc": best_graph["illicit_pr_auc"],
                "real_vs_shuffled_delta": gin_real - gin_shuffled,
                "best_supported_architecture_family": "INCONCLUSIVE_WEAK_GRAPH_RANKING",
                "graph_utility_supported": False,
                "evidence_source": "mda_d_canonical_and_validation_controls_single_seed",
            },
        ],
    }
    _write_json("evaluation_registry/mda_d_granularity_evidence.json", granularity)
    _write_json(
        "evaluation_registry/mda_d_figure_data.json",
        {
            "schema_version": "1.0.0",
            "sprint_id": "MULTI_DATASET_ACTIVATION_D",
            "figures": {
                "graph_utility_by_target_granularity": granularity["tasks"],
                "elliptic2_topology_controls_validation": graph_falsification,
                "model_progression_by_task": {
                    "ethereum_test": results_summary["ethereum_test"],
                    "elliptic2_test": results_summary["elliptic2_test"],
                },
            },
        },
    )

    compute: list[dict[str, Any]] = []
    for trial in development["trials"]:
        runtime = trial["runtime"]
        train_rows = 3269 if trial["dataset_id"] == "ethereum_fraud" else 85266
        epochs = int(trial["candidate_configuration"].get("epochs", 1))
        compute.append(
            {
                "trial_id": trial["trial_id"],
                "dataset": trial["dataset_id"],
                "model": trial["model_name"],
                "graph_control": trial["graph_control"],
                "device": trial["device"],
                "training_seconds": runtime["training_seconds"],
                "training_examples_per_second": train_rows
                * epochs
                / max(runtime["training_seconds"], 1e-12),
                "peak_allocated_mib": runtime.get("peak_allocated_mib", 0.0),
                "peak_reserved_mib": runtime.get("peak_reserved_mib", 0.0),
                "oom_count": runtime.get("oom_count", 0),
            }
        )
    _write_json(
        "evaluation_registry/mda_d_compute.json",
        {
            "schema_version": "1.0.0",
            "sprint_id": "MULTI_DATASET_ACTIVATION_D",
            "hardware": "NVIDIA GeForce RTX 4050 Laptop GPU; CPU classical baselines",
            "mixed_precision": "fp32",
            "runs": compute,
            "total_oom_count": sum(value["oom_count"] for value in compute),
        },
    )

    hypotheses = _yaml("evaluation_registry/mda_d_hypotheses.yaml")
    decisions = {
        "H-D1": (
            "SUPPORTED_SINGLE_SEED",
            "evaluation_registry/mda_d_evidence.json#ethereum_fraud/histogram_gradient_boosting",
        ),
        "H-D2": (
            "SUPPORTED_SINGLE_SEED",
            "evaluation_registry/mda_d_evidence.json#elliptic2/graphsage_subgraph_vs_summary_hgb",
        ),
        "H-D3": (
            "SUPPORTED_DEVELOPMENT",
            "evaluation_registry/mda_d_graph_falsification.json; small positive delta only",
        ),
        "H-D4": ("NOT_SUPPORTED", "boundary validation PR-AUC below ordinary GIN and GraphSAGE"),
        "H-D5": ("INCONCLUSIVE", "bounded background context not executed"),
        "H-D6": ("NOT_SUPPORTED", "topology deltas were not materially distinct from controls"),
    }
    for hypothesis in hypotheses["hypotheses"]:
        hypothesis["status"], hypothesis["evidence"] = decisions[hypothesis["id"]]
    _write_yaml("evaluation_registry/mda_d_hypotheses.yaml", hypotheses)

    claims = _yaml("evaluation_registry/research_claims_mda_d.yaml")
    claim_decisions = {
        "C-D1": ("SUPPORTED_SINGLE_SEED", "ethereum HGB canonical PR-AUC 0.997612"),
        "C-D2": (
            "NOT_SUPPORTED",
            "real-vs-shuffled validation delta 0.001354; no clear topology value",
        ),
        "C-D3": (
            "NOT_SUPPORTED",
            "material granularity-dependent graph utility was not established",
        ),
        "C-D4": ("NOT_SUPPORTED", "boundary model did not improve validation ranking"),
        "C-D5": ("INCONCLUSIVE", "bounded background context not executed"),
    }
    for claim in claims["claims"]:
        claim["status"], claim["evidence"] = claim_decisions[claim["id"]]
    _write_yaml("evaluation_registry/research_claims_mda_d.yaml", claims)

    novelty = _yaml("evaluation_registry/mda_d_candidate_novelty.yaml")
    for component in novelty["components"]:
        if component["component"] == "CETRA-SHAPE":
            component["difference"] = "NOT_IMPLEMENTED_BECAUSE_TOPOLOGY_VALUE_GATE_DID_NOT_PASS"
            component["provenance"] = "IN_HOUSE_CANDIDATE_NOT_IMPLEMENTED"
            component["literature_audit_status"] = "GATE_NOT_PASSED"
    _write_yaml("evaluation_registry/mda_d_candidate_novelty.yaml", novelty)

    # Correct the non-predictive explainer-routing metadata for the already frozen DeepSets output.
    for result in evidence["results"]:
        representation = result["artifacts"].get("representation")
        if result["model_name"] == "deepsets" and representation:
            representation["future_explainers"] = ["PERMUTATION_INVARIANT_POOLING_DIAGNOSTICS"]
            representation["metadata_correction"] = "POST_TEST_NON_PREDICTIVE_ROUTING_FIX_NO_RERUN"
    _write_json("evaluation_registry/mda_d_evidence.json", evidence)

    print(
        json.dumps(
            {
                "status": "PASS",
                "canonical_results": len(evidence["results"]),
                "graph_utility_conclusion": graph_falsification["conclusion"],
                "d_path_decision": "D-PATH-4",
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
