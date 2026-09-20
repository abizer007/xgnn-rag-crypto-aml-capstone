"""Render the MDA-F research handoff from persisted evidence; never run inference."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cetra_aml.data.local import atomic_write_text  # noqa: E402


def read(name: str) -> Any:
    """Read a JSON or YAML evidence artifact."""
    path = ROOT / "evaluation_registry" / name
    return (
        json.loads(path.read_text()) if path.suffix == ".json" else yaml.safe_load(path.read_text())
    )


def table(headers: list[str], rows: list[list[Any]]) -> str:
    """Render a compact Markdown evidence table."""

    def cell(value: Any) -> str:
        return f"{value:.6f}" if isinstance(value, float) else str(value)

    return "\n".join(
        [
            "| " + " | ".join(headers) + " |",
            "| " + " | ".join("---" for _ in headers) + " |",
            *["| " + " | ".join(cell(value) for value in row) + " |" for row in rows],
        ]
    )


def main() -> int:
    """Build documentation only from completed MDA-F machine evidence."""
    e = read("mda_f_evidence.json")
    edge = read("mda_f_edge_isolation.json")
    concentration = read("mda_f_predictive_concentration.json")
    frozen = read("mda_f_frozen_configs.yaml")
    firewall = read("mda_f_test_firewall.yaml")
    result_table = table(
        [
            "Method",
            "Validation reference AP",
            "Test AP",
            "PR lift",
            "ROC-AUC",
            "Precision",
            "Recall",
            "F1",
            "F2",
            "MCC",
            "Balanced accuracy",
            "Specificity",
            "Alerts",
            "Alert fraction",
            "Inference s",
            "Peak VRAM bytes",
        ],
        [
            [
                r["scientific_display_name"],
                e["development_references"][r["candidate_id"]]["pr_auc"],
                *[
                    r["metrics"][key]
                    for key in (
                        "illicit_pr_auc",
                        "pr_lift_over_prevalence",
                        "roc_auc",
                        "precision",
                        "recall",
                        "illicit_f1",
                        "f2",
                        "mcc",
                        "balanced_accuracy",
                        "specificity",
                        "positive_prediction_count",
                    )
                ],
                r["metrics"]["positive_prediction_count"] / r["prediction_artifact"]["rows"],
                r["runtime"]["inference_seconds"],
                r["runtime"]["peak_allocated_vram_bytes"],
            ]
            for r in e["canonical_results"]
        ],
    )
    edge_table = table(
        [
            "Seed",
            "Node-only AP",
            "Node+edge AP",
            "Absolute delta",
            "Relative delta",
            "ROC delta",
            "F1 delta",
            "MCC delta",
        ],
        [
            [
                r[key]
                for key in (
                    "seed",
                    "node_only_pr_auc",
                    "node_edge_pr_auc",
                    "absolute_pr_auc_delta",
                    "relative_pr_auc_delta",
                    "roc_auc_delta",
                    "f1_delta",
                    "mcc_delta",
                )
            ]
            for r in edge["comparison_table"]
        ],
    )
    shortcut_table = table(
        [
            "Feature",
            "Family",
            "Semantics",
            "Univariate AP",
            "ROC-AUC",
            "Missingness",
            "Direct proxy risk",
            "Identifier",
            "Model input",
        ],
        [
            [
                r["feature_id"],
                r["source_family"],
                r["semantics_status"],
                r["univariate_pr_auc"],
                r["univariate_roc_auc"],
                r["missingness"],
                r["direct_proxy_risk"],
                False,
                True,
            ]
            for r in sorted(
                concentration["univariate_features"],
                key=lambda r: r["univariate_pr_auc"],
                reverse=True,
            )[:10]
        ],
    )
    topk = table(
        ["View", "Fields", "Validation AP", "Validation ROC-AUC", "Training s"],
        [
            [
                r["view"],
                r["feature_count"],
                r["validation_pr_auc"],
                r["validation_roc_auc"],
                r["training_seconds"],
            ]
            for r in concentration["top_k_diagnostics"]
        ],
    )
    provenance = f"""# MDA-F feature provenance audit

