"""Freeze descriptive MDA-B registries from already executed one-shot evidence."""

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


def _result_map() -> dict[tuple[str, str], dict[str, Any]]:
    evidence = _json("evaluation_registry/mda_b_evidence.json")
    return {
        (str(item["split_id"]), str(item["model_name"])): item
        for item in cast(list[dict[str, Any]], evidence["results"])
    }


def _compact(item: dict[str, Any]) -> dict[str, Any]:
    metric = cast(dict[str, Any], item["metrics"])
    return {
        "evidence_id": item["experiment_id"],
        "dataset": item["dataset_id"],
        "split": item["split_id"],
        "model": item["model_name"],
        "feature_view": item["feature_policy"],
        "topology_policy": item["topology_policy"],
        "parameters": item["parameters"],
        "pr_auc": metric["illicit_pr_auc"],
        "prevalence": metric["positive_prevalence"],
        "pr_lift": metric["pr_lift_over_prevalence"],
        "roc_auc": metric["roc_auc"],
        "precision": metric["precision"],
        "recall": metric["recall"],
        "f1_at_0_5": metric["illicit_f1"],
        "predicted_positives": metric["positive_prediction_count"],
        "runtime_seconds": cast(dict[str, Any], item["runtime"])["inference_seconds"],
    }


def _failure_cases(results: dict[tuple[str, str], dict[str, Any]]) -> dict[str, Any]:
    split = "elliptic_temporal_v1"
    names = ("temporal_gnn", "cetra_motif_elliptic", "cetra_rare_adapted")
    loaded: dict[str, dict[str, np.ndarray[Any, Any]]] = {}
    for name in names:
        manifest = cast(
            dict[str, Any],
            cast(dict[str, Any], results[(split, name)]["artifacts"])["prediction_manifest"],
        )
        with np.load(ROOT / str(manifest["artifact"]), allow_pickle=False) as arrays:
            loaded[name] = {key: arrays[key].copy() for key in arrays.files}
    temporal = loaded["temporal_gnn"]
    cetra = loaded["cetra_motif_elliptic"]
    rare = loaded["cetra_rare_adapted"]
    labels = temporal["label"]
    identifiers = temporal["transaction_id"]

    def ids(mask: np.ndarray[Any, Any], scores: np.ndarray[Any, Any], *, high: bool) -> list[int]:
        candidates = np.flatnonzero(mask)
        order = np.argsort(scores[candidates], kind="stable")
        if high:
            order = order[::-1]
        return [int(value) for value in identifiers[candidates[order[:25]]]]

    categories = [
        {
            "category": "highest_scoring_false_positives_cetra",
            "count": int(((labels == 0) & (cetra["predicted_label"] == 1)).sum()),
            "target_ids": ids(labels == 0, cetra["probability"], high=True),
        },
        {
            "category": "lowest_scoring_illicit_cetra",
            "count": int((labels == 1).sum()),
            "target_ids": ids(labels == 1, cetra["probability"], high=False),
        },
        {
            "category": "highest_ranked_illicit_cetra",
            "count": int((labels == 1).sum()),
            "target_ids": ids(labels == 1, cetra["probability"], high=True),
        },
        {
            "category": "temporal_correct_cetra_wrong",
            "count": int(
                (temporal["predicted_label"] == labels)
                .astype(int)
                .dot((cetra["predicted_label"] != labels).astype(int))
            ),
            "target_ids": ids(
                (temporal["predicted_label"] == labels) & (cetra["predicted_label"] != labels),
                np.abs(temporal["probability"] - cetra["probability"]),
                high=True,
            ),
        },
        {
            "category": "cetra_correct_temporal_wrong",
            "count": int(
                (cetra["predicted_label"] == labels)
                .astype(int)
                .dot((temporal["predicted_label"] != labels).astype(int))
            ),
            "target_ids": ids(
                (cetra["predicted_label"] == labels) & (temporal["predicted_label"] != labels),
                np.abs(temporal["probability"] - cetra["probability"]),
                high=True,
            ),
        },
        {
            "category": "rare_specific_false_positives",
            "count": int(
                (
                    (labels == 0) & (rare["predicted_label"] == 1) & (cetra["predicted_label"] == 0)
                ).sum()
            ),
            "target_ids": ids(
                (labels == 0) & (rare["predicted_label"] == 1) & (cetra["predicted_label"] == 0),
                rare["probability"],
                high=True,
            ),
        },
        {
            "category": "motif_channel_sensitive_probability_shift",
            "count": len(labels),
            "target_ids": ids(
                np.ones(len(labels), dtype=bool),
                np.abs(temporal["probability"] - cetra["probability"]),
                high=True,
            ),
            "claim_boundary": "DESCRIPTIVE_DIFFERENCE_NOT_CAUSAL_EXPLANATION",
        },
    ]
    return {
        "schema_version": "1.0.0",
        "sprint_id": "MULTI_DATASET_ACTIVATION_B",
        "dataset": "elliptic",
        "split": split,
        "models": list(names),
        "raw_records_exposed": False,
        "categories": categories,
    }


