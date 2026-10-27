from __future__ import annotations

import json
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import numpy as np
import numpy.typing as npt
import yaml
from sklearn.metrics import average_precision_score, confusion_matrix, f1_score, roc_auc_score

from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.evaluation.phase25 import validation_metrics

SEEDS = (13, 29, 42, 71, 101)
PRIMARY_VARIANTS = ("full", "without_relation", "temporal_only")
SECONDARY_VARIANTS = ("without_motif", "without_auxiliary_losses")
RARE_LOSSES = ("bce", "inverse_frequency_bce", "cetra_rare")
FloatArray = npt.NDArray[np.float64]
IntArray = npt.NDArray[np.int64]


@dataclass(frozen=True, slots=True)
class NativeSummary:
    """Checksum-verified native validation evidence for one seed."""

    experiment_id: str
    comparison: str
    variant: str
    loss: str
    seed: int
    parameter_count: int
    initialization_fingerprint: str
    best_epoch: int
    stopped_epoch: int
    transaction_ap: float
    transaction_roc_auc: float
    transaction_selected_f1: float
    transaction_fixed_f1: float
    transaction_brier: float
    transaction_ece: float
    subgraph_ap: float
    subgraph_roc_auc: float
    subgraph_selected_f1: float
    typology_macro_f1: float | None
    typology_per_class_f1: dict[str, float]
    typology_confusion_matrix: list[list[int]]
    training_seconds: float
    elapsed_seconds: float
    gpu_utilization_mean_percent: float
    gpu_utilization_p95_percent: float
    peak_allocated_mib: float
    convergence_status: str
    prediction_sha256: str
    subgraph_prediction_sha256: str
    learning_curve_sha256: str


