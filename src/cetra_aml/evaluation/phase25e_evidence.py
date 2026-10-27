"""Phase 25E evidence consolidation without new fitting or test access."""

from __future__ import annotations

import json
import statistics
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import numpy as np
import numpy.typing as npt
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score

from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.knowledge.human_annotation import package, raw_records
from cetra_aml.schema_validation import validate_record

FloatArray = npt.NDArray[np.float64]
IntArray = npt.NDArray[np.int64]
REGISTRY_ROOT = Path("evaluation_registry/phase25e")
PRIVATE_EXPORT = Path("data/knowledge/phase25e_annotation_package")


def _read(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return cast(dict[str, Any], value)


def _mean(values: Sequence[float]) -> float:
    return float(statistics.fmean(values))


def _sd(values: Sequence[float]) -> float:
    return float(statistics.stdev(values)) if len(values) > 1 else 0.0


def _record(kind: str, status: str, payload: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "schema_version": "1.0.0",
        "phase": "PHASE_25E",
        "artifact_type": kind,
        "status": status,
        "generated_at": datetime.now(tz=UTC).isoformat(),
        "test_partition_accessed": False,
        "evidence_classification": "exploratory_development_only",
        "payload": dict(payload),
        "source_fingerprints": {},
        "limitations": [
            "No locked test indices or labels were loaded.",
            "Graph cases sharing context are not assumed independent.",
            "Incomplete human judgments are progress evidence only, never qrels.",
        ],
    }


def consolidate_explainability(source: Mapping[str, Any]) -> dict[str, Any]:
    """Independently recompute the frozen 20-case GraphSAGE diagnostics."""
    payload = cast(Mapping[str, Any], source["payload"])
    cases = cast(list[dict[str, Any]], payload["cases"])
    if len(cases) != 20:
        raise ValueError("expected the frozen 20-case explanation set")
    deletion = [
        float(x["edge_occlusion"]["deletion_fidelity_absolute_probability_change"]) for x in cases
    ]
    random = [float(x["edge_occlusion"]["random_deletion_fidelity_mean"]) for x in cases]
    insertion = [
        float(x["edge_occlusion"]["insertion_fidelity_absolute_probability_change_from_no_edges"])
        for x in cases
    ]
    perturbation = [float(x["edge_occlusion"]["perturbation_top_k_jaccard"]) for x in cases]
    cross_seed = [float(x["edge_occlusion"]["seed_101_vs_13_top_k_jaccard"]) for x in cases]
    sparsity = [float(x["edge_occlusion"]["sparsity_fraction"]) for x in cases]
    advantage = [actual - baseline for actual, baseline in zip(deletion, random, strict=True)]
    recomputed = {
        "deletion_fidelity_mean": _mean(deletion),
        "random_deletion_fidelity_mean": _mean(random),
        "deletion_fidelity_advantage_over_random": _mean(advantage),
        "insertion_fidelity_mean": _mean(insertion),
        "reported_edge_sparsity_fraction_mean": _mean(sparsity),
        "perturbation_top_k_jaccard_mean": _mean(perturbation),
        "seed_top_k_jaccard_mean": _mean(cross_seed),
        "maximum_exactness_error": max(
            float(x["bounded_receptive_field_exactness_error"]) for x in cases
        ),
    }
    registered = cast(Mapping[str, Any], payload["aggregate"])
    max_delta = max(abs(float(registered[key]) - value) for key, value in recomputed.items())
    cohorts: dict[str, list[float]] = defaultdict(list)
    for case, value in zip(cases, advantage, strict=True):
        cohorts[str(case["cohort"])].append(value)
    descriptive = {
        "sample_standard_deviation": _sd(advantage),
        "median": float(statistics.median(advantage)),
        "minimum": min(advantage),
        "maximum": max(advantage),
        "positive_case_count": sum(value > 0 for value in advantage),
        "zero_case_count": sum(value == 0 for value in advantage),
        "negative_case_count": sum(value < 0 for value in advantage),
        "cohort_means": {key: _mean(values) for key, values in sorted(cohorts.items())},
        "interpretation": "Descriptive only; selected cases and overlapping graph context preclude independent-sample inference.",
    }
    return _record(
        "phase25e_explainability_evidence",
        "PASS_BOUNDED_MODEL_SENSITIVITY",
        {
            "explainee": payload["explainee"],
            "comparison_seed_model": payload["comparison_seed_model"],
            "case_count": len(cases),
            "cohort_counts": dict(sorted(Counter(str(x["cohort"]) for x in cases).items())),
            "recomputed": recomputed,
            "maximum_registered_recomputation_delta": max_delta,
            "case_level_deletion_advantage": descriptive,
            "interpretation": "Occlusion measures checkpoint sensitivity, not causal money-laundering explanations.",
        },
    )


def _scores(scores: FloatArray, labels: IntArray) -> dict[str, Any]:
    unique, counts = np.unique(scores, return_counts=True)
    positives, negatives = scores[labels == 1], scores[labels == 0]
    return {
        "unique_score_count": int(unique.size),
        "largest_tie_count": int(counts.max()),
        "largest_tie_fraction": float(counts.max() / scores.size),
        "zero_score_count": int(np.count_nonzero(scores == 0)),
        "one_score_count": int(np.count_nonzero(scores == 1)),
        "predicted_positive_count_at_0_5": int(np.count_nonzero(scores >= 0.5)),
        "positive_score_mean": float(np.mean(positives)),
        "positive_score_median": float(np.median(positives)),
        "negative_score_mean": float(np.mean(negatives)),
        "negative_score_median": float(np.median(negatives)),
        "average_precision": float(average_precision_score(labels, scores)),
        "roc_auc": float(roc_auc_score(labels, scores)),
        "brier": float(brier_score_loss(labels, scores)),
    }


def consolidate_operational(
    calibration_source: Mapping[str, Any], subgraph_source: Mapping[str, Any], root: Path
) -> dict[str, Any]:
    """Recompute class-sensitive calibration diagnostics and retain shortcut limits."""
    calibration = cast(Mapping[str, Any], calibration_source["payload"])
    rows: list[dict[str, Any]] = []
    for seed in cast(list[dict[str, Any]], calibration["per_seed"]):
        artifact = cast(Mapping[str, Any], seed["calibrated_predictions"])
        path = root / str(artifact["path"])
        if sha256_file(path) != artifact["sha256"]:
            raise ValueError(f"prediction checksum mismatch: {path}")
        with np.load(path, allow_pickle=False) as arrays:
            labels = np.asarray(arrays["label"], dtype=np.int64)
            raw = np.asarray(arrays["original_probability"], dtype=np.float64)
            calibrated = np.asarray(arrays["calibrated_probability"], dtype=np.float64)
        prevalence = float(np.mean(labels))
        constant = np.full(labels.size, prevalence, dtype=np.float64)
        rows.append(
            {
                "seed": int(seed["seed"]),
                "experiment_id": seed["experiment_id"],
                "population": int(labels.size),
                "positive_count": int(np.sum(labels)),
                "prevalence": prevalence,
                "selected_method": seed["selected_method"],
                "raw": _scores(raw, labels),
                "calibrated": _scores(calibrated, labels),
                "constant_prevalence_reference": {
                    "score": prevalence,
                    "average_precision": prevalence,
                    "roc_auc": 0.5,
                    "brier": float(brier_score_loss(labels, constant)),
                    "ece_when_evaluated_on_same_population": 0.0,
                    "predicted_positive_count_at_0_5": 0,
                    "warning": "Illustrative non-discriminating reference, not a fitted comparator.",
                },
                "registered_alert_budgets": seed["calibrated_late_validation"]["alert_budgets"],
                "prediction_artifact": artifact,
            }
        )
    subgraph = cast(Mapping[str, Any], subgraph_source["payload"])
    interpretation = cast(Mapping[str, Any], subgraph["interpretation"])
    return _record(
        "phase25e_operational_validity",
        "PASS_WITH_OPERATIONAL_LIMITATIONS",
        {
            "calibration": {
                "partition_policy": calibration["partition_policy"],
                "per_seed": rows,
                "aggregate": {
                    "calibrated_brier_mean_recomputed": _mean(
                        [float(x["calibrated"]["brier"]) for x in rows]
                    ),
                    "constant_prevalence_brier_mean": _mean(
                        [float(x["constant_prevalence_reference"]["brier"]) for x in rows]
                    ),
                    "calibrated_unique_score_counts": [
                        int(x["calibrated"]["unique_score_count"]) for x in rows
                    ],
                    "selected_method_counts": dict(
                        sorted(Counter(str(x["selected_method"]) for x in rows).items())
                    ),
                },
                "interpretation": "Low global ECE is majority-sensitive; report ranking, alert budgets, minority support, class-conditional scores, and isotonic ties.",
                "new_extended_models_require_new_calibrators": True,
            },
            "subgraph": {
                "classification": interpretation["classification"],
                "population": subgraph["population"],
                "overlap": subgraph["overlap"],
                "simple_diagnostic_baselines": subgraph["simple_diagnostic_baselines"],
                "direct_model_input_label_leakage_found": interpretation[
                    "direct_model_input_label_leakage_found"
                ],
                "real_world_detection_evidence": interpretation[
                    "near_perfect_ap_is_real_world_detection_evidence"
                ],
            },
        },
    )


def annotation_progress(root: Path) -> dict[str, Any]:
    """Validate the sealed package and return counts, never judgment values."""
    protocol, items = package(root)
    counts = {
        reviewer: len(raw_records(reviewer, items, protocol, root, complete=False))
        for reviewer in ("ANN_A", "ANN_B")
    }
    return {
        "protocol_fingerprint": protocol["fingerprint"],
        "sealed_candidate_count": len(items),
        "per_annotator_completed": counts,
        "required_per_annotator": len(items),
        "two_complete_independent_annotators": all(
            value == len(items) for value in counts.values()
        ),
        "judgments_used_for_metrics": 0,
    }


def export_blank_package(root: Path) -> dict[str, Any]:
    """Regenerate a local-only blank template containing actual blinded passages."""
    protocol, items = package(root)
    export_root = root / PRIVATE_EXPORT
    export_root.mkdir(parents=True, exist_ok=True)
    output = export_root / "blinded_annotation_template.jsonl"
    lines = []
    for item in items:
        lines.append(
            json.dumps(
                {
                    "candidate_id": item["candidate_id"],
                    "query_id": item["query_id"],
                    "query_text": item["query_text"],
                    "passage_identifier": item["candidate_id"],
                    "passage_text": item["evidence_text"],
                    "source_identifier": item["source_title"],
                    "source_authority": item["source_authority"],
                    "reviewer_identifier": "",
                    "judgment": None,
                    "disagreement_notes": "",
                },
                ensure_ascii=False,
                sort_keys=True,
            )
        )
    atomic_write_text(output, "\n".join(lines) + "\n")
    readme = export_root / "README.md"
    atomic_write_text(
        readme,
        """# Phase 25E blinded retrieval annotation package

Use the append-only validated workflow, not direct template editing:

`python scripts/annotate_phase16.py --annotator ANN_A`

`python scripts/annotate_phase16.py --annotator ANN_B`

Scale: 0 not relevant; 1 related context; 2 relevant; 3 highly relevant; X only for a
rendering/context failure. Two distinct humans complete every item independently. Method
identity and retrieval scores are absent. Do not calculate effectiveness until both files
pass validation, agreement, adjudication, and frozen-qrel gates.
""",
    )
    return {
        "status": "BLANK_PACKAGE_READY_HUMAN_JUDGMENTS_INCOMPLETE",
        "path": output.relative_to(root).as_posix(),
        "sha256": sha256_file(output),
        "bytes": output.stat().st_size,
        "candidate_count": len(items),
        "protocol_fingerprint": protocol["fingerprint"],
        "method_identity_exposed": False,
        "retrieval_scores_exposed": False,
        "contains_judgments": False,
        "rights_boundary": "LOCAL_ONLY_DO_NOT_COMMIT_PASSAGE_TEXT",
    }


def consolidate_retrieval(source: Mapping[str, Any], root: Path) -> dict[str, Any]:
    """Preserve retrieval lineage while leaving effectiveness and grounding blocked."""
    payload = cast(Mapping[str, Any], source["payload"])
    progress = annotation_progress(root)
    generation = cast(Mapping[str, Any], payload["generation"])
    if int(generation["real_outputs_received"]) != 0:
        raise ValueError("unexpected real report in Phase 25D source")
    status = (
        "ANNOTATIONS_COMPLETE_REQUIRES_ADJUDICATION_AND_FROZEN_QRELS"
        if progress["two_complete_independent_annotators"]
        else "BLOCKED_INCOMPLETE_HUMAN_QRELS_AND_ZERO_REAL_REPORTS"
    )
    return _record(
        "phase25e_retrieval_and_grounding",
        status,
        {
            "retrieval_execution": payload["retrieval_execution"],
            "human_annotation": progress,
            "blank_annotation_package": export_blank_package(root),
            "effectiveness": {
                "status": "BLOCKED_NO_COMPLETE_ADJUDICATED_QRELS",
                "precision_at_k": None,
                "mrr": None,
                "ndcg_at_k": None,
                "recall_at_k": None,
                "partial_single_reviewer_labels_used": False,
            },
            "generation": generation,
            "grounding": payload["grounding"],
            "interpretation": "Structural citation lineage is not semantic claim support; zero real reports leave grounding unavailable.",
        },
    )


def _write_json(path: Path, value: object) -> None:
    atomic_write_text(path, json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def _write_docs(
    root: Path,
    explanation: Mapping[str, Any],
    operational: Mapping[str, Any],
    retrieval: Mapping[str, Any],
) -> None:
    ep = cast(Mapping[str, Any], explanation["payload"])
    er = cast(Mapping[str, Any], ep["recomputed"])
    ad = cast(Mapping[str, Any], ep["case_level_deletion_advantage"])
    op = cast(Mapping[str, Any], operational["payload"])
    ca = cast(Mapping[str, Any], cast(Mapping[str, Any], op["calibration"])["aggregate"])
    sg = cast(Mapping[str, Any], op["subgraph"])
    rp = cast(Mapping[str, Any], retrieval["payload"])
    an = cast(Mapping[str, Any], rp["human_annotation"])
    ex = cast(Mapping[str, Any], rp["retrieval_execution"])
    gen = cast(Mapping[str, Any], rp["generation"])
    grd = cast(Mapping[str, Any], rp["grounding"])
    docs = root / "docs/phase25"
    atomic_write_text(
        docs / "phase25e_explainability_evidence.md",
        f"""# Phase 25E Explainability Evidence

Status: `{explanation["status"]}`. The frozen 20 real-edge GraphSAGE validation cases
independently recompute to deletion fidelity {er["deletion_fidelity_mean"]:.6f}, random
same-size fidelity {er["random_deletion_fidelity_mean"]:.6f}, and advantage
{er["deletion_fidelity_advantage_over_random"]:.6f}. Insertion fidelity is
{er["insertion_fidelity_mean"]:.6f}; perturbation and cross-seed top-k Jaccard are
{er["perturbation_top_k_jaccard_mean"]:.6f} and {er["seed_top_k_jaccard_mean"]:.6f}.
Maximum aggregate recomputation delta is {ep["maximum_registered_recomputation_delta"]:.3g}.

The deletion advantage has sample SD {ad["sample_standard_deviation"]:.6f}, median
{ad["median"]:.6f}, range [{ad["minimum"]:.6f}, {ad["maximum"]:.6f}], and is positive in
only {ad["positive_case_count"]}/20 cases (zero in {ad["zero_case_count"]}/20). Tiny
contexts make same-size randomized deletion identical in most cases. This mean advantage
is therefore not case-stable superiority evidence. Cases may share graph context and were
selected by confusion cohort, so no independent-sample inference is made.

Occlusion measures checkpoint-bound model sensitivity, not causal laundering behavior.
Anonymous Elliptic features prevent semantic feature attribution.
""",
    )
    atomic_write_text(
        docs / "phase25e_operational_validity.md",
        f"""# Phase 25E Calibration and Subgraph Operational Validity

Status: `{operational["status"]}`. Five checksum-verified late-validation artifacts each
contain 79,203 rows and 125 positives (prevalence 0.001578). Mean calibrated Brier is
{ca["calibrated_brier_mean_recomputed"]:.6f}; a non-discriminating constant-prevalence
reference is {ca["constant_prevalence_brier_mean"]:.6f} and also has zero ECE on this same
population by construction. Its AP equals prevalence and ROC-AUC is 0.5. Low aggregate
ECE alone therefore cannot establish positive-class probability reliability.

The isotonic outputs contain only {ca["calibrated_unique_score_counts"]} unique values by
seed, versus tens of thousands of raw scores. Report tie support, ranking, alert-budget
precision/recall, minority support, and class-conditional scores with ECE. New extended
checkpoints require new, separately validated calibrators.

The subgraph task remains `{sg["classification"]}`. Simple accessible-tensor and
size/time baselines approach or reach AP 1.0. Transaction overlap is zero, but account
overlap is {sg["overlap"]["train_validation_account_overlap"]}; entity-disjoint
generalization is not claimed. No direct label field entered the tensor, yet construction
and label semantics make near-perfect AP unsuitable as real-world laundering evidence.
""",
    )
    atomic_write_text(
        docs / "phase25e_retrieval_and_grounding.md",
        f"""# Phase 25E Retrieval and Grounding

Status: `{retrieval["status"]}`. The frozen run has {ex["query_count"]} queries,
{ex["record_count"]} method runs, {ex["retrieved_hit_count"]} hits,
{ex["unique_chunk_count"]} unique chunks and {ex["unique_source_count"]} sources;
structural citation lineage is {ex["citation_lineage_structural_rate"]:.6f}.

The sealed blinded package has {an["sealed_candidate_count"]} candidates. Validated
progress is ANN_A={an["per_annotator_completed"]["ANN_A"]} and
ANN_B={an["per_annotator_completed"]["ANN_B"]} of {an["required_per_annotator"]} each.
Incomplete single-reviewer labels are not qrels and were not used for metrics. A local-only
blank export with actual passages, reviewer/judgment fields and method/score blinding is
checksum-registered; passage text stays outside committed registries for rights reasons.

Six canonical cases produced {gen["real_outputs_received"]} real reports. The local
diagnostic is `{gen["local_confirmed_diagnostic_error"]}`; no authorized API credential/
rights configuration exists. No fixture was relabeled as genuine output. Semantic
grounding remains `{grd["semantic_support_verification"]}`. Structural validity is not
semantic support.
""",
    )


def build_phase25e_evidence(root: Path | None = None) -> dict[str, dict[str, Any]]:
    """Build the Phase 25E evidence package from frozen Phase 25D inputs."""
    resolved = project_root() if root is None else root
    paths = {
        "explain": resolved / "evaluation_registry/phase25d/graph_explainability.json",
        "calibration": resolved / "evaluation_registry/phase25d/calibration_and_decisions.json",
        "subgraph": resolved / "evaluation_registry/phase25d/subgraph_integrity_audit.json",
        "retrieval": resolved / "evaluation_registry/phase25d/retrieval_and_rag.json",
    }
    explanation = consolidate_explainability(_read(paths["explain"]))
    operational = consolidate_operational(
        _read(paths["calibration"]), _read(paths["subgraph"]), resolved
    )
    retrieval = consolidate_retrieval(_read(paths["retrieval"]), resolved)
    fingerprints = {
        path.relative_to(resolved).as_posix(): sha256_file(path) for path in paths.values()
    }
    for record in (explanation, operational, retrieval):
        record["source_fingerprints"] = fingerprints
        validate_record(record, "phase25e_evidence")
    registry = resolved / REGISTRY_ROOT
    registry.mkdir(parents=True, exist_ok=True)
    _write_json(registry / "explainability_evidence.json", explanation)
    _write_json(registry / "operational_validity.json", operational)
    _write_json(registry / "retrieval_and_grounding.json", retrieval)
    annotation_manifest = _record(
        "phase25e_annotation_package_manifest",
        "BLANK_PACKAGE_READY_HUMAN_JUDGMENTS_INCOMPLETE",
        cast(Mapping[str, Any], retrieval["payload"])["blank_annotation_package"],
    )
    annotation_manifest["source_fingerprints"] = fingerprints
    validate_record(annotation_manifest, "phase25e_evidence")
    _write_json(registry / "annotation_package_manifest.json", annotation_manifest)
    _write_docs(resolved, explanation, operational, retrieval)
    return {
        "explainability": explanation,
        "operational_validity": operational,
        "retrieval_and_grounding": retrieval,
    }