def _progression(results: dict[tuple[str, str], dict[str, Any]]) -> dict[str, Any]:
    phase4 = _json(
        "experiments/registry/phase4-smoke-logistic_temporal-f3-temporal-s42-0870033123.json"
    )
    phase5 = _json("evaluation_registry/phase5_evidence.json")
    phase6 = _json("evaluation_registry/phase6_evidence.json")
    phase7 = _json("evaluation_registry/phase7_evidence.json")
    phase8 = _json("evaluation_registry/phase8_evidence.json")
    phase5_gat = next(
        item
        for item in phase5["runs"]
        if item["model_name"] == "gat" and item["split_id"] == "amlsim_temporal_v1"
    )
    phase6_temporal = next(
        item
        for item in phase6["runs"]
        if item["model_name"] == "temporal_gnn" and item["split_id"] == "amlsim_temporal_v1"
    )
    phase7_temporal = next(
        item for item in phase7["canonical_runs"] if item["split_id"] == "amlsim_temporal_v1"
    )
    phase8_rare = next(
        item
        for item in phase8["canonical_runs"]
        if item["method_name"] == "cetra_rare" and item["split_id"] == "amlsim_temporal_v1"
    )
    feature_metrics = cast(dict[str, Any], cast(dict[str, Any], phase4["metrics"])["test"])
    amlsim = [
        {
            "stage": "feature_baseline",
            "model": "phase4_logistic_temporal_smoke",
            "pr_auc": feature_metrics["illicit_pr_auc"],
            "f1_at_0_5": feature_metrics["illicit_f1"],
            "evidence_role": "PHASE4_SMOKE_NOT_FULL_CANONICAL",
        },
        {
            "stage": "static_gnn",
            "model": "gat",
            "pr_auc": phase5_gat["test_metrics"]["illicit_pr_auc"],
            "f1_at_0_5": phase5_gat["test_metrics"]["illicit_f1"],
            "evidence_role": "FROZEN_PHASE5_SINGLE_SEED",
        },
        {
            "stage": "temporal_gnn",
            "model": "temporal_gnn",
            "pr_auc": phase6_temporal["test_metrics"]["illicit_pr_auc"],
            "f1_at_0_5": phase6_temporal["test_metrics"]["illicit_f1"],
            "evidence_role": "FROZEN_PHASE6_SINGLE_SEED",
        },
        {
            "stage": "cetra",
            "model": "cetra_motif",
            "pr_auc": phase7_temporal["transaction_test_metrics"]["illicit_pr_auc"],
            "f1_at_0_5": phase7_temporal["transaction_test_metrics"]["illicit_f1"],
            "evidence_role": "FROZEN_PHASE7_SINGLE_SEED",
        },
        {
            "stage": "cetra_rare",
            "model": "cetra_rare",
            "pr_auc": phase8_rare["test_metrics"]["illicit_pr_auc"],
            "f1_at_0_5": phase8_rare["test_metrics"]["illicit_f1"],
            "evidence_role": "FROZEN_PHASE8_SINGLE_SEED",
        },
    ]
    temporal_split = "elliptic_temporal_v1"
    static = max(
        (results[(temporal_split, name)] for name in ("gcn", "graphsage", "gat")),
        key=lambda item: float(item["metrics"]["illicit_pr_auc"]),
    )
    elliptic_items = [
        ("feature_baseline", "feature_baseline"),
        ("static_gnn", str(static["model_name"])),
        ("temporal_gnn", "temporal_gnn"),
        ("cetra", "cetra_motif_elliptic"),
        ("cetra_rare", "cetra_rare_adapted"),
    ]
    elliptic = [
        {
            "stage": stage,
            "model": name,
            "pr_auc": results[(temporal_split, name)]["metrics"]["illicit_pr_auc"],
            "prevalence": results[(temporal_split, name)]["metrics"]["positive_prevalence"],
            "pr_lift": results[(temporal_split, name)]["metrics"]["pr_lift_over_prevalence"],
            "f1_at_0_5": results[(temporal_split, name)]["metrics"]["illicit_f1"],
            "evidence_role": "MDA_B_CANONICAL_SINGLE_SEED",
        }
        for stage, name in elliptic_items
    ]
    return {
        "schema_version": "1.0.0",
        "sprint_id": "MULTI_DATASET_ACTIVATION_B",
        "claim_boundary": "DESCRIPTIVE_ONLY_DIFFERENT_PREVALENCE_AND_TASK_SEMANTICS",
        "datasets": {"amlsim": amlsim, "elliptic": elliptic},
    }