def _load(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain an object")
    return cast(dict[str, Any], value)


def _checked_artifact(root: Path, record: dict[str, Any], name: str) -> Path:
    artifact = cast(dict[str, dict[str, str]], record["artifacts"])[name]
    path = root / artifact["path"]
    if not path.is_file() or sha256_file(path) != artifact["sha256"]:
        raise ValueError(f"artifact checksum mismatch: {path}")
    return path


def _native_summary(root: Path, record: dict[str, Any]) -> NativeSummary:
    for name in record["artifacts"]:
        _checked_artifact(root, record, str(name))
    prediction_path = _checked_artifact(root, record, "validation_predictions")
    with np.load(prediction_path, allow_pickle=False) as arrays:
        labels = arrays["label"].astype(np.int64, copy=True)
        scores = arrays["probability"].astype(np.float64, copy=True)
        identifiers = arrays["transaction_id"].copy()
    if not (labels.shape == scores.shape == identifiers.shape):
        raise ValueError(f"transaction prediction alignment failed: {prediction_path}")
    if np.unique(identifiers).size != len(identifiers):
        raise ValueError(f"duplicate transaction IDs: {prediction_path}")
    selection = cast(dict[str, Any], record["selection"])
    threshold = float(cast(dict[str, Any], selection["threshold"])["threshold"])
    metrics = validation_metrics(
        labels, scores, threshold=threshold, bins=10, budgets=[25, 100, 500]
    )
    recorded_transaction = cast(
        dict[str, Any], cast(dict[str, Any], record["metrics"])["validation_transaction"]
    )
    for name in ("average_precision", "roc_auc"):
        if not np.isclose(
            float(metrics[name]), float(recorded_transaction[name]), rtol=0.0, atol=1e-12
        ):
            raise ValueError(f"transaction {name} mismatch: {record['experiment_id']}")

    subgraph_path = _checked_artifact(root, record, "validation_subgraph_predictions")
    with np.load(subgraph_path, allow_pickle=False) as arrays:
        subgraph_labels = arrays["label"].astype(np.int64, copy=True)
        subgraph_scores = arrays["probability"].astype(np.float64, copy=True)
        typology_labels = arrays["typology_label"].astype(np.int64, copy=True)
        typology_predictions = arrays["typology_prediction"].astype(np.int64, copy=True)
    subgraph_recorded = cast(
        dict[str, Any], cast(dict[str, Any], record["metrics"])["validation_subgraph"]
    )
    subgraph_ap = float(average_precision_score(subgraph_labels, subgraph_scores))
    subgraph_roc = float(roc_auc_score(subgraph_labels, subgraph_scores))
    if not np.isclose(
        subgraph_ap, float(subgraph_recorded["average_precision"]), rtol=0.0, atol=1e-12
    ):
        raise ValueError(f"subgraph AP mismatch: {record['experiment_id']}")
    supported = typology_labels >= 0
    typology_macro: float | None = None
    per_class: dict[str, float] = {}
    typology_confusion: list[list[int]] = []
    if supported.any():
        typology_macro = float(
            f1_score(
                typology_labels[supported],
                typology_predictions[supported],
                labels=[0, 1],
                average="macro",
                zero_division=0,
            )
        )
        class_values = f1_score(
            typology_labels[supported],
            typology_predictions[supported],
            labels=[0, 1],
            average=None,
            zero_division=0,
        )
        per_class = {"cycle": float(class_values[0]), "fan_in": float(class_values[1])}
        typology_confusion = confusion_matrix(
            typology_labels[supported], typology_predictions[supported], labels=[0, 1]
        ).tolist()

    curve_path = _checked_artifact(root, record, "learning_curve")
    curve = json.loads(curve_path.read_text(encoding="utf-8"))
    if not isinstance(curve, list) or not curve:
        raise ValueError(f"invalid learning curve: {curve_path}")
    training = cast(dict[str, Any], record["training"])
    if len(curve) != int(training["stopped_epoch"]):
        raise ValueError(f"learning curve length mismatch: {record['experiment_id']}")
    best_epoch = int(training["best_epoch"])
    best_row = cast(dict[str, Any], curve[best_epoch - 1])
    if not np.isclose(
        float(best_row["validation_average_precision"]),
        float(selection["best_validation_average_precision"]),
        rtol=0.0,
        atol=1e-12,
    ):
        raise ValueError(f"best-epoch AP mismatch: {record['experiment_id']}")
    curve_numbers = np.asarray(
        [
            float(value)
            for row in cast(list[dict[str, Any]], curve)
            for value in (
                row["training_objective_mean"],
                row["validation_average_precision"],
                row["gradient_norm_mean_before_clip"],
            )
        ],
        dtype=np.float64,
    )
    if not np.isfinite(curve_numbers).all():
        raise ValueError(f"non-finite learning curve: {record['experiment_id']}")
    stopped = int(training["stopped_epoch"])
    maximum = int(training["maximum_epochs"])
    convergence_status = (
        "CEILING_HIT_BEST_AT_CEILING"
        if stopped == maximum and best_epoch == maximum
        else "CEILING_HIT_BEST_BEFORE_CEILING"
        if stopped == maximum
        else "VALIDATION_PATIENCE_STOP"
    )
    decisions = cast(dict[str, dict[str, Any]], metrics["decision_metrics"])
    calibration = cast(dict[str, Any], metrics["calibration"])
    subgraph_decisions = cast(dict[str, dict[str, Any]], subgraph_recorded["decision_metrics"])
    gpu = cast(dict[str, Any], record["gpu"])
    utilization = cast(
        dict[str, float], cast(dict[str, Any], gpu["monitor"])["utilization_percent"]
    )
    model = cast(dict[str, Any], record["model"])
    metadata = cast(dict[str, Any], model["metadata"])
    provenance = cast(dict[str, Any], record["provenance"])
    artifacts = cast(dict[str, dict[str, str]], record["artifacts"])
    return NativeSummary(
        experiment_id=str(record["experiment_id"]),
        comparison=str(training["comparison"]),
        variant=str(model["variant"]),
        loss=str(training["loss"]),
        seed=int(training["seed"]),
        parameter_count=int(metadata["parameter_count"]),
        initialization_fingerprint=str(model["initialization_fingerprint"]),
        best_epoch=best_epoch,
        stopped_epoch=stopped,
        transaction_ap=float(metrics["average_precision"]),
        transaction_roc_auc=float(metrics["roc_auc"]),
        transaction_selected_f1=float(decisions["validation_selected_f1"]["f1"]),
        transaction_fixed_f1=float(decisions["historical_fixed_0_5"]["f1"]),
        transaction_brier=float(calibration["brier"]),
        transaction_ece=float(calibration["ece"]),
        subgraph_ap=subgraph_ap,
        subgraph_roc_auc=subgraph_roc,
        subgraph_selected_f1=float(subgraph_decisions["validation_selected_f1"]["f1"]),
        typology_macro_f1=typology_macro,
        typology_per_class_f1=per_class,
        typology_confusion_matrix=typology_confusion,
        training_seconds=float(training["training_seconds"]),
        elapsed_seconds=float(provenance["elapsed_seconds"]),
        gpu_utilization_mean_percent=float(utilization["mean"]),
        gpu_utilization_p95_percent=float(utilization["p95"]),
        peak_allocated_mib=float(gpu["peak_allocated_mib"]),
        convergence_status=convergence_status,
        prediction_sha256=artifacts["validation_predictions"]["sha256"],
        subgraph_prediction_sha256=artifacts["validation_subgraph_predictions"]["sha256"],
        learning_curve_sha256=artifacts["learning_curve"]["sha256"],
    )


def _stats(runs: list[NativeSummary]) -> dict[str, Any]:
    if not runs:
        return {"count": 0, "status": "NOT_EXECUTED"}
    result: dict[str, Any] = {"count": len(runs), "seeds": sorted(run.seed for run in runs)}
    for field in (
        "transaction_ap",
        "transaction_roc_auc",
        "transaction_selected_f1",
        "transaction_fixed_f1",
        "transaction_brier",
        "transaction_ece",
        "subgraph_ap",
        "subgraph_roc_auc",
        "subgraph_selected_f1",
        "training_seconds",
        "gpu_utilization_mean_percent",
    ):
        values = np.asarray([float(getattr(run, field)) for run in runs], dtype=np.float64)
        result[f"{field}_mean"] = float(values.mean())
        result[f"{field}_sample_sd"] = float(values.std(ddof=1)) if len(values) > 1 else None
    typology = np.asarray(
        [run.typology_macro_f1 for run in runs if run.typology_macro_f1 is not None],
        dtype=np.float64,
    )
    result["typology_macro_f1_mean"] = float(typology.mean()) if len(typology) else None
    result["best_epochs"] = {str(run.seed): run.best_epoch for run in runs}
    result["stopped_epochs"] = {str(run.seed): run.stopped_epoch for run in runs}
    result["convergence_statuses"] = dict(Counter(run.convergence_status for run in runs))
    result["training_seconds_total"] = float(sum(run.training_seconds for run in runs))
    result["peak_allocated_mib_maximum"] = float(max(run.peak_allocated_mib for run in runs))
    return result


def _paired(
    left: list[NativeSummary],
    right: list[NativeSummary],
    *,
    left_name: str,
    right_name: str,
) -> dict[str, Any]:
    left_map = {run.seed: run.transaction_ap for run in left}
    right_map = {run.seed: run.transaction_ap for run in right}
    common = tuple(sorted(set(left_map) & set(right_map)))
    if not common:
        return {
            "left": left_name,
            "right": right_name,
            "status": "NOT_EXECUTED",
            "matched_seeds": [],
        }
    differences = np.asarray([left_map[seed] - right_map[seed] for seed in common])
    sample_sd = float(differences.std(ddof=1)) if len(differences) > 1 else None
    generator = np.random.default_rng(25_025)
    interval: list[float] | None = None
    if len(differences) > 1:
        samples = differences[
            generator.integers(0, len(differences), size=(50_000, len(differences)))
        ].mean(axis=1)
        interval = [float(np.quantile(samples, 0.025)), float(np.quantile(samples, 0.975))]
    mean = float(differences.mean())
    if np.all(differences > 0):
        direction = "LEFT_HIGHER_ALL_MATCHED_SEEDS"
    elif np.all(differences < 0):
        direction = "LEFT_LOWER_ALL_MATCHED_SEEDS"
    else:
        direction = "MIXED_SEED_DIRECTIONS"
    influential_index = int(np.argmax(np.abs(differences - mean)))
    return {
        "left": left_name,
        "right": right_name,
        "direction": "left_minus_right",
        "status": "COMPLETE_FIVE_SEED" if common == SEEDS else "PARTIAL_MATCHED_SEEDS",
        "matched_seeds": list(common),
        "per_seed": {
            str(seed): float(value) for seed, value in zip(common, differences, strict=True)
        },
        "mean": mean,
        "sample_sd": sample_sd,
        "paired_standardized_effect_dz": mean / sample_sd
        if sample_sd is not None and sample_sd > 0
        else None,
        "seed_bootstrap_95_percentile_interval": interval,
        "bootstrap_seed": 25_025 if interval is not None else None,
        "bootstrap_replicates": 50_000 if interval is not None else None,
        "direction_consistency": direction,
        "most_influential_seed_by_deviation_from_mean": common[influential_index],
        "limitation": "seed_level_descriptive_interval_one_split_not_independent_dataset_inference",
    }


def _fmt(value: float | None) -> str:
    return "PENDING" if value is None else f"{value:.6f}"


def _run_table(runs: list[NativeSummary]) -> str:
    lines = [
        "| Variant | Loss | Seed | Transaction AP | Subgraph AP | Typology macro-F1 | Best/stop | Seconds | GPU mean/p95 | Params |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for run in sorted(runs, key=lambda item: (item.variant, item.loss, item.seed)):
        lines.append(
            f"| {run.variant} | {run.loss} | {run.seed} | {_fmt(run.transaction_ap)} | "
            f"{_fmt(run.subgraph_ap)} | {_fmt(run.typology_macro_f1)} | "
            f"{run.best_epoch}/{run.stopped_epoch} | {run.training_seconds:.2f} | "
            f"{run.gpu_utilization_mean_percent:.1f}/{run.gpu_utilization_p95_percent:.1f} | "
            f"{run.parameter_count:,} |"
        )
    return "\n".join(lines)


def _effect_text(effect: dict[str, Any]) -> str:
    if not effect.get("matched_seeds"):
        return "Not executed."
    interval = effect.get("seed_bootstrap_95_percentile_interval")
    interval_text = (
        f"; descriptive seed-bootstrap 95% interval [{_fmt(float(interval[0]))}, "
        f"{_fmt(float(interval[1]))}]"
        if isinstance(interval, list)
        else ""
    )
    return (
        f"mean paired AP difference {_fmt(float(effect['mean']))}, sample SD "
        f"{_fmt(cast(float | None, effect['sample_sd']))}{interval_text}; "
        f"{effect['direction_consistency']}."
    )


def _ledger_and_datasets(root: Path) -> tuple[dict[str, int], list[str]]:
    ledger = cast(
        dict[str, Any], yaml.safe_load((root / "planning/master_work_breakdown.yaml").read_text())
    )
    tasks = cast(list[dict[str, Any]], ledger["tasks"])
    identifiers = [str(row["id"]) for row in tasks]
    if len(tasks) != 200 or identifiers != [f"P{index:03d}" for index in range(1, 201)]:
        raise ValueError("immutable P001-P200 ledger coverage failed")
    coverage = dict(Counter(str(row.get("status", "UNKNOWN")) for row in tasks))
    datasets_doc = cast(
        dict[str, Any], yaml.safe_load((root / "data_registry/datasets.yaml").read_text())
    )
    datasets_value = datasets_doc["datasets"]
    if isinstance(datasets_value, dict):
        dataset_ids = sorted(str(value) for value in datasets_value)
    else:
        dataset_ids = sorted(str(row["id"]) for row in cast(list[dict[str, Any]], datasets_value))
    return coverage, dataset_ids


def _write_reports(
    root: Path,
    summary: dict[str, Any],
    runs: list[NativeSummary],
    motif_groups: dict[str, list[NativeSummary]],
    rare_groups: dict[str, list[NativeSummary]],
) -> None:
    aggregates = cast(dict[str, dict[str, Any]], summary["aggregates"])
    effects = cast(dict[str, dict[str, Any]], summary["paired_effects"])
    matrix = cast(dict[str, Any], summary["matrix_completion"])
    primary_runs = [run for variant in PRIMARY_VARIANTS for run in motif_groups[variant]]
    convergence = f"""# Phase 25C Native CETRA-MoTIF Convergence

## Outcome

The native CUDA adapter trains the repaired Phase 7 `CetraMotifModel` on the immutable
`amlsim_temporal_v1` development split. It preserves causal predict-before-update GRU histories,
subgraph context, motif roles, relation features, four-channel fusion, transaction/subgraph heads,
and the two source-supported typologies (`cycle`, `fan_in`). The temporal encoder is a causal GRU
history encoder, not ordinary temporal graph message passing. The transaction target is source alert
membership, not adjudicated criminal conduct.

Primary five-seed completion: **{matrix["primary_motif_complete"]}**. All native runs completed so
far: {len(runs)}. Each uses a 200-epoch ceiling, validation AP selection, patience 20, a 20-epoch
minimum diagnostic period, AdamW, gradient clipping, restored best checkpoint, and CUDA with no CPU
fallback. Test transactions were excluded from the cached development tensors.

{_run_table(primary_runs)}

## Convergence adequacy

The first full-model seed-42 pilot measured a complete epoch and bounded GPU memory before the
queue expanded. Early stopping is permitted after epoch 20; continuation to 200 is not required.
Run-level status distinguishes a validation-patience stop from a ceiling hit and whether the best
epoch itself reached the ceiling. Therefore, a ceiling hit is reported as unresolved convergence,
not rehabilitation by duration alone. Learning curves preserve finite objective, AP, ROC-AUC,
subgraph AP, typology macro-F1, gradient norms, epoch timing, and loss-component diagnostics.

Subgraph AP and source-typology scores are prediction-unit-specific. Unsupported typology examples
remain excluded. Consolidation independently recomputes AP plus cycle/fan-in per-class F1 and the
2x2 typology confusion matrix from checksum-bound prediction artifacts.

## Runtime and limitations

Native training seconds recorded so far: {float(summary["resource_totals"]["native_training_seconds"]):.2f};
maximum observed torch allocation: {float(summary["resource_totals"]["native_peak_allocated_mib"]):.1f}
MiB. The preparation cache contains train and validation tensors only; 200,118 locked-test
transactions were excluded. AMLSim remains synthetic, alert labels are source-defined, the
historical Phase 7 subgraph split crossed temporal cutoffs, and Phase 25C therefore uses a separately
fingerprinted temporal subgraph view (521 train, 122 validation, 139 future records excluded).
"""
    atomic_write_text(root / "docs/phase25/phase25c_motif_convergence.md", convergence)

    ablation_lines = [
        "| Comparison | Matched status | Mean paired AP effect | Direction |",
        "|---|---|---:|---|",
    ]
    comparison_names = {
        "full_minus_without_relation": "Full - without relation",
        "full_minus_without_motif": "Full - without motif",
        "full_minus_temporal_only": "Full - temporal only",
        "full_minus_without_auxiliary_losses": "Full - without auxiliary losses",
    }
    for key, label in comparison_names.items():
        effect = effects[key]
        ablation_lines.append(
            f"| {label} | {effect['status']} | "
            f"{_fmt(cast(float | None, effect.get('mean')))} | "
            f"{effect.get('direction_consistency', 'PENDING')} |"
        )
    ablation = f"""# Phase 25C Corrected CETRA-MoTIF Ablation

## Matrix status

Primary matrix complete: **{matrix["primary_motif_complete"]}**. Secondary matrix complete:
**{matrix["secondary_motif_complete"]}**. All arms use identical data/split fingerprints, loss,
optimizer, epoch ceiling, early stopping, metric definitions, and registered seed policy. Removing a
channel changes information paths and capacity; this is an architecture-component ablation, not proof
that the corresponding information is intrinsically useless.

{chr(10).join(ablation_lines)}

## Paired interpretations

- Full vs without relation: {_effect_text(effects["full_minus_without_relation"])}
- Full vs temporal only: {_effect_text(effects["full_minus_temporal_only"])}
- Full vs without motif: {_effect_text(effects["full_minus_without_motif"])}
- Full vs without auxiliary losses: {_effect_text(effects["full_minus_without_auxiliary_losses"])}

## Per-run evidence

{_run_table([run for values in motif_groups.values() for run in values])}

These are validation-only repeated initializations over one synthetic dataset split. Seed-bootstrap
intervals describe variation across the five registered initializations; connected transactions are
not independent observations and no dataset-level significance claim is made. Negative and null
effects are preserved without reinterpretation.
"""
    atomic_write_text(root / "docs/phase25/phase25c_motif_ablation.md", ablation)

    rare_effect = effects["cetra_rare_minus_inverse_frequency_bce"]
    rare_bce_effect = effects["cetra_rare_minus_bce"]
    rare = f"""# Phase 25C Matched CETRA-RARE Benchmark

## Experimental contract

The required arms are unweighted BCE, inverse-frequency BCE, and the registered CETRA-RARE loss.
All use the same full corrected CETRA-MoTIF backbone, active channels, auxiliary heads and
coefficients, AMLSim train/validation tensors, seeds, initialization policy, AdamW settings,
200-epoch ceiling, early stopping, and evaluation. Only the intended transaction-loss terms differ.
The inverse-frequency evidence is the scientifically identical full-model MoTIF arm and is reused,
not retrained under a reporting-only alias.

Five-seed benchmark complete: **{matrix["rare_complete"]}**.

| Loss | Runs | Transaction AP mean ± SD | ROC-AUC mean ± SD | Selected F1 mean | Fixed-0.5 F1 mean | Brier mean | ECE mean | Mean seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| BCE | {aggregates["rare_bce"]["count"]} | {_fmt(cast(float | None, aggregates["rare_bce"].get("transaction_ap_mean")))} ± {_fmt(cast(float | None, aggregates["rare_bce"].get("transaction_ap_sample_sd")))} | {_fmt(cast(float | None, aggregates["rare_bce"].get("transaction_roc_auc_mean")))} ± {_fmt(cast(float | None, aggregates["rare_bce"].get("transaction_roc_auc_sample_sd")))} | {_fmt(cast(float | None, aggregates["rare_bce"].get("transaction_selected_f1_mean")))} | {_fmt(cast(float | None, aggregates["rare_bce"].get("transaction_fixed_f1_mean")))} | {_fmt(cast(float | None, aggregates["rare_bce"].get("transaction_brier_mean")))} | {_fmt(cast(float | None, aggregates["rare_bce"].get("transaction_ece_mean")))} | {_fmt(cast(float | None, aggregates["rare_bce"].get("training_seconds_mean")))} |
| Inverse-frequency BCE | {aggregates["rare_inverse_frequency_bce"]["count"]} | {_fmt(cast(float | None, aggregates["rare_inverse_frequency_bce"].get("transaction_ap_mean")))} ± {_fmt(cast(float | None, aggregates["rare_inverse_frequency_bce"].get("transaction_ap_sample_sd")))} | {_fmt(cast(float | None, aggregates["rare_inverse_frequency_bce"].get("transaction_roc_auc_mean")))} ± {_fmt(cast(float | None, aggregates["rare_inverse_frequency_bce"].get("transaction_roc_auc_sample_sd")))} | {_fmt(cast(float | None, aggregates["rare_inverse_frequency_bce"].get("transaction_selected_f1_mean")))} | {_fmt(cast(float | None, aggregates["rare_inverse_frequency_bce"].get("transaction_fixed_f1_mean")))} | {_fmt(cast(float | None, aggregates["rare_inverse_frequency_bce"].get("transaction_brier_mean")))} | {_fmt(cast(float | None, aggregates["rare_inverse_frequency_bce"].get("transaction_ece_mean")))} | {_fmt(cast(float | None, aggregates["rare_inverse_frequency_bce"].get("training_seconds_mean")))} |
| CETRA-RARE | {aggregates["rare_cetra_rare"]["count"]} | {_fmt(cast(float | None, aggregates["rare_cetra_rare"].get("transaction_ap_mean")))} ± {_fmt(cast(float | None, aggregates["rare_cetra_rare"].get("transaction_ap_sample_sd")))} | {_fmt(cast(float | None, aggregates["rare_cetra_rare"].get("transaction_roc_auc_mean")))} ± {_fmt(cast(float | None, aggregates["rare_cetra_rare"].get("transaction_roc_auc_sample_sd")))} | {_fmt(cast(float | None, aggregates["rare_cetra_rare"].get("transaction_selected_f1_mean")))} | {_fmt(cast(float | None, aggregates["rare_cetra_rare"].get("transaction_fixed_f1_mean")))} | {_fmt(cast(float | None, aggregates["rare_cetra_rare"].get("transaction_brier_mean")))} | {_fmt(cast(float | None, aggregates["rare_cetra_rare"].get("transaction_ece_mean")))} | {_fmt(cast(float | None, aggregates["rare_cetra_rare"].get("training_seconds_mean")))} |

## Decision evidence

- CETRA-RARE vs inverse-frequency BCE: {_effect_text(rare_effect)}
- CETRA-RARE vs unweighted BCE: {_effect_text(rare_bce_effect)}

The machine summary preserves per-seed AP, ROC-AUC, selected and fixed-threshold metrics,
alert-budget precision/recall, score distributions, uncalibrated Brier/ECE diagnostics, runtime,
and convergence status through the source run records. The final superiority classification is
withheld until all five matched seeds are present; originality is not treated as evidence.
"""
    atomic_write_text(root / "docs/phase25/phase25c_rare_benchmark.md", rare)

    statistics = f"""# Phase 25C Statistical Consolidation

## Scope

All Phase 25C comparisons are development-only. AP is primary; accuracy is not used for model
selection. Individual seeds, means, sample SDs, paired differences, paired standardized effects,
direction consistency, the most influential seed, and deterministic seed-bootstrap intervals are
stored in `evaluation_registry/phase25c/benchmark_summary.json`.

Completed matrix state: primary MoTIF `{matrix["primary_motif_complete"]}`, secondary MoTIF
`{matrix["secondary_motif_complete"]}`, RARE `{matrix["rare_complete"]}`, Elliptic controls
`{matrix["graph_controls_complete"]}`. Incomplete comparisons remain explicitly partial.

## Inference limits

The five seeds are repeated initializations on one fixed split, not independent datasets. AMLSim
transactions share account histories and graph context. Ordinary transaction-level bootstrap would
therefore understate dependence; it is not used. Seed-bootstrap intervals are descriptive and cannot
establish population-level generalization. Validation labels select checkpoints and thresholds, so
reported operating points are exploratory development estimates. Calibration values are uncalibrated
diagnostics, not post-hoc calibrated probabilities.

The Elliptic2 audit distinguishes recomputed MDA-F prediction evidence from MDA-E registry-only
metrics. Ethereum's 328/703 test positives (46.6572%) are explicitly not treated as a rare-event
benchmark. Test firewalls for new Phase 25C model selection remain closed.
"""
    atomic_write_text(root / "docs/phase25/phase25c_statistical_consolidation.md", statistics)


def main() -> int:
    """Recompute and consolidate all currently available Phase 25C evidence."""
    root = project_root()
    records = [
        _load(path)
        for path in sorted((root / "evaluation_registry/phase25c/runs").glob("*.json"))
        if not path.name.endswith(".failure.json")
    ]
    native_records = [row for row in records if row.get("experiment_kind") == "native_motif"]
    runs = [_native_summary(root, record) for record in native_records]
    identities = {(run.comparison, run.variant, run.loss, run.seed) for run in runs}
    if len(identities) != len(runs):
        raise ValueError("duplicate successful Phase 25C native run identity")

    def motif(variant: str) -> list[NativeSummary]:
        return [
            run
            for run in runs
            if run.comparison == "motif_ablation"
            and run.variant == variant
            and run.loss == "inverse_frequency_bce"
        ]

    motif_groups = {variant: motif(variant) for variant in (*PRIMARY_VARIANTS, *SECONDARY_VARIANTS)}
    rare_groups = {
        "bce": [
            run
            for run in runs
            if run.comparison == "rare_benchmark" and run.variant == "full" and run.loss == "bce"
        ],
        # Reuse the exact full-model inverse-frequency MoTIF evidence.
        "inverse_frequency_bce": motif_groups["full"],
        "cetra_rare": [
            run
            for run in runs
            if run.comparison == "rare_benchmark"
            and run.variant == "full"
            and run.loss == "cetra_rare"
        ],
    }
    for loss in RARE_LOSSES:
        by_seed = {run.seed: run.initialization_fingerprint for run in rare_groups[loss]}
        if len(by_seed) != len(rare_groups[loss]):
            raise ValueError(f"duplicate rare evidence for {loss}")
    for seed in SEEDS:
        fingerprints = {
            run.initialization_fingerprint
            for loss in RARE_LOSSES
            for run in rare_groups[loss]
            if run.seed == seed
        }
        if len(fingerprints) > 1:
            raise ValueError(f"RARE initialization mismatch for seed {seed}")

    graph_audit_path = root / "evaluation_registry/phase25c/elliptic_graph_audit.json"
    graph_audit = _load(graph_audit_path) if graph_audit_path.is_file() else {}
    graph_complete = bool(
        cast(dict[str, Any], graph_audit.get("phase25c_minimal_controls", {})).get("complete")
    )

    def complete(values: list[NativeSummary]) -> bool:
        return {run.seed for run in values} == set(SEEDS) and len(values) == 5

    matrix = {
        "primary_motif_complete": all(complete(motif_groups[value]) for value in PRIMARY_VARIANTS),
        "secondary_motif_complete": all(
            complete(motif_groups[value]) for value in SECONDARY_VARIANTS
        ),
        "rare_complete": all(complete(rare_groups[value]) for value in RARE_LOSSES),
        "graph_controls_complete": graph_complete,
        "native_successful_run_count": len(runs),
        "native_failure_record_count": len(
            list((root / "evaluation_registry/phase25c/runs").glob("*.failure.json"))
        ),
    }
    aggregates = {
        **{f"motif_{key}": _stats(value) for key, value in motif_groups.items()},
        **{f"rare_{key}": _stats(value) for key, value in rare_groups.items()},
    }
    effects = {
        "full_minus_without_relation": _paired(
            motif_groups["full"],
            motif_groups["without_relation"],
            left_name="full",
            right_name="without_relation",
        ),
        "full_minus_without_motif": _paired(
            motif_groups["full"],
            motif_groups["without_motif"],
            left_name="full",
            right_name="without_motif",
        ),
        "full_minus_temporal_only": _paired(
            motif_groups["full"],
            motif_groups["temporal_only"],
            left_name="full",
            right_name="temporal_only",
        ),
        "full_minus_without_auxiliary_losses": _paired(
            motif_groups["full"],
            motif_groups["without_auxiliary_losses"],
            left_name="full",
            right_name="without_auxiliary_losses",
        ),
        "cetra_rare_minus_inverse_frequency_bce": _paired(
            rare_groups["cetra_rare"],
            rare_groups["inverse_frequency_bce"],
            left_name="cetra_rare",
            right_name="inverse_frequency_bce",
        ),
        "cetra_rare_minus_bce": _paired(
            rare_groups["cetra_rare"],
            rare_groups["bce"],
            left_name="cetra_rare",
            right_name="bce",
        ),
        "inverse_frequency_bce_minus_bce": _paired(
            rare_groups["inverse_frequency_bce"],
            rare_groups["bce"],
            left_name="inverse_frequency_bce",
            right_name="bce",
        ),
    }
    coverage, datasets = _ledger_and_datasets(root)
    resource_totals = {
        "native_training_seconds": float(sum(run.training_seconds for run in runs)),
        "native_elapsed_seconds": float(sum(run.elapsed_seconds for run in runs)),
        "native_peak_allocated_mib": float(
            max((run.peak_allocated_mib for run in runs), default=0)
        ),
    }
    summary: dict[str, Any] = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25C",
        "generated_at": datetime.now(tz=UTC).isoformat(),
        "primary_metric": "validation_average_precision",
        "seeds": list(SEEDS),
        "matrix_completion": matrix,
        "aggregates": aggregates,
        "paired_effects": effects,
        "runs": [asdict(run) for run in runs],
        "rare_inverse_frequency_evidence_policy": "REUSE_SCIENTIFICALLY_IDENTICAL_FULL_MOTIF_ARM",
        "resource_totals": resource_totals,
        "test_partition_accessed": False,
        "statistical_limitation": "five_seeds_one_split_connected_events_descriptive_not_independent_dataset_inference",
        "immutable_p001_p200_coverage": coverage,
        "registered_datasets": datasets,
    }
    output = root / "evaluation_registry/phase25c/benchmark_summary.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(output, json.dumps(summary, indent=2, sort_keys=True) + "\n")
    _write_reports(root, summary, runs, motif_groups, rare_groups)
    execution_registry = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25C",
        "scientific_budget": "shared_phase25_25_hour_cap",
        "gpu_queue_policy": "single_exclusive_process",
        "primary_metric": "validation_average_precision",
        "target_seeds": list(SEEDS),
        "test_partition_access": "forbidden",
        "experiments": [
            {
                "queue_id": "P25C-P0-PRESERVATION",
                "title": "Phase 25A/25B evidence preservation",
                "status": "SUCCEEDED",
                "evidence": "evaluation_registry/phase25c/phase25ab_preservation_manifest.json",
            },
            {
                "queue_id": "P25C-P0-GRAPH-AUDIT",
                "title": "Elliptic no-edge scientific safety audit and minimal controls",
                "status": "SUCCEEDED" if graph_complete else "AUDIT_COMPLETE_CONTROLS_PENDING",
                "evidence": "evaluation_registry/phase25c/elliptic_graph_audit.json",
            },
            {
                "queue_id": "P25C-P0-NATIVE-ADAPTER",
                "title": "Native AMLSim CUDA adapter and temporal subgraph correction",
                "status": "IMPLEMENTED_AND_VALIDATED",
                "implementation": "src/cetra_aml/evaluation/phase25c.py",
            },
            {
                "queue_id": "P25C-P0-MOTIF-PRIMARY",
                "title": "Full versus without-relation versus temporal-only",
                "status": "SUCCEEDED" if matrix["primary_motif_complete"] else "IN_PROGRESS",
                "seeds": list(SEEDS),
                "evidence": "evaluation_registry/phase25c/benchmark_summary.json",
            },
            {
                "queue_id": "P25C-P1-MOTIF-SECONDARY",
                "title": "Without-motif and without-auxiliary-loss ablations",
                "status": "SUCCEEDED" if matrix["secondary_motif_complete"] else "PENDING",
                "seeds": list(SEEDS),
                "evidence": "evaluation_registry/phase25c/benchmark_summary.json",
            },
            {
                "queue_id": "P25C-P1-RARE",
                "title": "Matched BCE, inverse-frequency BCE, and CETRA-RARE benchmark",
                "status": "SUCCEEDED" if matrix["rare_complete"] else "PENDING",
                "seeds": list(SEEDS),
                "inverse_frequency_policy": "reuse_identical_full_motif_arm",
                "evidence": "evaluation_registry/phase25c/benchmark_summary.json",
            },
            {
                "queue_id": "P25C-P1-DATASET-CONSISTENCY",
                "title": "Elliptic2 identity and Ethereum prevalence audit",
                "status": "SUCCEEDED",
                "evidence": "evaluation_registry/phase25c/dataset_consistency.json",
            },
        ],
    }
    atomic_write_text(
        root / "evaluation_registry/phase25c/execution_registry.yaml",
        yaml.safe_dump(execution_registry, sort_keys=False, width=100),
    )
    print(json.dumps({"status": "PASS", "matrix": matrix, "runs": len(runs)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
