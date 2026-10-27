from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import numpy as np

from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.evaluation.phase25 import validation_metrics

SEEDS = (13, 29, 42, 71, 101)
PHASE25A_REFERENCE = Path(
    "evaluation_registry/phase25a/runs/"
    "phase25a-elliptic-gcn-real-weighted_bce-s13-f603b8cd98-20261024T090738421565Z.json"
)


@dataclass(frozen=True, slots=True)
class RunSummary:
    """Recomputed metrics and resource facts for one matched validation run."""

    experiment_id: str
    source_phase: str
    seed: int
    topology: str
    loss: str
    average_precision: float
    roc_auc: float
    best_epoch: int
    stopped_epoch: int
    training_seconds: float
    selected_threshold: float
    selected_f1: float
    selected_f2: float
    fixed_0_5_f1: float
    fixed_0_5_f2: float
    gpu_utilization_mean_percent: float
    gpu_utilization_p95_percent: float
    peak_torch_allocated_mib: float
    prediction_sha256: str
    learning_curve_sha256: str


def _load(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return cast(dict[str, Any], value)


def _run_summary(root: Path, record: dict[str, Any]) -> RunSummary:
    artifacts = cast(dict[str, dict[str, str]], record["artifacts"])
    prediction_path = root / artifacts["validation_predictions"]["path"]
    if sha256_file(prediction_path) != artifacts["validation_predictions"]["sha256"]:
        raise ValueError(f"prediction checksum mismatch: {prediction_path}")
    with np.load(prediction_path, allow_pickle=False) as arrays:
        labels = arrays["label"].astype(np.int64, copy=True)
        scores = arrays["probability"].astype(np.float64, copy=True)
        identifiers = arrays["transaction_id"]
    if labels.shape != scores.shape or labels.shape != identifiers.shape:
        raise ValueError(f"prediction/label/identifier alignment failed: {prediction_path}")
    selection = cast(dict[str, Any], record["selection"])
    threshold = float(cast(dict[str, Any], selection["threshold"])["threshold"])
    metrics = validation_metrics(
        labels, scores, threshold=threshold, bins=10, budgets=[25, 100, 500]
    )
    recorded = cast(dict[str, Any], cast(dict[str, Any], record["metrics"])["validation"])
    for name in ("average_precision", "roc_auc"):
        if not np.isclose(float(metrics[name]), float(recorded[name]), rtol=0.0, atol=1e-12):
            raise ValueError(f"metric recomputation mismatch for {record['experiment_id']}: {name}")
    decisions = cast(dict[str, dict[str, Any]], metrics["decision_metrics"])
    selected = decisions["validation_selected_f1"]
    fixed = decisions["historical_fixed_0_5"]
    training = cast(dict[str, Any], record["training"])
    model = cast(dict[str, Any], record["model"])
    gpu = cast(dict[str, Any], record["gpu"])
    monitor = cast(dict[str, Any], gpu["monitor"])
    utilization = cast(dict[str, float], monitor["utilization_percent"])
    return RunSummary(
        experiment_id=str(record["experiment_id"]),
        source_phase=str(record["phase"]),
        seed=int(training["seed"]),
        topology=str(model["topology"]),
        loss=str(training["loss"]),
        average_precision=float(metrics["average_precision"]),
        roc_auc=float(metrics["roc_auc"]),
        best_epoch=int(training["best_epoch"]),
        stopped_epoch=int(training["stopped_epoch"]),
        training_seconds=float(training["training_seconds"]),
        selected_threshold=threshold,
        selected_f1=float(selected["f1"]),
        selected_f2=float(selected["f2"]),
        fixed_0_5_f1=float(fixed["f1"]),
        fixed_0_5_f2=float(fixed["f2"]),
        gpu_utilization_mean_percent=float(utilization["mean"]),
        gpu_utilization_p95_percent=float(utilization["p95"]),
        peak_torch_allocated_mib=float(gpu["peak_allocated_mib"]),
        prediction_sha256=artifacts["validation_predictions"]["sha256"],
        learning_curve_sha256=artifacts["learning_curve"]["sha256"],
    )


def _stats(runs: list[RunSummary]) -> dict[str, float]:
    ap = np.asarray([run.average_precision for run in runs], dtype=np.float64)
    roc = np.asarray([run.roc_auc for run in runs], dtype=np.float64)
    runtime = np.asarray([run.training_seconds for run in runs], dtype=np.float64)
    gpu = np.asarray([run.gpu_utilization_mean_percent for run in runs], dtype=np.float64)
    return {
        "count": float(len(runs)),
        "average_precision_mean": float(ap.mean()),
        "average_precision_sample_sd": float(ap.std(ddof=1)),
        "roc_auc_mean": float(roc.mean()),
        "roc_auc_sample_sd": float(roc.std(ddof=1)),
        "training_seconds_mean": float(runtime.mean()),
        "training_seconds_total": float(runtime.sum()),
        "gpu_utilization_run_mean_percent": float(gpu.mean()),
        "peak_torch_allocated_mib_maximum": float(
            max(run.peak_torch_allocated_mib for run in runs)
        ),
    }


def _paired(
    left: list[RunSummary], right: list[RunSummary], *, left_name: str, right_name: str
) -> dict[str, Any]:
    left_by_seed = {run.seed: run.average_precision for run in left}
    right_by_seed = {run.seed: run.average_precision for run in right}
    if tuple(sorted(left_by_seed)) != SEEDS or tuple(sorted(right_by_seed)) != SEEDS:
        raise ValueError(f"paired comparison is missing seeds: {left_name} versus {right_name}")
    differences = np.asarray(
        [left_by_seed[seed] - right_by_seed[seed] for seed in SEEDS], dtype=np.float64
    )
    generator = np.random.default_rng(25_025)
    samples = differences[generator.integers(0, len(differences), size=(50_000, len(differences)))]
    bootstrap_means = samples.mean(axis=1)
    return {
        "left": left_name,
        "right": right_name,
        "direction": "left_minus_right",
        "per_seed": {
            str(seed): float(value) for seed, value in zip(SEEDS, differences, strict=True)
        },
        "mean": float(differences.mean()),
        "sample_sd": float(differences.std(ddof=1)),
        "bootstrap_95_percentile_interval": [
            float(np.quantile(bootstrap_means, 0.025)),
            float(np.quantile(bootstrap_means, 0.975)),
        ],
        "bootstrap_seed": 25_025,
        "bootstrap_replicates": 50_000,
        "limitation": "five_seed_descriptive_paired_interval_not_independent_graph_node_inference",
    }


def _fmt(value: float) -> str:
    return f"{value:.6f}"


def _run_table(runs: list[RunSummary]) -> str:
    lines = [
        "| Loss | Topology | Seed | AP | ROC-AUC | Best/stop epoch | Seconds | GPU mean/p95 | Selected F1/F2 | Fixed-0.5 F1/F2 |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for run in sorted(runs, key=lambda item: (item.loss, item.topology, item.seed)):
        lines.append(
            f"| {run.loss} | {run.topology} | {run.seed} | {_fmt(run.average_precision)} | "
            f"{_fmt(run.roc_auc)} | {run.best_epoch}/{run.stopped_epoch} | "
            f"{run.training_seconds:.3f} | {run.gpu_utilization_mean_percent:.1f}/"
            f"{run.gpu_utilization_p95_percent:.1f} | {run.selected_f1:.4f}/{run.selected_f2:.4f} | "
            f"{run.fixed_0_5_f1:.4f}/{run.fixed_0_5_f2:.4f} |"
        )
    return "\n".join(lines)


def _effect_line(effect: dict[str, Any]) -> str:
    interval = cast(list[float], effect["bootstrap_95_percentile_interval"])
    return (
        f"`{effect['left']} - {effect['right']}`: mean {_fmt(float(effect['mean']))}, "
        f"sample SD {_fmt(float(effect['sample_sd']))}, paired seed-bootstrap 95% interval "
        f"[{_fmt(interval[0])}, {_fmt(interval[1])}]."
    )


def _write_reports(root: Path, summary: dict[str, Any], runs: list[RunSummary]) -> None:
    aggregates = cast(dict[str, dict[str, float]], summary["aggregates"])
    effects = cast(dict[str, dict[str, Any]], summary["paired_effects"])
    loss_runs = [run for run in runs if run.topology == "real"]
    topology_runs = [run for run in runs if run.loss == "weighted_bce"]
    convergence = f"""# Phase 25B Five-Seed Convergence Benchmark

## Outcome

The CUDA-only Elliptic GCN loss matrix is complete for seeds 13, 29, 42, 71, and 101. One
scientifically identical CUDA replay from Phase 25A supplies weighted-BCE seed 13; 14 loss-arm runs
are new Phase 25B evidence. All arms use the immutable `elliptic_temporal_v1` split, the same
`STRICT_SOURCE_LOCAL_93` feature view, 200-epoch ceiling, 100-epoch diagnostic floor, patience 20,
and validation average precision selection. The locked test partition was not loaded.

## Aggregate validation results

| Loss | AP mean ± sample SD | ROC-AUC mean ± sample SD | Mean seconds | Mean GPU utilization |
|---|---:|---:|---:|---:|
| BCE | {_fmt(aggregates["loss_bce"]["average_precision_mean"])} ± {_fmt(aggregates["loss_bce"]["average_precision_sample_sd"])} | {_fmt(aggregates["loss_bce"]["roc_auc_mean"])} ± {_fmt(aggregates["loss_bce"]["roc_auc_sample_sd"])} | {aggregates["loss_bce"]["training_seconds_mean"]:.3f} | {aggregates["loss_bce"]["gpu_utilization_run_mean_percent"]:.1f}% |
| Weighted BCE | {_fmt(aggregates["loss_weighted_bce"]["average_precision_mean"])} ± {_fmt(aggregates["loss_weighted_bce"]["average_precision_sample_sd"])} | {_fmt(aggregates["loss_weighted_bce"]["roc_auc_mean"])} ± {_fmt(aggregates["loss_weighted_bce"]["roc_auc_sample_sd"])} | {aggregates["loss_weighted_bce"]["training_seconds_mean"]:.3f} | {aggregates["loss_weighted_bce"]["gpu_utilization_run_mean_percent"]:.1f}% |
| Effective-number BCE | {_fmt(aggregates["loss_effective_number_bce"]["average_precision_mean"])} ± {_fmt(aggregates["loss_effective_number_bce"]["average_precision_sample_sd"])} | {_fmt(aggregates["loss_effective_number_bce"]["roc_auc_mean"])} ± {_fmt(aggregates["loss_effective_number_bce"]["roc_auc_sample_sd"])} | {aggregates["loss_effective_number_bce"]["training_seconds_mean"]:.3f} | {aggregates["loss_effective_number_bce"]["gpu_utilization_run_mean_percent"]:.1f}% |

{_effect_line(effects["weighted_minus_bce"])}

{_effect_line(effects["weighted_minus_effective_number"])}

The weighting comparisons are `SUPPORTED_WITH_LIMITATIONS`: weighted BCE has the highest mean AP,
but the five-seed effect is heterogeneous and remains validation-only. This does not establish a
universal loss advantage or held-out performance.

## Per-run evidence

{_run_table(loss_runs)}

Every best epoch is far beyond the historical 12-epoch ceiling. The undertraining criticism is
therefore `SUPPORTED_BY_VALIDATION_EVIDENCE` for this configuration. Each run stopped only after
the diagnostic floor and patience condition; reaching an epoch count alone was not treated as proof
of convergence. Complete per-epoch loss, AP, ROC-AUC, gradient norm, timing, checkpoint, prediction,
and GPU samples are checksum-bound from each experiment record.

## Operational metrics and limitations

Each record contains the historical 0.5 operating point, validation-F1-selected threshold, F1, F2,
precision, recall, confusion matrix, calibration diagnostics, and alert budgets 25/100/500. These
are development results. The five seeds are repeated initializations over one split, and graph nodes
are dependent; the paired bootstrap intervals summarize seed variability and are not node-level
significance tests. Python 3.12.14 remains a deviation from the Python 3.11 convention.
"""
    graph = f"""# Phase 25B Graph-Value Study

## Answer

Meaningful real connectivity beats degree-preserving randomized connectivity, but it does not beat
literal no-inter-node-message operation. The claim that real GCN neighbor aggregation adds
predictive value over the same root/self-transform architecture is therefore `NOT_SUPPORTED` for
this Elliptic split, source-local feature view, GCN, loss, and validation protocol. This is not a
claim that graphs are universally useless.

## Literal topology contracts

- `real`: 234,355 approved directed causal transaction edges.
- `no_edge`: an empty `[2, 0]` transaction-edge tensor. `SparseGCNLayer` subsequently adds one
  architecture self-loop per node; no inter-node message remains.
- `shuffled`: destinations permuted label-free within destination-time strata. Edge count, endpoint
  universe, exact in-degrees, exact out-degrees, and temporal visibility are preserved. Self-loops or
  duplicate pairings may arise and are recorded; meaningful source-destination relationships are
  disrupted.

All arms share feature fingerprint
`55ff981e010f3270e6ada2a498b080b1cf462cb8178850bf9a406b2860d68dc0` and split fingerprint
`e74501dfbe7974182a75b2e717757b0b8260500854d60f86ca7b9bbd19610b04`.

## Aggregate validation results

| Topology | AP mean ± sample SD | ROC-AUC mean ± sample SD | Mean seconds | Mean GPU utilization |
|---|---:|---:|---:|---:|
| Real | {_fmt(aggregates["topology_real"]["average_precision_mean"])} ± {_fmt(aggregates["topology_real"]["average_precision_sample_sd"])} | {_fmt(aggregates["topology_real"]["roc_auc_mean"])} ± {_fmt(aggregates["topology_real"]["roc_auc_sample_sd"])} | {aggregates["topology_real"]["training_seconds_mean"]:.3f} | {aggregates["topology_real"]["gpu_utilization_run_mean_percent"]:.1f}% |
| No edge | {_fmt(aggregates["topology_no_edge"]["average_precision_mean"])} ± {_fmt(aggregates["topology_no_edge"]["average_precision_sample_sd"])} | {_fmt(aggregates["topology_no_edge"]["roc_auc_mean"])} ± {_fmt(aggregates["topology_no_edge"]["roc_auc_sample_sd"])} | {aggregates["topology_no_edge"]["training_seconds_mean"]:.3f} | {aggregates["topology_no_edge"]["gpu_utilization_run_mean_percent"]:.1f}% |
| Shuffled | {_fmt(aggregates["topology_shuffled"]["average_precision_mean"])} ± {_fmt(aggregates["topology_shuffled"]["average_precision_sample_sd"])} | {_fmt(aggregates["topology_shuffled"]["roc_auc_mean"])} ± {_fmt(aggregates["topology_shuffled"]["roc_auc_sample_sd"])} | {aggregates["topology_shuffled"]["training_seconds_mean"]:.3f} | {aggregates["topology_shuffled"]["gpu_utilization_run_mean_percent"]:.1f}% |

{_effect_line(effects["real_minus_no_edge"])}

{_effect_line(effects["real_minus_shuffled"])}

## Per-run evidence

{_run_table(topology_runs)}

## Feature-view audit

The model input contains 93 train-standardized source-local Elliptic fields. The separately prepared
72 source aggregate fields are not model inputs in this study. Learned inter-node message passing is
therefore the controlled variable. Nevertheless, most source-local fields are anonymous and their
semantics remain unavailable; the study does not assert that they contain no indirect structural
signal. Preprocessing uses training statistics only. Unknown labels remain context and never become
benign supervision.

## Interpretation limits

The no-edge arm is a learned multilayer self-loop/root transformation rather than a feature-identity
baseline. The shuffled arm preserves degrees but can create duplicate edges and artificial
self-pairings. Results are validation-only, tied to one temporal split and one architecture, and do
not establish universal graph irrelevance or held-out generalization.
"""
    atomic_write_text(root / "docs/phase25/phase25b_convergence_benchmark.md", convergence)
    atomic_write_text(root / "docs/phase25/phase25b_graph_value_study.md", graph)


def main() -> int:
    """Recompute Phase 25B evidence and generate machine/human summaries."""
    root = project_root()
    records = [
        _load(path)
        for path in sorted((root / "evaluation_registry/phase25b/runs").glob("*.json"))
        if not path.name.endswith(".failure.json")
    ]
    records.append(_load(root / PHASE25A_REFERENCE))
    runs = [_run_summary(root, record) for record in records]
    keys = {(run.seed, run.topology, run.loss) for run in runs}
    expected = {
        *(
            (seed, "real", loss)
            for seed in SEEDS
            for loss in ("bce", "weighted_bce", "effective_number_bce")
        ),
        *(
            (seed, topology, "weighted_bce")
            for seed in SEEDS
            for topology in ("real", "no_edge", "shuffled")
        ),
    }
    if keys != expected or len(runs) != len(expected):
        raise ValueError(
            f"Phase 25B matrix mismatch: expected {len(expected)}, observed {len(runs)}"
        )

    def select(*, loss: str | None = None, topology: str | None = None) -> list[RunSummary]:
        return [
            run
            for run in runs
            if (loss is None or run.loss == loss) and (topology is None or run.topology == topology)
        ]

    aggregates = {
        "loss_bce": _stats(select(loss="bce", topology="real")),
        "loss_weighted_bce": _stats(select(loss="weighted_bce", topology="real")),
        "loss_effective_number_bce": _stats(select(loss="effective_number_bce", topology="real")),
        "topology_real": _stats(select(loss="weighted_bce", topology="real")),
        "topology_no_edge": _stats(select(loss="weighted_bce", topology="no_edge")),
        "topology_shuffled": _stats(select(loss="weighted_bce", topology="shuffled")),
    }
    paired_effects = {
        "weighted_minus_bce": _paired(
            select(loss="weighted_bce", topology="real"),
            select(loss="bce", topology="real"),
            left_name="weighted_bce",
            right_name="bce",
        ),
        "weighted_minus_effective_number": _paired(
            select(loss="weighted_bce", topology="real"),
            select(loss="effective_number_bce", topology="real"),
            left_name="weighted_bce",
            right_name="effective_number_bce",
        ),
        "real_minus_no_edge": _paired(
            select(loss="weighted_bce", topology="real"),
            select(loss="weighted_bce", topology="no_edge"),
            left_name="real",
            right_name="no_edge",
        ),
        "real_minus_shuffled": _paired(
            select(loss="weighted_bce", topology="real"),
            select(loss="weighted_bce", topology="shuffled"),
            left_name="real",
            right_name="shuffled",
        ),
    }
    summary: dict[str, Any] = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25B",
        "generated_at": datetime.now(tz=UTC).isoformat(),
        "status": "COMPLETE_VALIDATION_ONLY_MATRIX",
        "run_count": len(runs),
        "new_phase25b_run_count": sum(run.source_phase == "PHASE_25B" for run in runs),
        "reused_phase25a_run_count": sum(run.source_phase == "PHASE_25A" for run in runs),
        "test_partition_accessed": False,
        "seeds": list(SEEDS),
        "aggregates": aggregates,
        "paired_effects": paired_effects,
        "runs": [
            asdict(run)
            for run in sorted(runs, key=lambda item: (item.loss, item.topology, item.seed))
        ],
        "conclusions": {
            "historical_12_epoch_budget_adequate": "NOT_SUPPORTED",
            "weighted_bce_advantage": "SUPPORTED_WITH_LIMITATIONS",
            "real_edges_improve_over_literal_no_edge": "NOT_SUPPORTED",
            "real_edges_improve_over_degree_preserving_shuffled": "SUPPORTED_BY_VALIDATION_EVIDENCE",
            "universal_graph_value_claim": "INCONCLUSIVE",
        },
    }
    output = root / "evaluation_registry/phase25b/benchmark_summary.json"
    atomic_write_text(output, json.dumps(summary, indent=2, sort_keys=True) + "\n")
    _write_reports(root, summary, runs)
    print(json.dumps({"status": "PASS", "summary": output.as_posix(), **aggregates}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