def main() -> int:
    results = _result_map()
    expected = 18
    if len(results) != expected:
        raise ValueError(f"expected {expected} unique canonical result cells, found {len(results)}")
    random_split = "elliptic_stratified_random_v1"
    temporal_split = "elliptic_temporal_v1"
    summary = {
        "schema_version": "1.0.0",
        "sprint_id": "MULTI_DATASET_ACTIVATION_B",
        "random_results": [
            _compact(results[(random_split, name)])
            for name in (
                "feature_baseline",
                "gcn",
                "graphsage",
                "gat",
                "temporal_gnn",
                "cetra_motif_elliptic",
                "cetra_rare_frozen",
                "cetra_rare_adapted",
            )
        ],
        "temporal_results": [
            _compact(results[(temporal_split, name)])
            for name in (
                "feature_baseline",
                "gcn",
                "graphsage",
                "gat",
                "temporal_gnn",
                "cetra_motif_elliptic",
                "cetra_rare_frozen",
                "cetra_rare_adapted",
            )
        ],
        "elliptic_plus_plus_results": [
            _compact(results[("elliptic_plus_plus_temporal_v1", "feature_baseline")]),
            _compact(results[("elliptic_plus_plus_stratified_random_v1", "feature_baseline")]),
        ],
        "publication_interpretation": "EXTERNAL_PARTIAL_SUPPORT",
        "mda_c_decision": "PATH_B",
    }
    _write_yaml("evaluation_registry/mda_b_results_summary.yaml", summary)
    _write_yaml("evaluation_registry/mda_b_failure_cases.yaml", _failure_cases(results))
    _write_json("evaluation_registry/mda_b_figure_data.json", _progression(results))

    evidence = _json("evaluation_registry/mda_b_evidence.json")
    _write_yaml(
        "evaluation_registry/mda_b_curve_manifest.yaml",
        {
            "schema_version": "1.0.0",
            "sprint_id": "MULTI_DATASET_ACTIVATION_B",
            "curves": [
                {
                    "experiment_id": item["experiment_id"],
                    "model": item["model_name"],
                    "split": item["split_id"],
                    **cast(
                        dict[str, Any], cast(dict[str, Any], item["artifacts"])["pr_curve_manifest"]
                    ),
                }
                for item in evidence["results"]
                if item["dataset_id"] == "elliptic" and item["split_id"] == temporal_split
            ],
        },
    )
    _write_yaml(
        "evaluation_registry/mda_b_artifact_registry.yaml",
        {
            "schema_version": "1.0.0",
            "sprint_id": "MULTI_DATASET_ACTIVATION_B",
            "large_artifacts_versioned": False,
            "manifests": [
                {
                    "experiment_id": item["experiment_id"],
                    "dataset_fingerprint": item["dataset_fingerprint"],
                    "prepared_checksum": item["prepared_checksum"],
                    "split_fingerprint": item["split_fingerprint"],
                    "feature_fingerprint": item["feature_fingerprint"],
                    "config_fingerprint": item["configuration_fingerprint"],
                    "checkpoint_checksum": item["checkpoint_checksum"],
                    "artifacts": item["artifacts"],
                }
                for item in evidence["results"]
            ],
        },
    )
    hypotheses = _yaml("evaluation_registry/mda_b_hypotheses.yaml")
    hypothesis_updates = {
        "MDA-B-H1": (
            "SUPPORTED_SINGLE_SEED",
            [results[(temporal_split, "temporal_gnn")]["experiment_id"]],
        ),
        "MDA-B-H2": (
            "NOT_SUPPORTED",
            [
                results[(temporal_split, "temporal_gnn")]["experiment_id"],
                results[(temporal_split, "cetra_motif_elliptic")]["experiment_id"],
            ],
        ),
        "MDA-B-H3": (
            "NOT_SUPPORTED",
            [
                results[(temporal_split, "cetra_motif_elliptic")]["experiment_id"],
                results[(temporal_split, "cetra_rare_frozen")]["experiment_id"],
                results[(temporal_split, "cetra_rare_adapted")]["experiment_id"],
            ],
        ),
        "MDA-B-H4": (
            "SUPPORTED_SINGLE_SEED",
            [
                results[(random_split, "feature_baseline")]["experiment_id"],
                results[(temporal_split, "feature_baseline")]["experiment_id"],
            ],
        ),
        "MDA-B-H5": (
            "INCONCLUSIVE",
            [
                results[("elliptic_plus_plus_temporal_v1", "feature_baseline")]["experiment_id"],
                results[("elliptic_plus_plus_stratified_random_v1", "feature_baseline")][
                    "experiment_id"
                ],
            ],
        ),
        "MDA-B-H6": ("INCONCLUSIVE", []),
    }
    for item in hypotheses["hypotheses"]:
        item["status"], item["evidence_ids"] = hypothesis_updates[item["id"]]
    _write_yaml("evaluation_registry/mda_b_hypotheses.yaml", hypotheses)

    claims = _yaml("evaluation_registry/research_claims_mda_b.yaml")
    claim_updates = {
        "C-B1": (
            "SUPPORTED_SINGLE_SEED",
            [results[(temporal_split, "temporal_gnn")]["experiment_id"]],
        ),
        "C-B2": (
            "NOT_SUPPORTED",
            [results[(temporal_split, "cetra_motif_elliptic")]["experiment_id"]],
        ),
        "C-B3": (
            "NOT_SUPPORTED",
            [results[(temporal_split, "cetra_rare_adapted")]["experiment_id"]],
        ),
        "C-B4": (
            "SUPPORTED_SINGLE_SEED",
            [
                results[(random_split, "feature_baseline")]["experiment_id"],
                results[(temporal_split, "feature_baseline")]["experiment_id"],
            ],
        ),
        "C-B5": (
            "INCONCLUSIVE",
            [
                results[("elliptic_plus_plus_stratified_random_v1", "feature_baseline")][
                    "experiment_id"
                ]
            ],
        ),
    }
    for item in claims["claims"]:
        item["status"], item["evidence_ids"] = claim_updates[item["id"]]
    _write_yaml("evaluation_registry/research_claims_mda_b.yaml", claims)

    _write_yaml(
        "evaluation_registry/mda_b_secondary_adapter_readiness.yaml",
        {
            "schema_version": "1.0.0",
            "sprint_id": "MULTI_DATASET_ACTIVATION_B",
            "scientific_test_accessed": False,
            "adapters": [
                {
                    "dataset": "elliptic2",
                    "target_unit": "connected_component_subgraph",
                    "available_channels": ["structural"],
                    "status": "INTERFACE_READY_FIXTURE_SMOKE",
                    "next_sprint": "MDA-C",
                },
                {
                    "dataset": "ethereum_fraud",
                    "target_unit": "account_address",
                    "available_channels": [],
                    "status": "INTERFACE_READY_FIXTURE_SMOKE",
                    "next_sprint": "MDA-C",
                },
                {
                    "dataset": "yelpchi",
                    "target_unit": "review_node",
                    "available_channels": ["relation"],
                    "status": "INTERFACE_READY_FIXTURE_SMOKE",
                    "next_sprint": "MDA-D",
                },
                {
                    "dataset": "amazon_fraud_graph",
                    "target_unit": "user_node",
                    "available_channels": ["relation"],
                    "status": "INTERFACE_READY_FIXTURE_SMOKE",
                    "next_sprint": "MDA-D",
                },
            ],
        },
    )
    _write_yaml(
        "evaluation_registry/mda_b_method_provenance.yaml",
        {
            "schema_version": "1.0.0",
            "sprint_id": "MULTI_DATASET_ACTIVATION_B",
            "exact_paper_reproduction_claimed": False,
            "methods": [
                {
                    "method": "histogram_gradient_boosting",
                    "category": "REPOSITORY_BASELINE",
                    "why_included": "strong Phase-4-compatible feature baseline",
                    "local_adaptation": "train-only strict Elliptic local features",
                    "major_difference": "local protocol, not a cited-paper reproduction",
                },
                {
                    "method": "gcn",
                    "category": "LITERATURE_STANDARD_ARCHITECTURE",
                    "why_included": "standard graph baseline",
                    "local_adaptation": "directed sparse transaction-node graph",
                    "major_difference": "source-faithful local implementation",
                },
                {
                    "method": "graphsage",
                    "category": "LITERATURE_STANDARD_ARCHITECTURE",
                    "why_included": "standard neighborhood aggregation baseline",
                    "local_adaptation": "incoming directed transaction flow",
                    "major_difference": "source-faithful local implementation",
                },
                {
                    "method": "gat",
                    "category": "LITERATURE_STANDARD_ARCHITECTURE",
                    "why_included": "standard attention graph baseline",
                    "local_adaptation": "sparse destination attention",
                    "major_difference": "source-faithful local implementation",
                },
                {
                    "method": "temporal_gnn",
                    "category": "CETRA_COMPONENT",
                    "why_included": "test causal temporal value",
                    "local_adaptation": "transaction-as-event native-step predecessor context",
                    "major_difference": "not AMLSim account history",
                },
                {
                    "method": "cetra_motif_elliptic",
                    "category": "ADAPTED_CETRA_METHOD",
                    "why_included": "test portable structural/motif value",
                    "local_adaptation": "availability-masked transaction-node channels",
                    "major_difference": "unsupported relations and heads disabled",
                },
                {
                    "method": "cetra_rare_frozen",
                    "category": "ADAPTED_CETRA_METHOD",
                    "why_included": "test unchanged Phase-8 loss portability",
                    "local_adaptation": "training-only Elliptic weights",
                    "major_difference": "transaction-node target",
                },
                {
                    "method": "cetra_rare_adapted",
                    "category": "ADAPTED_CETRA_METHOD",
                    "why_included": "bounded target-domain loss adaptation",
                    "local_adaptation": "validation-predeclared rarity coefficients",
                    "major_difference": "transaction-node target",
                },
            ],
        },
    )
    print(json.dumps({"status": "PASS", "canonical_results": len(results)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