## 1. Native source-field inventory

43 node fields and 95 edge fields, each named feat#N, remain anonymized.
The complete native inventory is in mda_e_elliptic2_feature_registry.yaml.
The 552 mean/std/min/max context summary fields become 551 model inputs after train-only
constant exclusion. The complete model-input audit is in mda_f_predictive_concentration.json,
including raw and processed indices, variance, missingness, and class-conditioned medians.

## 2. Identifier exclusion

clId, clId1, clId2, txId, ccId, source-row and partition indices are not numeric feature columns.
IDs still select and order context upstream. Source-edge association remains a model input
to the self-message implementation; calling it fully graph-free would be inaccurate.

## 3. Label exclusion

ccLabel is read for supervision/evaluation only. Neither encoder forward signature receives
labels. The feature builders select the explicit feat#N columns; packed arrays contain no labels.

## 4. Split-metadata exclusion

Partition membership selects rows for fitting and scoring; it is not a model feature.
Train-only fitted imputation/scaling is retained unchanged for validation and test.

## 5. Context-derived features

One-hop selection, at most 16 added nodes and 64 edges, precedes summary aggregation.
Source topology and deterministic ID ordering can therefore influence selected membership.

## 6. Anonymous fields

NO_DIRECT_KNOWN_PROXY_FOUND is the bounded audit conclusion. It does not establish
complete semantic safety. SEMANTIC_PROVENANCE_UNRESOLVED remains visible.

## 7. Univariate predictive concentration

Direction was derived from training ROC-AUC; ranking and diagnostics use validation only.
The strongest monotonic univariate AP is below the preregistered 0.20 flag threshold.

{shortcut_table}

## 8. Top-k concentration

{topk}

## 9. Potential shortcut findings

Finding: {concentration["finding"]}. Top-1 and top-5 fail to recover 90% of all-feature AP.
Top-25 retains substantial performance, and removing top-5 also retains substantial signal.
This characterizes the HGB summary representation, not a complete neural attribution audit.
No feature was removed from a canonical model in response to these diagnostics.

## 10. Publication limitations

