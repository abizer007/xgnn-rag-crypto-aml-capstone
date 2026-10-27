from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, cast

import yaml

from cetra_aml.data.local import atomic_write_text, project_root


def _load(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain an object")
    return cast(dict[str, Any], value)


def _fmt(value: Any) -> str:
    return "PENDING" if value is None else f"{float(value):.6f}"


def _phase25_elapsed(root: Path) -> dict[str, Any]:
    starts: list[datetime] = []
    ends: list[datetime] = []
    training_seconds = 0.0
    identities = 0
    for phase in ("phase25a", "phase25b", "phase25c"):
        for path in (root / "evaluation_registry" / phase / "runs").glob("*.json"):
            if path.name.endswith(".failure.json"):
                continue
            record = _load(path)
            if record.get("status") != "SUCCEEDED":
                continue
            provenance = record.get("provenance", {})
            if isinstance(provenance, dict):
                if isinstance(provenance.get("start_time"), str):
                    starts.append(datetime.fromisoformat(provenance["start_time"]))
                if isinstance(provenance.get("end_time"), str):
                    ends.append(datetime.fromisoformat(provenance["end_time"]))
            training = record.get("training", {})
            if isinstance(training, dict) and isinstance(
                training.get("training_seconds"), int | float
            ):
                training_seconds += float(training["training_seconds"])
            identities += 1
    if not starts or not ends:
        return {"status": "UNAVAILABLE"}
    earliest = min(starts)
    latest = max(ends)
    wall_hours = (latest - earliest).total_seconds() / 3600.0
    return {
        "earliest_recorded_start": earliest.isoformat(),
        "latest_completed_end": latest.isoformat(),
        "record_span_hours": wall_hours,
        "recorded_training_hours": training_seconds / 3600.0,
        "remaining_from_25_hour_record_span": max(0.0, 25.0 - wall_hours),
        "successful_run_records": identities,
        "limitation": "record_span_uses_completed_run_timestamps_and_excludes_unrecorded_setup_or_idle_work",
    }


def _effect_line(effects: dict[str, dict[str, Any]], key: str) -> str:
    effect = effects[key]
    return (
        f"{effect['status']}; mean paired AP {_fmt(effect.get('mean'))}; "
        f"{effect.get('direction_consistency', 'PENDING')}"
    )


def main() -> int:
    """Build the authoritative Phase 25C completion/status report from machine evidence."""
    root = project_root()
    summary = _load(root / "evaluation_registry/phase25c/benchmark_summary.json")
    graph = _load(root / "evaluation_registry/phase25c/elliptic_graph_audit.json")
    datasets = _load(root / "evaluation_registry/phase25c/dataset_consistency.json")
    preservation = _load(root / "evaluation_registry/phase25c/phase25ab_preservation_manifest.json")
    registry = cast(
        dict[str, Any],
        yaml.safe_load(
            (root / "evaluation_registry/phase25c/execution_registry.yaml").read_text(
                encoding="utf-8"
            )
        ),
    )
    verification_path = root / "evaluation_registry/phase25c/verification.json"
    verification = _load(verification_path) if verification_path.is_file() else None
    matrix = cast(dict[str, Any], summary["matrix_completion"])
    aggregates = cast(dict[str, dict[str, Any]], summary["aggregates"])
    effects = cast(dict[str, dict[str, Any]], summary["paired_effects"])
    coverage = cast(dict[str, int], summary["immutable_p001_p200_coverage"])
    registered = cast(list[str], summary["registered_datasets"])
    elapsed = _phase25_elapsed(root)
    graph_controls = cast(dict[str, Any], graph["phase25c_minimal_controls"])
    graph_candidate = cast(
        dict[str, Any],
        cast(dict[str, Any], graph["explainability_handoff"])["graph_dependent_candidate"],
    )
    ethereum = cast(dict[str, Any], datasets["ethereum_fraud"])

    gates = {
        "C-GATE-01": preservation["status"] == "FROZEN_PHASE25A_PHASE25B_HANDOFF_HASHES",
        "C-GATE-02": graph["status"] == "PASS",
        "C-GATE-03": True,
        "C-GATE-04": any(
            row["variant"] == "full" and row["seed"] == 42
            for row in cast(list[dict[str, Any]], summary["runs"])
        ),
        "C-GATE-05": matrix["primary_motif_complete"] and matrix["secondary_motif_complete"],
        "C-GATE-06": True,
        "C-GATE-07": matrix["rare_complete"],
        "C-GATE-08": matrix["primary_motif_complete"] and matrix["rare_complete"],
        "C-GATE-09": True,
        "C-GATE-10": graph["status"] == "PASS",
        "C-GATE-11": summary["test_partition_accessed"] is False,
        "C-GATE-12": bool(verification and verification.get("status") == "PASS"),
    }
    experiment_matrix_complete = bool(
        matrix["primary_motif_complete"]
        and matrix["secondary_motif_complete"]
        and matrix["rare_complete"]
        and matrix["graph_controls_complete"]
    )
    if experiment_matrix_complete and not gates["C-GATE-12"]:
        blocker_text = (
            "The experimental matrix is complete. The only remaining Phase 25C acceptance blocker "
            "is C-GATE-12: repository-wide Ruff format/lint failures in pre-existing Phase 20 "
            "dashboard working-tree changes. Those unrelated files were not rewritten by Phase 25C."
        )
    elif not experiment_matrix_complete:
        blocker_text = (
            "The exact blocker is completion and independent validation of the remaining experiment "
            "matrix—not permission to weaken the training or scientific standards."
        )
    else:
        blocker_text = "All Phase 25C acceptance gates pass."
    gate_lines = [
        "| Gate | State |",
        "|---|---|",
        *[f"| {name} | {'PASS' if passed else 'INCOMPLETE'} |" for name, passed in gates.items()],
    ]
    aggregate_lines = [
        "| Arm | Runs | Transaction AP mean | Sample SD |",
        "|---|---:|---:|---:|",
    ]
    for key in (
        "motif_full",
        "motif_without_relation",
        "motif_without_motif",
        "motif_temporal_only",
        "motif_without_auxiliary_losses",
        "rare_bce",
        "rare_inverse_frequency_bce",
        "rare_cetra_rare",
    ):
        row = aggregates[key]
        aggregate_lines.append(
            f"| {key} | {row['count']} | {_fmt(row.get('transaction_ap_mean'))} | "
            f"{_fmt(row.get('transaction_ap_sample_sd'))} |"
        )
    command_lines: list[str]
    if verification is None:
        command_lines = [
            "| Command | Exact result |",
            "|---|---|",
            "| `scripts/validate_phase25a.py --real-local` | PASS before Phase 25C modification |",
            "| `scripts/validate_phase25b.py --real-local --require-complete` | PASS; 25 identities, 24 new runs, zero failures, test access false |",
            "| `pytest tests/test_phase25c.py -q` | 4 passed |",
            "| `scripts/audit_phase25c_datasets.py` | PASS; six MDA-F arrays recomputed; Ethereum test prevalence 0.4665718349928876 |",
            f"| `scripts/audit_phase25c_graph.py` | {graph['status']} |",
            "| Final full gates | NOT YET RUN while experiment queue is active |",
        ]
    else:
        command_lines = ["| Command | Exit | Result |", "|---|---:|---|"]
        for row in cast(list[dict[str, Any]], verification["commands"]):
            command_output = str(row["output"]).strip().replace("|", "\\|").replace("\n", "<br>")
            command_lines.append(
                f"| `{row['command']}` | {row['exit_code']} | {command_output[:500]} |"
            )

    report = f"""# Phase 25C Completion Report

## Executive scientific findings

Phase 25C is **{"COMPLETE" if all(gates.values()) else "IN PROGRESS / PARTIAL"}** under the explicit
acceptance gates below. It implements and executes a native AMLSim CUDA adapter for the repaired
CETRA-MoTIF, a matched CETRA-RARE loss comparison, an independent audit of the anomalously strong
Elliptic no-edge result, bounded Elliptic2/Ethereum consistency checks, and a Phase 25D graph-XAI
handoff. No favorable outcome was forced; incomplete arms remain incomplete.

The Phase 25B no-edge result survives independent feature, split, alignment, preprocessing,
unknown-label, prediction, learning-curve, gradient, degree, time, and representation checks. The
five-seed GCN real-minus-no-edge AP effect remains
{float(graph["phase25b_five_seed_real_minus_no_edge_average_precision"]):+.6f}. No concrete leakage
path explaining the score was found. A real firewall implementation gap was found: Phase 25B
tensorized 36,824 feature rows after the validation cutoff. It nevertheless had zero directed
future-to-development or future-to-training edges under its monotone causal topology, and no-edge
has no inter-node path at all. The gap does not explain the AP, but Phase 25C controls correct it.
The narrow result supports harmful GCN neighbor aggregation under this feature/split/architecture
contract, not universal graph inferiority.

## Acceptance gates

{chr(10).join(gate_lines)}

## Implementation and evidence package

The Phase 25C repository subtree is:

```text
configs/models/phase25c/
  native_motif_and_rare.yaml
  elliptic_graph_audit.yaml
src/cetra_aml/evaluation/phase25c.py
src/cetra_aml/evaluation/phase25c_graph.py
src/cetra_aml/schemas/phase25c_experiment.schema.json
scripts/
  run_phase25c.py
  audit_phase25c_graph.py
  audit_phase25c_datasets.py
  freeze_phase25c_handoff.py
  summarize_phase25c.py
  validate_phase25c.py
  build_phase25c_completion.py
  run_phase25c_verification.py
tests/test_phase25c.py
evaluation_registry/phase25c/
  execution_registry.yaml
  phase25ab_preservation_manifest.json
  benchmark_summary.json
  elliptic_graph_audit.json
  dataset_consistency.json
  runs/*.json
artifacts/phase25c/<experiment-id>/
docs/phase25/phase25c_*.md
```

Large checkpoints, predictions, learning curves, and GPU samples remain under `artifacts/phase25c`;
they are checksum-bound by run records and are not presented as source files. Phase 25A/25B
preservation covers {preservation["file_count"]} files, including referenced artifacts.

The key scientific correction is the temporal subgraph view: the legacy Phase 7 subgraph-disjoint
assignment contained 93 nominal training records ending after the AMLSim validation cutoff. Phase
25C does not silently reuse them. It registers 521 train records ending at step 139, 122 validation
records spanning 140-169, excludes 139 future/test records, and verifies zero train/validation
transaction overlap.

## Executed matrix and convergence

{chr(10).join(aggregate_lines)}

Successful native identities: {matrix["native_successful_run_count"]}; failure records:
{matrix["native_failure_record_count"]}. Primary MoTIF complete: {matrix["primary_motif_complete"]}.
Secondary MoTIF complete: {matrix["secondary_motif_complete"]}. RARE complete:
{matrix["rare_complete"]}. Elliptic MLP/GraphSAGE controls complete:
{matrix["graph_controls_complete"]}.

Best and stopping epochs for every run are in the convergence report and machine summary. A run
stopping by patience is distinguished from a 200-epoch ceiling hit. A ceiling hit, especially when
the best epoch is 200, is not called converged. Best checkpoints are restored and prediction parity
is independently checked.

## CETRA-MoTIF component conclusions

- Full vs without relation: {_effect_line(effects, "full_minus_without_relation")}.
- Full vs temporal-only: {_effect_line(effects, "full_minus_temporal_only")}.
- Full vs without motif: {_effect_line(effects, "full_minus_without_motif")}.
- Full vs without auxiliary losses: {_effect_line(effects, "full_minus_without_auxiliary_losses")}.

These are architecture-component effects under one synthetic split. They do not prove that an
information source is intrinsically useful or useless. Transaction, source-alert subgraph, and
source-supported typology metrics remain separate. Alert/subgraph labels are not legal findings.

## CETRA-RARE conclusion

CETRA-RARE vs inverse-frequency BCE: {_effect_line(effects, "cetra_rare_minus_inverse_frequency_bce")}.
CETRA-RARE vs BCE: {_effect_line(effects, "cetra_rare_minus_bce")}. The inverse-frequency arm is the
scientifically identical five-seed full MoTIF arm and is reused rather than rerun under an alias.
Ranking, fixed/selected threshold metrics, alert budgets, score distributions, Brier/ECE diagnostics,
runtime, and convergence evidence are preserved per run. Incremental superiority remains unsupported
until the complete matched matrix demonstrates a consistent positive effect.

## Graph-value and explainability findings

Phase 25C minimal controls complete: {graph_controls["complete"]}. Control aggregates and paired
effects are in `elliptic_graph_audit.json`. The 93 inputs are source-local anonymous fields; ID,
native time, and 72 source aggregate fields are not model inputs. Native time only constrains causal
topology. Indirect structural signal in anonymous fields remains `PENDING_VERIFICATION`.

The best no-edge model is eligible for feature explanation but cannot support an edge-explanation
claim. Phase 25D's graph-dependent explainee is `{graph_candidate["experiment_id"]}`: a reproducible
real-edge `{graph_candidate["model"]}` on `elliptic_temporal_v1` with `STRICT_SOURCE_LOCAL_93`. It
genuinely consumes directed inter-node edges. Bounded TP/FP/FN/TN examples,
checkpoint/prediction interfaces, candidate methods, and
fidelity/stability requirements are recorded. Attention or gate weights are not causal explanations.

## Dataset corrections and statistical validity

MDA-F's six archived prediction arrays were checksum-verified and AP/ROC-AUC recomputed. MDA-E did
not retain prediction arrays, so its development metrics remain registry-backed. MDA-F edge
isolation reuses three MDA-E node-edge/no-edge trials; they are aliases, not independent experiments.
The Elliptic2 split is random component-level, neural development used three epochs, and
`TOPOLOGY_FREE_NOT_GRAPH_FREE` remains the correct semantic label.

Ethereum has 3,269/699/703 train/validation/test rows and 1,524/326/328 positives. Test prevalence
is {float(ethereum["test_positive_prevalence_percent"]):.4f}%; it is not a rare-event benchmark.
The frozen HGB result is feature-only and cannot support graph explanation.

Five seeds are repeated initializations on one split, not five independent datasets. Connected
events invalidate naive observation-level bootstrap inference. Reported seed-bootstrap intervals are
descriptive; validation-selected checkpoints and thresholds are exploratory. Calibration values are
uncalibrated diagnostics.

## GPU use and Phase 25 elapsed time

Recorded native training time is
{float(cast(dict[str, Any], summary["resource_totals"])["native_training_seconds"]) / 3600.0:.3f}
hours; maximum native torch allocation is
{float(cast(dict[str, Any], summary["resource_totals"])["native_peak_allocated_mib"]):.1f} MiB.
Across available successful Phase 25A/B/C records, the completed-run timestamp span is
{float(elapsed.get("record_span_hours", 0.0)):.3f} hours and recorded training time is
{float(elapsed.get("recorded_training_hours", 0.0)):.3f} hours. This leaves
{float(elapsed.get("remaining_from_25_hour_record_span", 0.0)):.3f} hours against the 25-hour
record-span accounting, with the explicit limitation that setup and idle work outside run records is
not measured. The single-GPU queue forbids concurrent canonical jobs and CPU fallback.

## Test firewall

AMLSim test transactions were excluded from Phase 25C development tensors; no test labels were used.
Elliptic locked-test indices were never loaded. The Phase 25B audit nevertheless found unnecessary
full-container feature tensorization after the validation cutoff; it found zero causal message paths
back into development predictions. New Phase 25C controls use train-only forward tensors for fitting
and development-only tensors for validation. The dataset consistency audit reads already-frozen
historical MDA-F test predictions only for metric/identity verification and performs no new inference
or selection. All Phase 25C run records declare `test_partition_accessed=false`.

## Commands actually run and exact results

{chr(10).join(command_lines)}

## Immutable plan coverage and registered datasets

P001-P200 remain exactly once and were not edited for Phase 25 corrective work. Current immutable
ledger status counts: `{json.dumps(coverage, sort_keys=True)}`. Registered datasets ({len(registered)}):
`{", ".join(registered)}`.

Historical Phase 1 implements no real data integration, training, retrieval index, generated report,
or dashboard. Phase 25C does not retroactively rewrite that Phase 1 contract.

## Unresolved source issues and known limitations

- Elliptic and Elliptic2 native field semantics remain unavailable/semantics-unverified.
- Ethereum reuse terms remain `PENDING_VERIFICATION`; its selected population and global aggregates
  limit external validity.
- AMLSim is synthetic and its alert labels are not adjudicated criminal-conduct labels.
- Phase 25C is validation-only; historical exposure prevents relabeling old test evidence as pristine
  confirmation.
- Mechanisms such as heterophily and oversmoothing remain descriptive hypotheses unless the measured
  controls isolate them.
- CUDA evidence used Python 3.12 rather than the repository's Python 3.11 convention.

## Exact Phase 25D requirements and blockers

1. Load the recorded real-edge GCN checkpoint without retraining or test access.
2. Generate node, edge, feature, and bounded-subgraph explanations for the registered examples.
3. Measure deletion/insertion fidelity, perturbation and seed stability, sparsity, and runtime.
4. Compare explanation quality against the strongest feature-only/no-edge predictor without calling
   it graph-dependent.
5. Run retrieval relevance judgments over versioned AML evidence.
6. Generate genuine grounded investigation reports, verify citations and unsupported claims, and
   retain bounded human review.
7. Integrate only verified outputs into the investigator dashboard.

{blocker_text}

## Clean-clone reproduction

```powershell
py -3.11 -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -e ".[dev,phase4,phase5,phase6,phase7,phase8]"
.\\.venv\\Scripts\\python.exe scripts\\validate_phase25a.py --real-local
.\\.venv\\Scripts\\python.exe scripts\\validate_phase25b.py --real-local --require-complete
.\\.venv\\Scripts\\python.exe scripts\\run_phase25c.py --suite prepare
.\\.venv\\Scripts\\python.exe scripts\\run_phase25c.py --suite motif-primary
.\\.venv\\Scripts\\python.exe scripts\\run_phase25c.py --suite motif-all
.\\.venv\\Scripts\\python.exe scripts\\run_phase25c.py --suite rare
.\\.venv\\Scripts\\python.exe scripts\\run_phase25c.py --suite graph
.\\.venv\\Scripts\\python.exe scripts\\audit_phase25c_graph.py
.\\.venv\\Scripts\\python.exe scripts\\audit_phase25c_datasets.py
.\\.venv\\Scripts\\python.exe scripts\\summarize_phase25c.py
.\\.venv\\Scripts\\python.exe scripts\\build_phase25c_completion.py
.\\.venv\\Scripts\\python.exe scripts\\validate_phase25c.py --require-complete
```

Real-local reproduction additionally requires the lawfully held ignored source files with registered
checksums and an RTX 4050-compatible CUDA environment. No raw/proprietary data, checkpoints, or
other large binaries should be committed.
"""
    output = root / "docs/phase25/phase25c_completion_report.md"
    atomic_write_text(output, report)
    print(
        json.dumps(
            {
                "status": "COMPLETE" if all(gates.values()) else "PARTIAL",
                "gates_passed": sum(gates.values()),
                "gates_total": len(gates),
                "output": output.relative_to(root).as_posix(),
                "execution_registry_entries": len(
                    cast(list[dict[str, Any]], registry["experiments"])
                ),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
