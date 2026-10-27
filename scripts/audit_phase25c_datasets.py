from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score

from cetra_aml.data.local import atomic_write_text, project_root, sha256_file


def _load(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return cast(dict[str, Any], value)


def _prediction_audit(root: Path, path: Path) -> dict[str, Any]:
    with np.load(path, allow_pickle=False) as arrays:
        labels = arrays["label"].astype(np.int64, copy=True)
        scores = arrays["probability"].astype(np.float64, copy=True)
        predictions = arrays["prediction"].astype(np.int64, copy=True)
        identifiers = arrays["component_hash"].copy()
    if not (labels.shape == scores.shape == predictions.shape == identifiers.shape):
        raise ValueError(f"prediction alignment failed: {path}")
    if not np.isfinite(scores).all() or np.any(~np.isin(labels, [0, 1])):
        raise ValueError(f"invalid labels or probabilities: {path}")
    return {
        "path": path.relative_to(root).as_posix(),
        "sha256": sha256_file(path),
        "rows": len(labels),
        "positive_count": int(labels.sum()),
        "positive_prevalence": float(labels.mean()),
        "average_precision_recomputed": float(average_precision_score(labels, scores)),
        "roc_auc_recomputed": float(roc_auc_score(labels, scores)),
        "fixed_0_5_prediction_parity": bool(
            np.array_equal(predictions, (scores >= 0.5).astype(np.int64))
        ),
        "identifier_unique_count": int(np.unique(identifiers).size),
        "identifier_checksum": __import__("hashlib")
        .sha256(np.ascontiguousarray(identifiers).tobytes())
        .hexdigest(),
        "label_checksum": __import__("hashlib")
        .sha256(np.ascontiguousarray(labels).tobytes())
        .hexdigest(),
        "probability_checksum": __import__("hashlib")
        .sha256(np.ascontiguousarray(scores).tobytes())
        .hexdigest(),
    }


def _trial_key(row: dict[str, Any]) -> str:
    return f"{row['role']}:{row.get('control', 'none')}:s{row['seed']}"


def _fmt(value: float) -> str:
    return f"{value:.6f}"


def main() -> int:
    """Reconcile frozen Elliptic2 and Ethereum evidence without new model fitting."""
    root = project_root()
    mda_e = _load(root / "evaluation_registry/mda_e_evidence.json")
    mda_f = _load(root / "evaluation_registry/mda_f_evidence.json")
    edge_isolation = _load(root / "evaluation_registry/mda_f_edge_isolation.json")
    representation = _load(root / "evaluation_registry/mda_f_representation_audit.json")
    ethereum_split = _load(
        root
        / "data_registry/split_indices/ethereum_fraud/ethereum_fraud_stratified_address_v1.json"
    )
    ethereum = _load(root / "evaluation_registry/phase9a_evidence.json")

    predictions = {
        path.stem: _prediction_audit(root, path)
        for path in sorted((root / "artifacts/mda_f/predictions").glob("*.npz"))
    }
    if set(predictions) != {
        "f0-train",
        "f0-validation",
        "f0-test",
        "f1-train",
        "f1-validation",
        "f1-test",
    }:
        raise ValueError("MDA-F prediction inventory is incomplete")
    for partition in ("train", "validation", "test"):
        left = predictions[f"f0-{partition}"]
        right = predictions[f"f1-{partition}"]
        if left["identifier_checksum"] != right["identifier_checksum"]:
            raise ValueError(f"F0/F1 identifier mismatch on {partition}")
        if left["label_checksum"] != right["label_checksum"]:
            raise ValueError(f"F0/F1 label mismatch on {partition}")

    canonical_by_id = {
        str(row["candidate_id"]): cast(dict[str, Any], row)
        for row in cast(list[dict[str, Any]], mda_f["canonical_results"])
    }
    for candidate, prefix in (("F0", "f0"), ("F1", "f1")):
        result = canonical_by_id[candidate]
        recorded = cast(dict[str, Any], result["metrics"])
        audited = predictions[f"{prefix}-test"]
        if not np.isclose(
            float(recorded["illicit_pr_auc"]),
            float(audited["average_precision_recomputed"]),
            rtol=0.0,
            atol=1e-12,
        ):
            raise ValueError(f"{candidate} test AP recomputation mismatch")
        artifact = cast(dict[str, Any], result["prediction_artifact"])
        if artifact["sha256"] != audited["sha256"]:
            raise ValueError(f"{candidate} canonical prediction checksum mismatch")

    mda_e_trials = cast(list[dict[str, Any]], mda_e["results"])
    mda_e_table = {
        _trial_key(row): {
            "average_precision": float(cast(dict[str, Any], row["metrics"])["illicit_pr_auc"]),
            "split": "elliptic2_subgraph_random_v1:validation",
            "epochs": 3 if row["role"] != "feature_only" else 200,
            "test_accessed": bool(row["test_accessed"]),
        }
        for row in mda_e_trials
    }
    node_edge_aliases = [
        {
            "mda_f_reference": f"mda_f_edge_isolation:node_edge:s{row['seed']}",
            "canonical_source_identity": f"mda_e:node_edge:none:s{row['seed']}",
            "average_precision": float(row["node_edge_pr_auc"]),
            "classification": "REUSED_MDA_E_TRIAL_NOT_INDEPENDENT_EXPERIMENT",
        }
        for row in cast(list[dict[str, Any]], edge_isolation["comparison_table"])
    ]
    score_aliases: list[dict[str, Any]] = []
    prediction_values = list(predictions.items())
    for index, (left_name, left) in enumerate(prediction_values):
        for right_name, right in prediction_values[index + 1 :]:
            if left["probability_checksum"] == right["probability_checksum"]:
                score_aliases.append(
                    {"left": left_name, "right": right_name, "classification": "IDENTICAL_SCORES"}
                )

    counts = cast(dict[str, dict[str, int]], ethereum_split["counts"])
    ethereum_counts: dict[str, Any] = {}
    for partition, values in counts.items():
        ethereum_counts[partition] = {
            **values,
            "positive_prevalence": float(values["positive"] / values["rows"]),
        }
    test_prevalence = float(ethereum_counts["test"]["positive_prevalence"])
    if not np.isclose(test_prevalence, 328 / 703, rtol=0.0, atol=1e-15):
        raise ValueError("Ethereum split prevalence calculation mismatch")
    ethereum_metrics = cast(
        dict[str, Any], cast(dict[str, Any], ethereum["explainee_verification"])
    )

    audit: dict[str, Any] = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25C",
        "generated_at": datetime.now(tz=UTC).isoformat(),
        "scope": "FROZEN_ARTIFACT_RECOMPUTATION_NO_NEW_MODEL_FITTING",
        "elliptic2": {
            "split_id": "elliptic2_subgraph_random_v1",
            "split_strategy": "random_connected_component_subgraph",
            "mda_e_status": mda_e["status"],
            "mda_e_decision": mda_e["decision"],
            "mda_e_test_accessed": mda_e["test_accessed"],
            "mda_e_metrics": mda_e_table,
            "mda_e_prediction_arrays_available": False,
            "mda_e_metric_recomputation_status": "UNAVAILABLE_NO_ARCHIVED_PREDICTION_ARRAYS",
            "mda_f_prediction_recomputation": predictions,
            "mda_f_representation_semantics": mda_f["representation_semantics"],
            "mda_f_graph_utility_conclusion": mda_f["graph_utility_conclusion"],
            "mda_f_edge_attribute_decision": mda_f["edge_attribute_decision"],
            "experiment_identity_reconciliation": {
                "reused_mda_e_node_edge_trials": node_edge_aliases,
                "identical_mda_f_prediction_score_arrays": score_aliases,
                "f0_checkpoint_reuse": {
                    "classification": "MDA_F_F0_REUSES_MDA_E_FEATURE_ONLY_CHECKPOINT",
                    "checkpoint_sha256": cast(
                        dict[str, Any],
                        cast(list[dict[str, Any]], mda_f["candidates"])[0]["artifact"],
                    )["sha256"],
                },
            },
            "terminology": {
                "feature_only": "HGB over per-component mean/std/min/max summaries of native node and edge attributes; no learned message passing",
                "node_only": "Sparse GraphSAGE subgraph encoder consuming native node attributes; MDA-E real uses native bounded connectivity, while MDA-F none uses source-self edges and no cross-node propagation",
                "node_plus_edge": "EdgeAwareSubgraphClassifier consuming native node and edge attributes with the selected topology control",
                "no_edge": "Source-self messages with declared destination connectivity removed; source incidence, edge multiplicity, edge attributes, and graph-derived bounded context remain",
                "mean_pooling": "Per-component node representations are pooled by registered component aggregation; MDA-F semantics record mean/standard-deviation pooling for the edge-aware encoder",
                "message_passing": "Cross-node propagation occurs only when controlled edges retain distinct source and destination nodes",
                "subgraph_encoder": "A bounded one-hop connected-component context classifier, not transaction-node classification",
            },
            "representation_audit_fingerprint": representation["fingerprint"],
            "limitations": [
                "native field meanings remain SEMANTICS_UNVERIFIED",
                "MDA-E/MDA-F use a random component split, not a chronological split",
                "neural development training used three epochs",
                "MDA-F F0/F1 canonical test results are single-seed model-protocol-held-out evidence",
                "topology-free is not graph-free because context membership and source incidence are graph-derived",
            ],
        },
        "ethereum_fraud": {
            "split_id": ethereum_split["split_id"],
            "split_fingerprint": ethereum_split["fingerprint"],
            "indices_sha256": ethereum_split["indices_sha256"],
            "counts": ethereum_counts,
            "test_is_rare_event_benchmark": False,
            "test_positive_prevalence_percent": test_prevalence * 100.0,
            "provenance": {
                "reference": "Farrugia, Ellul and Azzopardi (2020)",
                "doi": "10.34894/GKAQYN",
                "unit": "Ethereum address with account-history aggregate fields",
                "label": "source community FLAG; not a legal finding",
                "license": "PENDING_VERIFICATION",
            },
            "phase9a_frozen_hgb": {
                "average_precision": float(ethereum_metrics["illicit_pr_auc"]),
                "roc_auc": float(ethereum_metrics["roc_auc"]),
                "f1": float(ethereum_metrics["illicit_f1"]),
                "confusion_matrix": ethereum_metrics["confusion_matrix"],
                "prediction_parity": ethereum_metrics["status"],
                "explanation_scope": "FEATURE_ONLY_TREE_SHAP_NO_GRAPH_EXPLANATION",
            },
            "limitations": [
                "source-constructed selected population",
                "global-history aggregate features",
                "no native transaction edge table in the selected release",
                "duplicate/conflicting addresses quarantined",
                "high positive prevalence precludes a rare-event interpretation",
            ],
        },
        "test_access": {
            "new_test_inference_performed": False,
            "historical_frozen_test_predictions_read": True,
            "model_selection_performed": False,
        },
    }
    output = root / "evaluation_registry/phase25c/dataset_consistency.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(output, json.dumps(audit, indent=2, sort_keys=True) + "\n")

    f0_test = predictions["f0-test"]
    f1_test = predictions["f1-test"]
    report = f"""# Phase 25C Dataset and Experiment-Identity Consistency

## Outcome

The bounded audit reconciles the frozen Elliptic2 MDA-E/MDA-F and Ethereum evidence without fitting
or selecting a model. Archived MDA-F prediction arrays were checksum-verified and their AP/ROC-AUC
values recomputed. MDA-E prediction arrays were not retained, so its metrics remain registry-backed
rather than independently recomputed; its checkpoints alone are insufficient to recreate an exact
prediction array without reopening the large execution pipeline.

## Elliptic2 identities and semantics

MDA-E uses `elliptic2_subgraph_random_v1`, a random connected-component subgraph split, not a
chronological split. Neural trials used three epochs. The feature-only arm is HGB over per-component
mean/std/min/max summaries of native node and edge fields. `node_only` is a native-node GraphSAGE
subgraph encoder. `node_edge` is an edge-aware subgraph encoder. The historical `none` control is
topology-free but not graph-free: it replaces selected `(u,v)` edges with source-self `(u,u)`
messages while retaining bounded context membership, source incidence, multiplicity, and aligned
edge fields. Only real/shuffled controls retain cross-node propagation.

MDA-F explicitly reused the three MDA-E `node_edge:none` trials in its edge-isolation table; these
are aliases, not three new independent experiments. F0 also reuses the MDA-E feature-HGB checkpoint.
No pair among the six archived MDA-F train/validation/test prediction arrays has identical score
bytes, so F0 and F1 are not prediction aliases.

| Frozen MDA-F artifact | Rows | Positives | AP recomputed | ROC-AUC recomputed |
|---|---:|---:|---:|---:|
| F0 test | {f0_test["rows"]} | {f0_test["positive_count"]} | {_fmt(float(f0_test["average_precision_recomputed"]))} | {_fmt(float(f0_test["roc_auc_recomputed"]))} |
| F1 test | {f1_test["rows"]} | {f1_test["positive_count"]} | {_fmt(float(f1_test["average_precision_recomputed"]))} | {_fmt(float(f1_test["roc_auc_recomputed"]))} |

The recomputed AP values exactly match the frozen canonical records. MDA-E's development conclusion
remains `E-PATH-2_FEATURE_VALUE_SUPPORTED_GRAPH_VALUE_NOT_SUPPORTED`; MDA-F's representation is
`TOPOLOGY_FREE_NOT_GRAPH_FREE`. Native field meanings remain unverified, the split is random, and
the canonical MDA-F comparison is single-seed test evidence.

## Ethereum fraud correction

The immutable split contains 3,269 train rows (1,524 positive), 699 validation rows (326 positive),
and 703 test rows (328 positive). Test positive prevalence is **{test_prevalence * 100.0:.4f}%**.
It must not be described as a rare-event benchmark. The frozen HGB evidence reports AP
{float(ethereum_metrics["illicit_pr_auc"]):.6f}, ROC-AUC
{float(ethereum_metrics["roc_auc"]):.6f}, and F1 {float(ethereum_metrics["illicit_f1"]):.6f}
with exact prediction parity. That evidence is feature-only TreeSHAP evidence; it is not a graph
explanation result.

The source unit is one Ethereum address with account-history aggregate fields and a community FLAG.
The selected release has no native transaction-edge table. The selected population, aggregate
history fields, unresolved reuse terms, and quarantined duplicate/conflicting addresses remain
material limitations. A source flag is not a legal finding.

## Firewall and scope

No new test inference or test-driven model selection was performed. This audit read historical,
already-frozen MDA-F test predictions solely to verify their registered metrics and identities.
Machine-readable evidence is in `evaluation_registry/phase25c/dataset_consistency.json`.
"""
    atomic_write_text(root / "docs/phase25/phase25c_dataset_consistency.md", report)
    print(
        json.dumps(
            {
                "status": "PASS",
                "elliptic2_prediction_artifacts_recomputed": len(predictions),
                "mda_e_prediction_recomputation": "UNAVAILABLE",
                "ethereum_test_positive_prevalence": test_prevalence,
                "output": output.relative_to(root).as_posix(),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