Unknown feature semantics, deterministic context selection, potential dataset construction
bias, same-family component splitting, and pending dataset terms remain unresolved.
No claim that no shortcut exists, no causal interpretation, and no significance test is made.
"""
    atomic_write_text(ROOT / "docs/mda_f_feature_provenance_audit.md", provenance)
    sections = [
        (
            "1. Status and scientific purpose",
            f"Status: {e['status']}. Decision: {e['decision']}. MDA-F confirms an existing native/context representation outside P001-P200. This is the final predictive confirmation before governance.",
        ),
        (
            "2. Why topology rescue ended after MDA-E",
            "GRAPH_VALUE_NOT_SUPPORTED remains authoritative. Real minus no-edge AP was negative in all three MDA-E seeds. No real or shuffled topology model was run in MDA-F.",
        ),
        (
            "3. Exact meaning of topology-free",
            "The selected F1 is SparseSubgraphClassifier under source-self-edge control. It consumes native node fields and component/context membership, plus source incidence through the self-message presence mask. It ignores native edge values, original destinations, core masks, labels and numeric component IDs in forward. Mean/std pooling feeds the existing head. See mda_f_topology_free_semantics.md for the node+edge audit and residual graph-derived inputs. The node-only self-neighbor mean equals the node state where a selected outgoing edge exists; multiplicity cancels except floating-point effects. Arbitrary source reassignment is not an invariance claim.",
        ),
        (
            "4. Data and artifact lineage",
            f"Index: {frozen['index_fingerprint']}\n\nContext: {frozen['context_fingerprint']}\n\nPacked: {frozen['packed_cache_fingerprint']}\n\nPreprocessing: {frozen['preprocessing_fingerprint']}. Existing artifacts were reused; no index, incidence or context rebuild was performed. Neural data path: BOUNDED_CONTEXT_GLOBAL_MEMMAP.",
        ),
        (
            "5. Test-exposure audit",
            "MODEL_PROTOCOL_HELD_OUT. MDA-D evaluated the same immutable component split using core-only representations without MDA-E native attributes/context. Its failure motivated later native activation. Thus the dataset test was previously exposed at model/aggregate level; the native protocol was developed without its test metrics. See mda_f_test_exposure_audit.yaml.",
        ),
        (
            "6. Representation reachability audit",
            "Node and edge perturbations change the audited node+edge fixture logit; changing original targets does not. Source reassignment changes the logit. The selected node-only CPU/CUDA fixture tests node reachability, target invariance, role-mask exclusion and optimizer tensor placement. Adam moment tensors reside on CUDA; its non-capturable scalar step counter may reside on CPU and is not a fallback computation.",
        ),
        (
            "7. Feature provenance audit",
            "NO_DIRECT_KNOWN_PROXY_FOUND, with SEMANTIC_PROVENANCE_UNRESOLVED. Read the feature provenance report for inventory and exclusions. Anonymized native fields cannot be certified free of latent annotation or dataset construction signals.",
        ),
        (
            "8. Shortcut/concentration audit",
            topk
            + "\n\n"
            + concentration["finding"]
            + ". All diagnostics used train/validation only; no model input was selected using test.",
        ),
        (
            "9. Edge-attribute isolation",
            edge_table
            + "\n\nDecision: "
            + edge["decision"]
            + ".\n\n"
            + json.dumps(edge["aggregate"], indent=2)
            + "\n\nThree positive deltas missed the 5% median relative floor. Existing node-only and edge-aware classes differ in parameterization, so the comparison is not a strictly architecture-matched causal attribution of edge features.",
        ),
        (
            "10. Development model selection",
            "The preregistered fallback selected node-only F1 because the edge-value materiality gate failed. Canonical seed is 42, never the highest-scoring seed. Its validation reference is the median over seeds 42, 123 and 3407.",
        ),
        (
            "11. Frozen configurations",
            table(
                ["ID", "Class", "Config fingerprint", "Checkpoint fingerprint", "Seed"],
                [
                    [
                        r["candidate_id"],
                        r["implementation_model_class"],
                        r["configuration_fingerprint"],
                        r["artifact"]["sha256"],
                        r["configuration"]["seed"],
                    ]
                    for r in frozen["candidates"]
                ],
            )
            + "\n\nFreeze timestamp: "
            + frozen["freeze_timestamp"]
            + ". HGB: 200 iterations, LR .08, 31 leaves, L2 1, balanced class weighting. F1: hidden 48, two layers, three epochs, batch 1024, LR .001, dropout .1, FP32, Adam and train-derived positive class weight.",
        ),
        (
            "12. Test firewall",
            f"{firewall['status']}; FROZEN before access; two reservations, each executed once; pre-freeze native test access false; zero invalidations. Persisted reservations reject duplicate test inference.",
        ),
        (
            "13. Canonical HGB result",
            result_table
            + "\n\nBoth models use bounded context and node attributes; F0 also uses native edge summaries. Neither uses cross-node message passing. All probabilities are uncalibrated. Full confusion matrices, support and probability summaries are in the two canonical result JSONs.",
        ),
        (
            "14. Canonical topology-free result",
            "F1 results appear alongside F0 above. See mda_f_f1_canonical_result.json for all metrics and resource records. F1 uses no edge attribute values; source incidence remains available through self-message presence.",
        ),
        (
            "15. Generalization gap",
            table(
                ["Model", "Validation AP", "Test minus validation", "Retention"],
                [
                    [k, r["pr_auc"], r["test_minus_development"], r["retention"]]
                    for k, r in e["development_references"].items()
                ],
            )
            + "\n\nOnly raw gaps are reported; no post-test generalization categories were invented.",
        ),
        (
            "16. Cross-dataset interpretation",
            "Elliptic: transaction target, historical feature-first evidence. Ethereum: account target, HGB supported. Elliptic2: component target, this confirmation. AMLSim: synthetic transaction/alert tasks, historically stronger graph ranking. Metrics and label semantics are not averaged. See mda_f_cross_dataset_evidence.yaml.",
        ),
        (
            "17. Research hypotheses",
            table(["Hypothesis", "Status"], [[k, v] for k, v in e["hypothesis_statuses"].items()]),
        ),
        (
            "18. Research claims",
            "See research_claims_mda_f.yaml. Claims are restricted to single-seed confirmation and three-seed development. There is no architecture novelty, causal, universal graph-failure, or final statistical inference claim.",
        ),
        (
            "19. Limitations",
            "Random component split; same dataset family; MDA-D prior test exposure; native protocol selected without native test metrics; single canonical seed; three development seeds; unresolved native semantics and dataset terms; parameterization differences in isolation comparison; validation reuse for model selection; no OOF protocol, final significance, calibration, human explanation evaluation, or causal claims.",
        ),
        (
            "20. Phase 11 eligibility",
            table(
                ["Model", "Eligibility"],
                [[k, v["status"]] for k, v in e["phase11_eligibility"].items()],
            )
            + "\n\nTrain predictions are in-sample and unsuitable for calibration fitting. Validation predictions are out-of-fit but were used for development selection; disclose this reuse. Test predictions are assessment only. OOF predictions are unavailable. Phase 11 must freeze its own calibration protocol before final assessment.",
        ),
        (
            "21. F-PATH decision",
            e["decision"]
            + ". Phase 11 should evaluate Platt and isotonic calibration, calibration quality, uncertainty, abstention and capacity-aware thresholds for eligible detectors. Phase 9B stays closed and Phase 10 deferred. No Phase 11 code was executed.",
        ),
        (
            "22. Compute",
            "```json\n"
            + json.dumps(e["compute"], indent=2)
            + "\n```\n\nRTX 4050 Laptop GPU, driver 592.82, PyTorch 2.8.0+cu128, CUDA runtime 12.8. Three new neural training runs; three MDA-E node+edge trials reused. CPU concentration runtime: "
            + str(concentration["runtime_seconds"])
            + " seconds. The main evidence compute peaks above cover canonical inference only. The full compute audit records development peaks of 145356800 allocated and 165675008 reserved bytes; measured stage time totals 252.314 seconds. Whole-sprint wall time, peak RAM, per-run start timestamps, and score-export time were not recorded and remain UNKNOWN, not estimates. Initial module startup on the resumed host was slow; human interruption time is excluded from compute totals. See evaluation_registry/mda_f_compute_audit.json and the 12 schema-valid experiment records.",
        ),
        (
            "23. Verification and reproduction",
            "See mda_f_verification.md for exact commands and observed results. Clean clone: Python 3.11, install -e .[dev,phase4,phase5,phase6,phase7,phase8,explainability], then pytest and validators. Real reproduction additionally requires lawful checksum-matching source data, immutable split artifacts, MDA-E caches and checkpoints. Run audit-representation, audit-provenance, edge-isolation, freeze, test using scripts/run_mda_f.py, in that order. Existing completed commands reuse evidence; duplicate inference is rejected. No raw data or checkpoints are committed.\n\nLedger: 40 complete, 4 partial, 156 planned, 200 total. Registered datasets remain the existing 11; none added. Repository additions live under configs/models/mda_f, src/cetra_aml/evaluation, schemas, scripts, tests, evaluation_registry and docs. Phase 1 itself implemented contracts only: no real data integration, training, retrieval index, generated investigation report or dashboard. Later phases provide the existing research implementations.",
        ),
    ]
    report = (
        "# MDA-F confirmation report\n\n"
        + "\n\n".join(f"## {heading}\n\n{body}" for heading, body in sections)
        + "\n"
    )
    atomic_write_text(ROOT / "docs/mda_f_report.md", report)
    print("Rendered MDA-F report and feature provenance report from persisted evidence")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
