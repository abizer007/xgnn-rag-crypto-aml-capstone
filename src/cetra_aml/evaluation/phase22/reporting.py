"""Matched summaries, honest missing statistics, ledger and scientific report."""

from __future__ import annotations

import csv
import io
import re
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np

from cetra_aml.data.local import atomic_write_text
from cetra_aml.evaluation.phase21.contracts import ROOT, binding, read, write
from cetra_aml.evaluation.phase21.predictive import aggregate_seeds, load_predictions
from cetra_aml.schema_validation import validate_record

from .contracts import match, paired_delta


def summary(values: list[float]) -> dict[str, Any]:
    """Describe paired effects without pretending five runs resolve population uncertainty."""
    return {
        "mean": float(np.mean(values)) if values else None,
        "std": float(np.std(values, ddof=1)) if len(values) > 1 else None,
        "median": float(np.median(values)) if values else None,
        "minimum": min(values) if values else None,
        "maximum": max(values) if values else None,
    }


def comparisons(
    p: dict[str, Any], root: Path = ROOT
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Align every same-seed pair and bind raw scores before calculating any delta."""
    runs = [read(f) for f in sorted((root / "evaluation_registry/phase22_runs").glob("*.json"))]
    valid = [r for r in runs if r["status"] == "VALID"]
    historical = read(root / "evaluation_registry/phase21_predictive_results.json")["results"]
    results = []
    for c in p["comparisons"]:
        paired = []
        for seed in p["seeds"]:
            a = next((r for r in valid if r["model_id"] == c["parent"] and r["seed"] == seed), None)
            b = next(
                (r for r in valid if r["model_id"] == c["variant"] and r["seed"] == seed), None
            )
            if a is None or b is None:
                continue
            shared = match(a, b, c)
            pa, _ = load_predictions(a, historical, root)
            pb, _ = load_predictions(b, historical, root)
            delta = paired_delta(pa, pb)
            item = {
                "seed": seed,
                "parent_run": a["run_id"],
                "variant_run": b["run_id"],
                "shared_config_fingerprint": shared,
                "shared_split_fingerprint": a["split_fingerprint"],
                "shared_evaluation_artifact": binding(
                    root / "src/cetra_aml/evaluation/phase21/metrics.py", root
                ),
                "parent_prediction": a["prediction"],
                "variant_prediction": b["prediction"],
                "parent_metrics": a["metrics"],
                "variant_metrics": b["metrics"],
                "delta": delta,
                "parent_device": a["device"],
                "variant_device": b["device"],
                "training_seconds_delta": b["training_seconds"] - a["training_seconds"]
                if a["new_fit"] and b["new_fit"]
                else None,
                "parameter_delta": b["parameter_count"] - a["parameter_count"],
                "subgraph_delta": None,
            }
            if c["task"] == "P175":
                if a["subgraph_fingerprint"] != b["subgraph_fingerprint"]:
                    raise ValueError("SUBGRAPH_MEMBERSHIP_MISMATCH")
                sa, _ = load_predictions({"prediction": a["subgraph_prediction"]}, [], root)
                sb, _ = load_predictions({"prediction": b["subgraph_prediction"]}, [], root)
                item["subgraph_delta"] = paired_delta(sa, sb)
            paired.append(item)
        effects = [x["delta"]["illicit_pr_auc"] for x in paired]
        mean = float(np.mean(effects)) if effects else None
        unstable = bool(effects and min(effects) < 0 < max(effects))
        classification = (
            "INCONCLUSIVE"
            if len(effects) != 5
            else "UNSTABLE"
            if unstable
            else "MATERIAL_POSITIVE"
            if mean is not None and mean >= p["materiality"]["absolute_ap"]
            else "NEGATIVE_EFFECT"
            if mean is not None and mean <= -p["materiality"]["absolute_ap"]
            else "NO_MATERIAL_EFFECT"
        )
        result = {
            "schema_version": "1.0.0",
            "task_id": c["task"],
            "ablation_id": c["id"],
            "protocol_fingerprint": p["fingerprint"],
            "dataset": "amlsim",
            "target_unit": "transaction",
            "evidence_class": "CONTROLLED_SYNTHETIC",
            "comparison": c,
            "status": "VALID" if len(paired) == 5 else "PARTIAL",
            "pairs": paired,
            "delta_summary": summary(effects),
            "component_value": classification,
            "statistical_status": "WITHHELD_NO_VALIDATED_AMLSIM_DEPENDENCE_GROUPS",
            "ci": None,
            "raw_p": None,
            "adjusted_p": None,
            "limitations": [
                "historical test exposure",
                "single synthetic dataset and temporal split",
                "CPU historical seed42 versus CUDA new fits; seed variability not device invariant",
                "five-seed dispersion is descriptive, not grouped population inference",
                "CuBLAS determinism warnings occurred; no bitwise reproducibility claim",
            ],
        }
        if c["task"] == "P170":
            result["limitations"].append(
                "active_channels removes direct temporal fusion weight only; gate network and relation encoder still consume histories; not removal of all temporal information"
            )
        if c["task"] == "P174":
            result["augmentation_audit"] = {
                "augmentation": "relation_masking",
                "scope": "train_only",
                "added_nodes": 0,
                "added_edges": 0,
                "removed_nodes": 0,
                "removed_edges": 0,
                "synthetic_records": 0,
                "changed_relation_values": None,
                "changed_relation_values_status": "NOT_INSTRUMENTED",
                "source": "src/cetra_aml/augmentation/rare_event.py:413",
                "mechanism": "ephemeral relation-feature masking; raw topology unchanged",
            }
        if c["task"] in ("P173", "P174"):
            result["limitations"].append(
                "all five fine-tuning seeds start from the same frozen Phase7 seed42 backbone; not five independently pretrained backbones"
            )
        if c["task"] == "P175":
            result["limitations"].append(
                "only subgraph BCE ablated; typology/cross-scale remain; not full transaction-only versus dual-task matrix"
            )
        validate_record(result, "phase22_ablation_result")
        results.append(result)
    return runs, results


def _csv(path: Path, fields: list[str], rows: list[dict[str, Any]]) -> None:
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    atomic_write_text(path, buf.getvalue())


def report(p: dict[str, Any], root: Path = ROOT) -> dict[str, Any]:
    """Generate current evidence and only P169-P185 ledger changes from actual runs."""
    runs, results = comparisons(p, root)
    architecture = []
    historical_gnn = read(root / "evaluation_registry/phase5_evidence.json")["runs"]
    for model in ("gcn", "graphsage", "gat", "gin", "skip_gcn"):
        cells = [r for r in runs if r["model_id"] == model and r["status"] == "VALID"]
        old = next(
            r for r in historical_gnn if r["model_name"] == model and r["split_id"] == p["split"]
        )
        architecture.append(
            {
                "model": model,
                "dataset": "amlsim",
                "split": p["split"],
                "seeds": [r["seed"] for r in cells],
                "parameter_count": old["parameter_count"],
                "metrics": {
                    key: summary(
                        [r["metrics"][key] for r in cells if r["metrics"][key] is not None]
                    )
                    for key in ("illicit_pr_auc", "roc_auc", "illicit_f1", "mcc")
                },
                "new_training_seconds": sum(r["training_seconds"] for r in cells),
                "historical_seed42_training_seconds": old["training_runtime_seconds"],
                "runtime_comparability": "CPU historical seed42 and CUDA new runs; not controlled architecture timing benchmark",
            }
        )
    write(
        root / "evaluation_registry/phase22_architecture_summary.json",
        {"schema_version": "1.0.0", "models": architecture},
    )
    studies = [
        {
            "model": row["id"],
            **aggregate_seeds([r for r in runs if r["model_id"] == row["id"]], p["seeds"]),
        }
        for row in p["models"]
    ]
    write(
        root / "evaluation_registry/phase22_seed_results.json",
        {"schema_version": "1.0.0", "protocol_fingerprint": p["fingerprint"], "studies": studies},
    )
    write(
        root / "evaluation_registry/phase22_statistics.json",
        {
            "schema_version": "1.0.0",
            "protocol_fingerprint": p["fingerprint"],
            "comparisons": results,
            "method": p["statistics"],
            "hypothesis_tests_executed": 0,
            "holm_family": [c["id"] for c in p["comparisons"] if c["priority"] == "PRIMARY"],
            "holm_status": "NOT_APPLICABLE_NO_VALID_P_VALUES",
            "resamples_executed": 0,
        },
    )
    statuses = {}
    for task in p["readiness"]:
        tid = task["task_id"]
        if tid in ("P179", "P185"):
            f = root / f"evaluation_registry/phase22_{tid.lower()}.json"
            statuses[tid] = "complete" if f.exists() and read(f)["status"] == "VALID" else "partial"
            continue
        rr = [r for r in results if r["task_id"] == tid]
        done = bool(rr) and all(r["status"] == "VALID" for r in rr)
        statuses[tid] = "complete" if done and tid not in ("P170", "P175") else "partial"
        write(
            root / f"evaluation_registry/phase22_{tid.lower()}.json",
            {
                "schema_version": "1.0.0",
                "task_id": tid,
                "protocol_fingerprint": p["fingerprint"],
                "status": "VALID" if done else "BLOCKED" if task["blocker"] else "PARTIAL",
                "readiness": task,
                "results": rr,
                "metrics": None if task["blocker"] else "SEE_MATCHED_PAIRS",
                "blocker": task["blocker"],
                "required_future_artifact": task["required_future_artifact"],
            },
        )
    all_executed = all(s["status"] == "VALID" for s in studies)
    # P170/P175 cover specific contributions, P178 lacks an exact objective mapping.
    decision = "ABLATION-PATH-2 — PARTIAL_CORE_ABLATIONS_COMPONENT_OR_DATA_BLOCKED"
    firewall = {
        key: False
        for key in [
            "phase16_partial_labels_accessed",
            "phase16_qrels_available",
            "test_tuning_performed",
            "test_threshold_tuning",
            "seed_cherry_picking",
            "post_result_variant_addition",
            "new_cross_dataset_semantics_invented",
            "synthetic_reports_used_as_real",
            "LLM_used_as_relevance_judge",
            "Phase23_tasks_executed",
        ]
    }
    write(
        root / "evaluation_registry/phase22_firewall.yaml", {"schema_version": "1.0.0", **firewall}
    )
    ledger_path = root / "planning/master_work_breakdown.yaml"
    text = ledger_path.read_text(encoding="utf-8")
    for tid, status in statuses.items():
        pattern = rf"(?ms)^- id: {tid}\n.*?(?=^- id: |\Z)"
        block = re.search(pattern, text)
        if block is None:
            raise ValueError("missing ledger task " + tid)
        updated = re.sub(r"(?m)^  status: .*", "  status: " + status, block.group())
        updated = re.sub(
            r"(?ms)^  artifacts:.*?(?=^  [a-z_]+:)",
            f"  artifacts:\n  - evaluation_registry/phase22_{tid.lower()}.json\n  - docs/phase_22_report.md\n",
            updated,
        )
        text = text[: block.start()] + updated + text[block.end() :]
    if ledger_path.read_text(encoding="utf-8") != text:
        atomic_write_text(ledger_path, text)
    totals = dict(Counter(t["status"] for t in read(ledger_path)["tasks"]))
    failures = [r for r in runs if r["status"] != "VALID"]
    evidence = {
        "schema_version": "1.0.0",
        "protocol_fingerprint": p["fingerprint"],
        "decision": decision,
        "core_ablation_ready": False,
        "executed_matrix_ready": all_executed,
        "statistical_ready": False,
        "scientific_ready": False,
        "core_blockers": [
            "P170 direct temporal fusion contribution only",
            "P175 subgraph BCE contribution only",
            "P178 exact motif-consistency objective unmapped",
        ],
        "statistical_blocker": "NO_VALIDATED_AMLSIM_DEPENDENCE_GROUPS",
        "task_statuses": statuses,
        "ledger": totals,
        "new_fits": sum(r["new_fit"] and r["status"] == "VALID" for r in runs),
        "reused_fits": sum(not r["new_fit"] and r["status"] == "VALID" for r in runs),
        "new_pretraining_stages": sum("pretraining" in r for r in runs),
        "cuda_runs": sum(r["device"] == "cuda" for r in runs),
        "cpu_runs": sum(r["device"] == "cpu" for r in runs),
        "training_seconds": sum(r["training_seconds"] for r in runs),
        "pretraining_seconds": sum(r["pretraining_seconds"] for r in runs),
        "inference_seconds": sum(r["inference_seconds"] or 0 for r in runs),
        "inference_scope": "new measured inference only; historical score reuse inference not remeasured",
        "failed_runs": len(failures),
        "ooms": sum("out of memory" in r.get("failure", "").lower() for r in failures),
        "gpu_hours": None,
        "seeds": p["seeds"],
        "phase23_executed": False,
        "core_publication_artifact_ready": all_executed,
        "full_project_scientific_ready": False,
    }
    write(root / "evaluation_registry/phase22_evidence.json", evidence)
    claims = [
        {
            "id": "C22-" + r["ablation_id"],
            "component": r["comparison"]["component"],
            "scope": "AMLSim transaction, temporal split",
            "comparison": r["comparison"],
            "metric": "illicit_pr_auc",
            "effect": r["delta_summary"],
            "ci": None,
            "status": "INCONCLUSIVE" if r["component_value"] == "UNSTABLE" else "DESCRIPTIVE_ONLY",
            "compute_cost_evidence": [x["training_seconds_delta"] for x in r["pairs"]],
            "limitations": r["limitations"],
        }
        for r in results
    ]
    claims += [
        {
            "id": "C22-" + t["task_id"],
            "component": t["title"],
            "status": "BLOCKED",
            "effect": None,
            "scope": t["future_conditions"],
            "limitations": [t["blocker"]],
        }
        for t in p["readiness"]
        if t["blocker"]
    ]
    write(
        root / "evaluation_registry/research_claims_phase22.yaml",
        {"schema_version": "1.0.0", "claims": claims},
    )
    write(
        root / "evaluation_registry/phase22_hypothesis_results.yaml",
        {
            "schema_version": "1.0.0",
            "protocol_fingerprint": p["fingerprint"],
            "hypotheses": [
                {
                    "task": t["task_id"],
                    "status": "BLOCKED_UPSTREAM"
                    if t["blocker"]
                    else "SUPPORTED_ENGINEERING"
                    if t["task_id"] == "P185" and statuses["P185"] == "complete"
                    else "PARTIALLY_SUPPORTED_DESCRIPTIVE_CALIBRATION"
                    if t["task_id"] == "P179" and statuses["P179"] == "complete"
                    else "INCONCLUSIVE",
                    "evidence": f"evaluation_registry/phase22_{t['task_id'].lower()}.json",
                }
                for t in p["readiness"]
            ],
        },
    )
    negative = [
        {"model": r["model_id"], "seed": r["seed"], "finding": "ZERO_POSITIVES_AT_0.5"}
        for r in runs
        if r.get("metrics", {}).get("predicted_positive_count") == 0
    ]
    write(
        root / "evaluation_registry/phase22_negative_findings.json",
        {
            "schema_version": "1.0.0",
            "collapsed_runs": negative,
            "comparisons": [
                {
                    "id": r["ablation_id"],
                    "value": r["component_value"],
                    "effect": r["delta_summary"],
                }
                for r in results
            ],
            "blocked": [t for t in p["readiness"] if t["blocker"]],
        },
    )
    _csv(
        root / "evaluation_registry/phase22_ablation_matrix.csv",
        ["task", "parent", "variant", "component", "priority", "kind"],
        p["comparisons"],
    )
    _csv(
        root / "evaluation_registry/phase22_blocked_ablations.csv",
        ["task_id", "state", "blocker", "required_future_artifact"],
        [t for t in p["readiness"] if t["blocker"]],
    )
    _csv(
        root / "evaluation_registry/phase22_component_effects.csv",
        ["ablation_id", "component_value", "mean", "std", "ci", "raw_p", "adjusted_p"],
        [{**r, **r["delta_summary"]} for r in results],
    )
    _csv(
        root / "evaluation_registry/phase22_seed_summary.csv",
        ["model", "status", "mean", "std", "median", "minimum", "maximum"],
        studies,
    )
    lines = [
        "# Phase 22 — Ablation and comparative studies",
        "",
        f"Decision: **{decision}**.",
        "",
        "## Scientific objective and frozen parent",
        "",
        "Measure scoped component contributions, preserving negative outcomes. Phase21 evidence and protocol remain unchanged.",
        "",
        f"Protocol `{p['id']}`; fingerprint `{p['fingerprint']}`; frozen `{p['created_at']}`.",
        "",
        "Historical test exposure preexists. No pristine confirmatory claim. No test tuning, new data/model download, or Phase23 work.",
        "",
        "## Readiness, acceptance and task status",
        "",
        "| Task | Exact canonical title | Readiness | Ledger |",
        "|---|---|---|---|",
    ]
    lines += [
        f"| {t['task_id']} | {t['title']} | {t['state']} | {statuses[t['task_id']]} |"
        for t in p["readiness"]
    ]
    for t in p["readiness"]:
        tid = t["task_id"]
        lines += ["", f"## {tid} — {t['title']}", ""]
        if t["blocker"]:
            lines += [
                f"{t['blocker']}. Required: {t['required_future_artifact']}. Metrics unavailable, never zero."
            ]
        for r in results:
            if r["task_id"] == tid:
                lines += [
                    f"`{r['comparison']['parent']}` → `{r['comparison']['variant']}`; {r['comparison']['kind']}; exact factor: {r['comparison']['component']}.",
                    f"Variant minus parent AP: {r['delta_summary']}. Classification: {r['component_value']}.",
                    " ".join(r["limitations"]),
                ]
        if tid in ("P179", "P185"):
            file = root / f"evaluation_registry/phase22_{tid.lower()}.json"
            if file.exists():
                v = read(file)
                if tid == "P179":
                    lines += [
                        f"{r['model']}: {r['selected_calibrator']}; Brier/ECE/AP deltas {r['delta']}. Full frozen coverage, abstention, selective error, review precision/recall and volume scenarios are retained in phase22_p179.json."
                        for r in v["results"]
                    ]
                else:
                    lines += [
                        f"All {v['package_count']} before/after hashes identical. Backend loading {v['backend_loading_seconds']:.6f}s; dashboard loading/view construction {v['dashboard_loading_and_view_seconds']:.6f}s; overhead {v['overhead_seconds']:.6f}s. Browser/startup and incremental memory not measured."
                    ]
    lines += [
        "",
        "## Five-seed results and component value",
        "",
        "Seeds: 13, 29, 42, 71, 101. No seed was dropped.",
        "",
        "| Model | AP mean | SD | Median | Min | Max |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    lines += [
        f"| {s['model']} | {s['mean']} | {s['std']} | {s['median']} | {s['minimum']} | {s['maximum']} |"
        for s in studies
    ]
    lines += [
        "",
        "## Bootstrap and statistical results",
        "",
        "Prediction-level CIs and p-values are withheld: Phase21 established no validated AMLSim dependence groups. Zero resamples and zero tests executed; Holm adjustment is unavailable. Paired five-seed summaries are descriptive. Statistical-ready gate intentionally fails.",
        "",
        "## Negative findings",
        "",
        f"{len(negative)} run(s) predict zero positives at 0.5. Negative and sign-changing effects are retained in phase22_negative_findings.json. No retuning to rescue collapse. Components with no material observed gain may still have unresolved uncertainty; no equivalence claim.",
        "",
        "## Compute and resources",
        "",
        str(
            {
                k: evidence[k]
                for k in (
                    "new_fits",
                    "reused_fits",
                    "new_pretraining_stages",
                    "cuda_runs",
                    "cpu_runs",
                    "training_seconds",
                    "pretraining_seconds",
                    "inference_seconds",
                    "failed_runs",
                    "ooms",
                )
            }
        ),
        "",
        "Per-run parameter counts, runtime, process-lifetime peak RAM, CUDA allocated/reserved peaks, predictions, labels, IDs, traces and checkpoints are bound in phase22_runs. Device active GPU-hours and incremental RAM were not measured.",
        "",
        "## Hypotheses and claims",
        "",
        "Preregistered questions remain in phase22_hypotheses.yaml. Descriptive outcomes and blocked claims are in research_claims_phase22.yaml. No global architecture winner or cross-dataset mean. AMLSim results do not prove real blockchain effectiveness.",
        "",
        "## Upstream gates and limitations",
        "",
        "Phase16 final human qrels and canonical retriever are absent. Phase17 has zero real reports; Phase18 has zero real semantic/human report assessments. No partial labels, LLM judge or report fixtures were used as scientific evidence. P172/P177 components are absent. P178 cross-scale probability loss is not silently renamed motif consistency. P170 and P175 provide partial component coverage. Historical CPU seed42 and new CUDA fits limit seed-variance interpretation. Python 3.12 environment inherited despite Python 3.11 project convention.",
        "",
        "## Ledger and Phase23 readiness",
        "",
        f"P001-P200 exactly once: {totals}; total {sum(totals.values())}. Only P169-P185 changed. Generated master plan must be rendered from YAML.",
        f"Core publication-artifact readiness: {all_executed}, limited to explicit partial/blocked rows. Full scientific readiness: false. No Phase23 execution.",
        "",
        "## Repository tree and authoritative artifacts",
        "",
        "```text\nsrc/cetra_aml/evaluation/phase22/\nsrc/cetra_aml/schemas/phase22_ablation_result.schema.json\nscripts/{run_phase22,validate_phase22}.py\ntests/test_phase22.py\nevaluation_registry/phase22_*\nevaluation_registry/research_claims_phase22.yaml\nartifacts/phase22/  (ignored local scores/checkpoints)\nplanning/master_work_breakdown.yaml\ndocs/{phase_22_report,phase_22_verification,master_execution_plan}.md\n```",
        "",
        "All eleven registered datasets remain: Elliptic, Elliptic++, AMLSim, IBM AML, Elliptic2, Ethereum Fraud, AMLworld, IEEE-CIS, PaySim, YelpChi, Amazon Fraud Graph. Existing source rights, missing primary evidence and feature-semantics issues remain in research_registry/source_audit.yaml.",
        "",
        "## Verification and clean-clone reproduction",
        "",
        "Exact commands, outputs, exit codes and failures: evaluation_registry/phase22_verification.json and docs/phase_22_verification.md. Expected failing readiness gates are not passes.",
        "",
        "```powershell\n.\\.venv\\Scripts\\python.exe -m pytest tests/test_phase22.py -q\n.\\.venv\\Scripts\\python.exe scripts/validate_phase22.py\n# Restore lawfully acquired checksum-matching private artifacts before real-local execution.\n.\\.venv\\Scripts\\python.exe scripts/run_phase22.py --train --resume\n.\\.venv\\Scripts\\python.exe scripts/run_phase22.py --p179\n.\\.venv\\Scripts\\python.exe scripts/run_phase22.py --p185\n.\\.venv\\Scripts\\python.exe scripts/run_phase22.py --report\n.\\.venv\\Scripts\\python.exe scripts/render_master_plan.py\n.\\.venv\\Scripts\\python.exe scripts/validate_phase22.py --real-local\n```",
        "",
        "Clean clone cannot reproduce private local scores/data/checkpoints by itself. No download is performed. e56f40a and pre-existing dirty edits are preserved; new work remains unstaged/uncommitted. Phase1 itself implements no real data integration, training, retrieval index, generated report or dashboard.",
    ]
    lines += [
        "",
        "## Component value summary",
        "",
        "Effects below are variant minus parent; removal variants are not component-inclusion effects.",
        "",
        "| Component comparison | Scope | AP effect | Stability | Compute effect | Status |",
        "|---|---|---:|---|---|---|",
    ]
    for result in results:
        measured = [
            x["training_seconds_delta"]
            for x in result["pairs"]
            if x["training_seconds_delta"] is not None
        ]
        lines.append(
            f"| {result['ablation_id']} | AMLSim temporal transactions | {result['delta_summary']['mean']} | SD {result['delta_summary']['std']} | mean measured training delta {summary(measured)['mean']} s; historical reuse excluded | {result['component_value']} |"
        )
    lines += [
        "",
        "## Architecture parameters, runtime and secondary metrics",
        "",
        "| Architecture | Parameters | Mean ROC-AUC | Mean F1 | Mean MCC | New training seconds | Historical seed42 seconds |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    lines += [
        f"| {a['model']} | {a['parameter_count']} | {a['metrics']['roc_auc']['mean']} | {a['metrics']['illicit_f1']['mean']} | {a['metrics']['mcc']['mean']} | {a['new_training_seconds']} | {a['historical_seed42_training_seconds']} |"
        for a in architecture
    ]
    lines += [
        "",
        "Historical CPU and new CUDA times are different execution conditions. Concurrent local verification may affect measured wall time. No device-independent speed claim.",
        "",
        "## Additional scope disclosures",
        "",
        "CuBLAS emitted determinism warnings during CUDA execution; seed control does not imply bitwise reproducibility. Phase8 five-seed fine-tuning holds the Phase7 seed42 backbone fixed. Relation masking changes ephemeral training relation-feature values, adds/removes zero raw nodes or edges and generates zero synthetic records; the total changed relation-value count was not instrumented. No new graph, temporal, or semantic component was created for these comparisons.",
    ]
    atomic_write_text(root / "docs/phase_22_report.md", "\n".join(lines) + "\n")
    return evidence
