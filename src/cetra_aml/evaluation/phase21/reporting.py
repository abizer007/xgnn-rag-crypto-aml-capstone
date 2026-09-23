"""Machine-readable claims, conservative ledger updates and reproducible handoff."""

from __future__ import annotations

import collections
import re
import subprocess
from pathlib import Path
from typing import Any

from cetra_aml.data.local import atomic_write_text

from .contracts import ROOT, binding, read, write
from .lanes import historical_lanes

COMPLETE = {151, 152, 153, 166, 167, 168}


def report(p: dict[str, Any], root: Path = ROOT) -> None:
    """Generate reviewable evidence without promoting unsupported scientific lanes."""
    historical_lanes(p, root)
    predictive = read(root / "evaluation_registry/phase21_predictive_results.json")["results"]
    studies = read(root / "evaluation_registry/phase21_seed_results.json")["studies"]
    statistics = read(root / "evaluation_registry/phase21_statistics.json")["comparisons"]
    readiness = read(root / "evaluation_registry/phase21_model_eligibility.yaml")["task_readiness"]
    statuses = {
        r["id"]: ("complete" if int(r["id"][1:]) in COMPLETE else "partial") for r in readiness
    }
    path = root / "planning/master_work_breakdown.yaml"
    text = path.read_text(encoding="utf-8-sig")
    for task, status in statuses.items():
        pattern = rf"(?ms)^- id: {task}\n.*?(?=^- id: P\d+\n|\Z)"
        match = re.search(pattern, text)
        if match is None:
            raise ValueError("missing canonical task " + task)
        block = match.group()
        block = re.sub(r"^  status: .*$", f"  status: {status}", block, flags=re.M)
        block = re.sub(
            r"^  artifacts:\s*\[\]$",
            "  artifacts:\n  - evaluation_registry/phase21_evidence.json\n  - docs/phase_21_report.md",
            block,
            flags=re.M,
        )
        text = text[: match.start()] + block + text[match.end() :]
    atomic_write_text(path, text)
    subprocess.run(
        [str(root / ".venv/Scripts/python.exe"), str(root / "scripts/render_master_plan.py")],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    )
    totals = dict(collections.Counter(t["status"] for t in read(path)["tasks"]))
    hypotheses = []
    for index, c in enumerate(statistics, 1):
        hypotheses.append(
            {
                "id": f"H21.{index}",
                "hypothesis": f"{c['comparison']['a']} and {c['comparison']['b']} differ in AP on {c['comparison']['dataset']}",
                "preregistration": "phase21_protocol.yaml primary_comparisons",
                "status": "SUPPORTED" if c["test"]["adjusted_p"] < 0.05 else "INCONCLUSIVE",
                "effect": c["test"]["effect_size_ap"],
                "adjusted_p": c["test"]["adjusted_p"],
                "limitation": "Seed42 conditional paired comparison; historical test exposure; no universal superiority",
            }
        )
    write(
        root / "evaluation_registry/phase21_hypotheses.yaml",
        {
            "schema_version": "1.0.0",
            "protocol_fingerprint": p["fingerprint"],
            "hypotheses": hypotheses,
            "other_hypotheses": "No retrospective confirmatory hypotheses; descriptive negatives below remain exploratory",
        },
    )
    claims = [
        {
            "id": "C21-1",
            "status": "SUPPORTED",
            "claim": "The registered feature baseline exceeds the registered GCN on mean temporal Elliptic AP across the five specified runs",
            "evidence": "phase21_seed_results.json",
            "limitations": [
                "single snapshot",
                "mixed historical CPU/new CUDA execution for neural models",
                "not all possible graph models",
            ],
        },
        {
            "id": "C21-2",
            "status": "PARTIALLY_SUPPORTED",
            "claim": "Some registered neural models show substantial between-run variation on temporal Elliptic",
            "evidence": "phase21_seed_results.json",
            "limitations": ["five runs", "device and seed are not fully separated"],
        },
        {
            "id": "C21-3",
            "status": "INCONCLUSIVE",
            "claim": "Explicit topology has universal incremental value",
            "evidence": "phase21_graph_utility.json",
            "limitations": [
                "matched controls are historical development evidence",
                "unrelated model comparisons cannot establish graph value",
            ],
        },
        {
            "id": "C21-4",
            "status": "BLOCKED_UPSTREAM",
            "claim": "Final retrieval and real generated-report quality",
            "evidence": ["phase21_rag_status.json", "phase21_report_status.json"],
            "limitations": ["no final human qrels", "zero real reports"],
        },
        {
            "id": "C21-5",
            "status": "INCONCLUSIVE",
            "claim": "Bitcoin-to-Ethereum predictive transfer",
            "evidence": "phase21_cross_chain_results.json",
            "limitations": ["no verified common feature and target semantics"],
        },
    ]
    write(
        root / "evaluation_registry/research_claims_phase21.yaml",
        {"schema_version": "1.0.0", "claims": claims},
    )
    firewall = read(root / "evaluation_registry/phase21_firewall.yaml")
    firewall["events"] = [
        {
            "stage": "protocol_freeze",
            "fingerprint": p["fingerprint"],
            "created_at": p["created_at"],
        },
        {
            "stage": "saved_prediction_replay",
            "count": len(predictive),
            "test_role": "frozen assessment only",
        },
        {
            "stage": "five_seed",
            "new_runs": 28,
            "reused_seed42": 7,
            "failed_seed_count": sum(len(s["missing_or_failed_seeds"]) for s in studies),
        },
        {
            "stage": "paired_statistics",
            "comparison_count": len(statistics),
            "selection": "frozen family; all comparisons retained",
        },
    ]
    write(root / "evaluation_registry/phase21_firewall.yaml", firewall)
    audit_path = root / "research_registry/source_audit.yaml"
    audit_text = audit_path.read_text(encoding="utf-8-sig")
    if "SRC-PHASE21-SCOPE" not in audit_text:
        audit_text += "\n  - id: SRC-PHASE21-SCOPE\n    severity: scope_conflict\n    sources:\n      - planning/master_work_breakdown.yaml\n      - evaluation_registry/phase21_protocol.yaml\n    issue: Phase21 user authorization permits independent predictive lanes despite sequential canonical dependencies and blocked upstream human evidence. Historical test exposure and mixed CPU/CUDA seed execution limit inference.\n    resolution: Preserve canonical numbering and upstream statuses. Update only P151-P168 with bounded evidence. P160/P161 remain partial; no pristine-test, transfer, demographic fairness or full scientific readiness claim. Dataset terms and Elliptic2 semantics remain unresolved.\n"
        atomic_write_text(audit_path, audit_text)
    negative = [
        {
            "dataset": r["dataset"],
            "model": r["model"],
            "split": r["split"],
            "finding": "ZERO_PREDICTED_POSITIVES",
            "source": r["id"],
        }
        for r in predictive
        if r["metrics"]["predicted_positive_count"] == 0
    ]
    write(
        root / "evaluation_registry/phase21_negative_findings.json",
        {
            "schema_version": "1.0.0",
            "findings": negative,
            "additional": [
                "Elliptic neural run variability retained",
                "No forced graph-positive conclusion",
                "Cross-chain transfer not evaluable, not a measured performance failure",
                "Non-significant primary comparisons retained",
                "Graph utility historical development controls do not support universal topology gains",
            ],
        },
    )
    new_runs = [r for s in studies for r in s["per_seed"] if r.get("device")]
    evidence = {
        "schema_version": "1.0.0",
        "decision": "EVAL-PATH-2 — PARTIAL_PREDICTIVE_EVALUATION_COMPUTE_OR_DATA_BLOCKED",
        "protocol_fingerprint": p["fingerprint"],
        "predictive_ready": len(predictive) == 46,
        "statistical_ready": len(statistics) == 5 and all(s["status"] == "VALID" for s in studies),
        "scientific_ready": False,
        "task_statuses": statuses,
        "ledger": totals,
        "prediction_sets": len(predictive),
        "five_seed_studies": len(studies),
        "new_training_runs": len(new_runs),
        "reused_training_runs": 7,
        "new_robustness_evaluations": 6,
        "statistical_comparisons": len(statistics),
        "training_seconds": sum(r["training_seconds"] for r in new_runs),
        "neural_cuda_runs": sum(r["device"] == "cuda" for r in new_runs),
        "failed_runs": sum(r["status"] != "VALID" for r in new_runs),
        "ooms": 0,
        "gpu_hours": None,
        "gpu_hours_reason": "per-run total runtime is not device active time",
        "cpu_time": None,
        "cpu_time_reason": "wall times measured; process CPU accounting was not collected",
        "phase22_readiness": "PARTIAL",
        "limitations": [
            "No full scientific readiness: human retrieval/report evidence missing",
            "No pristine-test claim; upstream test exposures precede Phase21",
            "Five-seed neural aggregates mix historical CPU seed42 and new CUDA runs; variation is not pure seed uncertainty",
            "No repeated CUDA seed42 parity smoke was run; successful initial full-batch execution is not a separately recorded smoke",
            "Python 3.12 scientific environment inherited; Python 3.11 not used",
            "Elliptic2 large-context five-seed extension outside bounded compute set",
            "No new rolling, inductive or typology execution; historical evidence explicitly separated",
            "No transfer without feature and unit semantics",
            "Process-lifetime RAM peak is not per-stage incremental peak",
            "No full pipeline latency without report generation",
            "No human interpretability or demographic fairness claims",
            "Source and dataset-file rights issues unchanged",
        ],
        "artifacts": [],
    }
    files = (
        list((root / "evaluation_registry").glob("phase21_*.json"))
        + list((root / "evaluation_registry").glob("phase21_*.yaml"))
        + [root / "evaluation_registry/research_claims_phase21.yaml"]
    )
    files += [
        *(root / "src/cetra_aml/evaluation/phase21").glob("*.py"),
        root / "src/cetra_aml/schemas/phase21_result.schema.json",
        root / "scripts/run_phase21.py",
        root / "scripts/validate_phase21.py",
        root / "tests/test_phase21.py",
        root / "src/cetra_aml/data/local.py",
        root / "data_registry/dataset_roles.yaml",
        root / "tests/test_phase3.py",
        root / "tests/test_registries_and_hygiene.py",
        root / "scripts/validate_phase3.py",
        root / "docs/local_dataset_discovery.md",
    ]
    evidence["artifacts"] = [
        binding(f, root)
        for f in sorted(set(files))
        if f.name not in ("phase21_evidence.json", "phase21_verification.json")
    ]
    write(root / "evaluation_registry/phase21_evidence.json", evidence)
    lines = [
        "# Phase 21 — Unified evaluation and research validation",
        "",
        f"Decision: **{evidence['decision']}**. Predictive and statistical lanes have bounded evidence; full scientific readiness is **false**. No Phase22 execution.",
        "",
        "## 1. Scientific objective",
        "Test task-specific predictive performance, generalization, graph utility and uncertainty without forcing a graph-positive conclusion. No universal AML guilt probability or global cross-dataset average.",
        "",
        "## 2. Upstream gates",
        "Phase16 human qrels and a canonical retriever remain unavailable. Phase17 has zero real reports. Phase18 has no real report/human quality assessment. No partial annotations were read. Phase19 packages and Phase20 engineering remain provisional.",
        "",
        "## 3. Protocol",
        f"Frozen fingerprint: `{p['fingerprint']}`. Date: {p['created_at']}. Raw-score replay and canonical retraining followed freeze. Historical test exposure was already known, so this is not pristine confirmatory evidence.",
        "",
        "## 4. Dataset/task matrix",
        "See `evaluation_registry/phase21_dataset_matrix.yaml` for all 11 registered datasets. Native transaction, account and component tasks remain distinct. Local preparation does not settle dataset-file licensing.",
        "",
        "## 5. Eligibility",
        "46 checksum-verified saved prediction/checkpoint pairs: Elliptic, Elliptic++, Ethereum Fraud, Elliptic2 and AMLSim. Phase7/8 aggregates are historical references; their exported embeddings are not full raw predictions. Other registered datasets have no eligible frozen canonical models.",
        "",
        "## 6. Unified predictive metrics",
        "46 raw-score sets recomputed. AP is primary; ROC-AUC, minority precision/recall/F1, MCC, Brier, ten-bin ECE, prevalence and positive counts are exported. Undefined denominators are null, including MCC and precision under zero-positive collapse. Fixed 0.5 decision threshold; no test calibration.",
        "",
        "## 7. Five-seed predictive results",
        "Seeds: 13, 29, 42, 71, 101. Seven existing seed42 artifacts reused; 28 new fits succeeded. Hyperparameters and validation selection policies stayed frozen. No identical successful seed was retrained.",
        "",
        "| Dataset | Model | AP mean | SD | Median | Min | Max |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for s in studies:
        lines.append(
            f"| {s['dataset']} | {s['model']} | {s['mean']:.6f} | {s['std']:.6f} | {s['median']:.6f} | {s['minimum']:.6f} | {s['maximum']:.6f} |"
        )
    lines += [
        "",
        "Per-seed metrics, checkpoint/prediction bindings, validation traces and resources are retained in `phase21_seed_results.json` and `phase21_seed_runs/`. Neural seed42 is historical CPU; the four new neural seeds use CUDA. These distributions include a device difference and cannot isolate pure seed variance. Zero HGB SD reflects identical fitted predictions under this configuration, not certainty about future populations.",
        "",
        "## 8. Temporal generalization",
        "Random-versus-temporal AP deltas are in `phase21_temporal_results.json`. These are descriptive differences across different test populations. New five-seed studies cover the frozen temporal Elliptic split only. Train-only preprocessing and strict time ordering were checked before new fits.",
        "",
        "## 9. Rolling-fold evaluation",
        "Existing MDA-C fold/control evidence is retained as historical development/rolling evidence, not a new pristine prospective experiment. No iid interpretation of overlapping folds.",
        "",
        "## 10. Inductive evaluation",
        "NOT_EVALUABLE_VALID_SPLIT_UNAVAILABLE. Unique transaction or component rows do not demonstrate unseen-account isolation.",
        "",
        "## 11. Typology-held-out evaluation",
        "Historical AMLSim fan-in holdout evidence is linked, including confusion metrics and limitations. Simulator alerts are not real criminal truth; unseen-class supervised macro-F1 is not invented.",
        "",
        "## 12. Cross-dataset transfer",
        "TRANSFER_NOT_EVALUABLE_FEATURE_SEMANTICS. No verified shared representation or unit/target mapping. No concatenation or zero-filling of semantically absent fields.",
        "",
        "## 13. Bitcoin-to-Ethereum stress",
        "No scientifically defensible shared correspondence between anonymous Bitcoin transaction features and Ethereum account aggregates was established. No score was forced.",
        "",
        "## 14. Graph utility",
        "Matched MDA-E real/no-edge/shuffled development controls are preserved with provenance. Real-minus-no-edge was negative across three prior development seeds. These are not new final-test graph-utility estimates. Feature versus GCN comparisons do not isolate topology.",
        "",
        "## 15. Explanations",
        "Model-appropriate Ethereum TreeSHAP diagnostics are retained from Phase9A. Feature-attribution connectedness is NOT_APPLICABLE; no intrinsic graph masks, causal SHAP interpretation, or human investigator usefulness claim.",
        "",
        "## 16. RAG evaluation",
        "P160: DEPENDENCY_BLOCKED_PHASE16. Wrapper requires completed frozen qrels, selected retriever, final metrics, query-family and sensitivity evidence. No relevance proxies.",
        "",
        "## 17. Generated-report evaluation",
        "P161: DEPENDENCY_BLOCKED_PHASE17_PHASE18. Zero real reports and no human report assessment. Phase18 infrastructure is reused as the future interface; no Qwen recovery or LLM-as-human judge.",
        "",
        "## 18. Operational latency",
        "New training and batch inference wall times are separate from historical Phase19 pre-report and Phase20 dashboard measurements. Cold-start and full-pipeline latency are unavailable, never zero.",
        "",
        "## 19. RAM and VRAM",
        "New receipts record process-lifetime peak working set and CUDA allocated/reserved peaks. Peaks include shared process history and cannot be interpreted as stage increments. Historical tracemalloc figures remain distinct.",
        "",
        "## 20. Robustness",
        "Six frozen seed42 Ethereum tests: HGB and random forest at 5%, 15%, 30% missing measurements. Replaced transformed values with train means (zero), preserved labels, recorded clean-parent bindings, changed counts and AP deltas. No adversarial evasion instructions or invented graph edits.",
        "",
        "## 21. Fairness and governance",
        "Frozen Phase11 capacity/abstention evidence is preserved by model/task. This is operational governance, not demographic fairness. Deprioritized, abstained and below-threshold entities are not automatically benign. New subgroup analysis remains incomplete.",
        "",
        "## 22. Bootstrap",
        "2,000 deterministic percentile resamples, 95% intervals, seed 210167. Elliptic resamples whole native time steps; Ethereum resamples benchmark accounts. Intervals are conditional on group independence; few temporal blocks and unobserved cross-account relations limit inference. Undefined replicates are counted, not silently replaced. Elliptic2 and AMLSim intervals are withheld without suitable bound dependence groups.",
        "",
        "## 23. Significance and effect sizes",
        "Five frozen seed42 paired comparisons, two-sided group score permutation with 2,000 draws and Holm correction. Confidence intervals use paired grouped bootstrap. Seed-level tests are not substituted for prediction-level inference.",
        "",
        "| Dataset | A minus B | AP effect | Raw p | Holm p | 95% CI |",
        "|---|---|---:|---:|---:|---|",
    ]
    for c in statistics:
        t = c["test"]
        ci = c["ci"]["intervals"]["illicit_pr_auc"]
        lines.append(
            f"| {c['comparison']['dataset']} | {c['comparison']['a']} - {c['comparison']['b']} | {t['effect_size_ap']:.6f} | {t['raw_p']:.6f} | {t['adjusted_p']:.6f} | [{ci['low']:.6f}, {ci['high']:.6f}] |"
        )
    lines += (
        [
            "",
            "Non-significance does not establish equivalence. Seed42 paired inference and five-run dispersion answer different questions.",
            "",
            "## 24. Hypotheses",
            "The five primary model comparisons were frozen in the protocol. `phase21_hypotheses.yaml` records all outcomes. Other observations are descriptive, not retrospectively preregistered hypotheses.",
            "",
            "## 25. Claims",
            "See `research_claims_phase21.yaml`. No global novelty, state-of-the-art, deployment, universal graph benefit or cross-chain success claim.",
            "",
            "## 26. Negative findings",
            f"{len(negative)} saved result sets predicted zero positives at 0.5. Temporal Elliptic neural models show large between-run variability. The feature baseline exceeds the registered GCN in this bounded study. Matched historical graph controls do not establish universal topology gains. Non-significant statistical comparisons remain visible.",
            "",
            "## 27. Limitations",
        ]
        + [f"- {v}" for v in evidence["limitations"]]
        + [
            "",
            "## 28. P151-P168 exact status",
            "",
            "| Task | Exact canonical title | Status |",
            "|---|---|---|",
        ]
    )
    for r in readiness:
        lines.append(f"| {r['id']} | {r['title']} | {statuses[r['id']]} |")
    lines += [
        "",
        "## 29. P001-P200 coverage",
        f"Exact case-sensitive totals: `{totals}`; 200 tasks. Only P151-P168 statuses/artifacts changed. All other task records equal the saved baseline. Source interpretation is recorded in SRC-PHASE21-SCOPE.",
        "",
        "## 30. Phase22 readiness",
        "PARTIAL. Do not execute P169+. Resolve transfer/inductive evidence gaps, dependent human studies and remaining evaluation lanes before any full-phase claim.",
        "",
        "## 31. Compute and failures",
        f"{len(new_runs)} new fits, seven seed42 reuses, 46 prediction replays, six robustness cells, five statistical comparisons. Training wall time: {evidence['training_seconds']:.3f}s. CUDA neural fits: {evidence['neural_cuda_runs']}. OOMs: 0. GPU active hours and CPU processor time were not measured. All run receipts use the experiment schema.",
        "",
        "## 32. Verification",
        "Exact commands, outputs and exit codes are in `evaluation_registry/phase21_verification.json` and `docs/phase_21_verification.md`. A full-scientific-ready validator failure is expected and required; it is not counted as a passing readiness gate.",
        "",
        "## 33. Repository tree and changed artifacts",
        "```text",
        "src/cetra_aml/evaluation/phase21/  # contracts, audit, metrics, seeds, statistics, lanes, reporting, validation",
        "src/cetra_aml/schemas/phase21_result.schema.json",
        "scripts/{run_phase21,validate_phase21}.py",
        "tests/test_phase21.py",
        "evaluation_registry/phase21_* and research_claims_phase21.yaml",
        "evaluation_registry/phase21_{runs,seed_runs,statistics_runs}/",
        "artifacts/phase21/  # ignored local predictions/checkpoints",
        "planning/master_work_breakdown.yaml",
        "docs/{master_execution_plan,phase_21_report,phase_21_verification}.md",
        "research_registry/source_audit.yaml",
        "data_registry/dataset_roles.yaml and src/cetra_aml/data/local.py  # generated investigation infrastructure",
        "tests/{test_phase3,test_registries_and_hygiene}.py  # infrastructure/environment regression fixes",
        "```",
        "",
        "Registered datasets: Elliptic, Elliptic++, Elliptic2, Ethereum Fraud, AMLSim, IBM AML, AMLworld, IEEE-CIS, PaySim, YelpChi, Amazon Fraud. Existing primary-source, dataset-file terms and feature-semantic issues remain unresolved; see source_audit.yaml.",
        "",
        "## 34. Clean-clone reproduction and worktree",
        "Use the existing scientific `.venv`, not `.venv-dashboard`. A clean clone requires the exact lawfully acquired ignored prepared data, splits, checkpoints and predictions named by the protocol. Offline validation cannot reconstruct these data. No downloads were performed.",
        "```powershell",
        ".venv/Scripts/python.exe -m pytest tests/test_phase21.py -q",
        ".venv/Scripts/python.exe scripts/run_phase21.py --audit --resume",
        ".venv/Scripts/python.exe scripts/run_phase21.py --predictive --resume",
        ".venv/Scripts/python.exe scripts/run_phase21.py --five-seed --resume",
        ".venv/Scripts/python.exe scripts/run_phase21.py --statistics --resume",
        ".venv/Scripts/python.exe scripts/run_phase21.py --robustness --resume",
        ".venv/Scripts/python.exe scripts/run_phase21.py --report",
        ".venv/Scripts/python.exe scripts/validate_phase21.py --real-local --require-predictive-ready --require-statistical-ready",
        "```",
        "",
        "No reset, clean, restore, stage, commit or push was performed by this agent. At continuation, the earlier Phase21 work was already consolidated in external commit e56f40a; the final follow-up edits remain unstaged and uncommitted. Phase1 itself implements contracts only: no real data integration, training, retrieval index, generated report or dashboard; those capabilities belong to later phases.",
    ]
    atomic_write_text(root / "docs/phase_21_report.md", "\n".join(lines) + "\n")
