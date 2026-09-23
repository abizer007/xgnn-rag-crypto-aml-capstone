"""Audit and freeze only existing components before Phase22 execution."""

from __future__ import annotations

import copy
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from cetra_aml.evaluation.phase21.contracts import ROOT, binding, digest, read, write

from .contracts import SEEDS, TASKS, protocol


def freeze(root: Path = ROOT) -> dict[str, Any]:
    """Freeze bounded AMLSim comparisons and human-gated future contracts once."""
    if (root / "evaluation_registry/phase22_protocol.yaml").exists():
        return protocol(root)
    from cetra_aml.evaluation.phase5 import load_phase5_config
    from cetra_aml.evaluation.phase6 import load_phase6_config

    ledger = read(root / "planning/master_work_breakdown.yaml")
    write(root / "evaluation_registry/phase22_ledger_baseline.json", ledger)
    parents = read(root / "evaluation_registry/phase21_protocol.yaml")
    if parents["fingerprint"] != "03139268052be5859235f51081a1832404fe2d6e6863256b658e22c62bca8d80":
        raise ValueError("unexpected Phase21 parent")
    rows: list[dict[str, Any]] = []
    comparisons: list[dict[str, Any]] = []

    def add(
        name: str,
        engine: int,
        model: str,
        config: dict[str, Any],
        task: str,
        historical: str | None = None,
    ) -> None:
        rows.append(
            {
                "id": name,
                "engine": engine,
                "model": model,
                "configuration": copy.deepcopy(config),
                "task": task,
                "historical_model": historical,
            }
        )

    def pair(
        task: str, parent: str, variant: str, keys: list[str], component: str, primary: bool = True
    ) -> None:
        comparisons.append(
            {
                "id": task + "-" + variant,
                "task": task,
                "parent": parent,
                "variant": variant,
                "changed_keys": keys,
                "component": component,
                "priority": "PRIMARY" if primary else "SECONDARY",
                "kind": "COMPARATIVE_STUDY" if task == "P169" else "COMPONENT_ABLATION",
            }
        )

    for name in ("gcn", "graphsage", "gat", "gin", "skip_gcn"):
        config, _ = load_phase5_config(name, "full", root)
        add(name, 5, name, config, "P169", "phase5_" + name)
        if name != "gcn":
            base = rows[0]["configuration"]
            keys = [k for k in base.keys() | config.keys() if base.get(k) != config.get(k)]
            pair("P169", "gcn", name, keys, "registered GNN architecture", False)
    # Same supervised architecture/configuration on both sides. Pretraining is the sole factor.
    config, _ = load_phase6_config("contrastive_temporal", "full", root)
    config["pretraining_enabled"] = False
    add("scratch", 6, "contrastive_temporal", config, "P171", "phase6_temporal_gnn")
    config["pretraining_enabled"] = True
    add("pretrained", 6, "contrastive_temporal", config, "P171", "phase6_contrastive_temporal")
    pair("P171", "scratch", "pretrained", ["pretraining_enabled"], "NT-Xent encoder initialization")
    config = read(root / "configs/models/phase7/frozen_canonical.yaml")["model_configuration"]
    add("motif_full", 7, "cetra_motif", config, "P170")
    temporal = copy.deepcopy(config)
    temporal["active_channels"] = [x for x in config["active_channels"] if x != "temporal"]
    add("no_temporal_channel", 7, "cetra_motif", temporal, "P170")
    pair(
        "P170",
        "motif_full",
        "no_temporal_channel",
        ["active_channels"],
        "temporal fusion channel; causal contexts remain mandatory",
    )
    auxiliary = {**config, "lambda_subgraph": 0.0}
    add("no_subgraph_bce", 7, "cetra_motif", auxiliary, "P175")
    pair(
        "P175",
        "motif_full",
        "no_subgraph_bce",
        ["lambda_subgraph"],
        "subgraph BCE coefficient only; typology and cross-scale supervision retained",
        False,
    )
    frozen8 = read(root / "configs/models/phase8/frozen_methods.yaml")["methods"]
    for task, method, key, disabled in [
        ("P173", "weighted_bce", "loss_strategy", "unweighted_bce"),
        ("P174", "causal_augmentation", "sampling_strategy", "none"),
    ]:
        item = next(x for x in frozen8 if x["method_name"] == method)
        cfg = item["model_configuration"]
        add(method + "_off", 8, "cetra_motif", {**cfg, key: disabled}, task)
        add(method, 8, "cetra_motif", cfg, task)
        pair(
            task,
            method + "_off",
            method,
            [key],
            "positive-multiplier weighted BCE" if task == "P173" else "train-only relation masking",
        )
    blocked = {
        "P172": (
            "NOT_EVALUABLE_COMPONENT_ABSENT",
            "NO_REGISTERED_SEMANTIC_KNN_CHANNEL",
            "registered train-only semantic-view model",
        ),
        "P176": (
            "DEPENDENCY_BLOCKED",
            "INTRINSIC_EXPLANATION_UNAVAILABLE",
            "same-model intrinsic masks and matched post-hoc explanations",
        ),
        "P177": (
            "NOT_EVALUABLE_COMPONENT_ABSENT",
            "NO_REGISTERED_EXPLANATION_STABILITY_LOSS",
            "registered explanation stability objective",
        ),
        "P178": (
            "READY_FRAMEWORK_ONLY",
            "MOTIF_CONSISTENCY_CONTRACT_UNRESOLVED",
            "explicit scientific mapping of P178 to an existing objective; cross-scale is probability consistency, not motif consistency",
        ),
    }
    for task in ("P180", "P181", "P182", "P184"):
        blocked[task] = (
            "DEPENDENCY_BLOCKED",
            "PHASE16_HUMAN_JUDGMENTS_REQUIRED",
            "completed frozen human qrels and final retriever selection",
        )
    blocked["P183"] = (
        "DEPENDENCY_BLOCKED",
        "PHASE17_PHASE18_REAL_REPORTS_UNAVAILABLE",
        "real paired reports and blinded human assessment",
    )
    future = {
        "P180": ["P094", "P097"],
        "P181": ["BM25", "DENSE_MODERNBERT", "HYBRID_RRF"],
        "P182": ["HYBRID_RRF", "HYBRID_RRF_CROSSENCODER"],
        "P183": ["NO_RAG", "RAG"],
        "P184": ["FULL_CORPUS", "NO_FATF", "NO_US_GUIDANCE", "NO_ENFORCEMENT_CASES"],
    }
    readiness = []
    for t in ledger["tasks"]:
        if t["id"] not in TASKS:
            continue
        state, reason, required = blocked.get(t["id"], ("READY_CANONICAL_ABLATION", None, None))
        if t["id"] == "P175":
            state = "PARTIAL_COMPONENT_COVERAGE"
        readiness.append(
            {
                "task_id": t["id"],
                "title": t["canonical_title"],
                "acceptance_criteria": t["acceptance_criteria"],
                "state": state,
                "blocker": reason,
                "required_future_artifact": required,
                "future_conditions": future.get(t["id"], []),
                "future_controls": "same cases, facts, split, model, budget, prompt/schema; only declared factor changes",
            }
        )
    write(
        root / "evaluation_registry/phase22_readiness.yaml",
        {"schema_version": "1.0.0", "tasks": readiness},
    )
    write(
        root / "evaluation_registry/phase22_ablation_registry.yaml",
        {"schema_version": "1.0.0", "models": rows, "comparisons": comparisons},
    )
    write(
        root / "evaluation_registry/phase22_hypotheses.yaml",
        {
            "schema_version": "1.0.0",
            "hypotheses": [
                {
                    "id": "H22." + t["task_id"][1:],
                    "task": t["task_id"],
                    "question": t["title"],
                    "status": "BLOCKED_UPSTREAM" if t["blocker"] else "PREREGISTERED",
                    "direction": "component inclusion improves its scoped metric; dashboard preserves package identity",
                }
                for t in readiness
            ],
        },
    )
    public = [
        "evaluation_registry/phase22_ledger_baseline.json",
        "evaluation_registry/phase22_readiness.yaml",
        "evaluation_registry/phase22_ablation_registry.yaml",
        "evaluation_registry/phase22_hypotheses.yaml",
    ]
    for phase in (5, 6, 7, 8, 11, 15, 18, 19, 20, 21):
        public.append(f"docs/phase_{phase}_report.md")
        if phase != 15:
            public.append(f"evaluation_registry/phase{phase}_evidence.json")
    public += [
        "evaluation_registry/phase21_protocol.yaml",
        "evaluation_registry/phase21_seed_results.json",
        "evaluation_registry/phase21_predictive_results.json",
        "evaluation_registry/phase21_statistics.json",
        "evaluation_registry/phase21_temporal_results.json",
        "evaluation_registry/phase21_explanation_results.json",
        "evaluation_registry/phase21_rag_status.json",
        "evaluation_registry/phase21_report_status.json",
        "evaluation_registry/phase11_calibration_results.json",
        "evaluation_registry/phase11_abstention.json",
        "evaluation_registry/phase11_alert_capacity.json",
        "evaluation_registry/phase11_governance_policies.yaml",
        "evaluation_registry/phase19_batch_manifest.json",
        "configs/models/phase7/frozen_canonical.yaml",
        "configs/models/phase8/frozen_methods.yaml",
        "docs/cetra_motif_architecture.md",
    ]
    public += [f"src/cetra_aml/evaluation/phase{n}.py" for n in (5, 6, 7, 8)]
    local = []
    for r in parents["predictions"]:
        if r["dataset"] == "amlsim" and r["split"] == "amlsim_temporal_v1":
            local += [r["prediction"], r["checkpoint"]]
    for n in (7, 8):
        for r in read(root / f"evaluation_registry/phase{n}_evidence.json")["canonical_runs"]:
            if r["split_id"] == "amlsim_temporal_v1":
                lineage = r["lineage"]
                local.append(
                    {"path": lineage["checkpoint_path"], "sha256": lineage["checkpoint_sha256"]}
                )
    manifest = root / "data/prepared/amlsim/manifest.json"
    public += ["data_registry/split_indices/amlsim/amlsim_temporal_v1.json"]
    local.append(binding(manifest, root))
    for name in read(manifest)["prepared_checksums"]:
        local.append(binding(manifest.parent / name, root))
    compute = {
        "models": [
            {
                "id": r["id"],
                "dataset": "amlsim",
                "seeds": SEEDS,
                "maximum_new_fits": 5,
                "expected_seconds_per_fit": 180,
                "estimate_basis": "conservative bound from historical Phase5-8 CPU durations; CUDA timing unknown",
                "device": "cuda",
                "vram_requirement": "UNKNOWN_PREFLIGHT_ALLOCATION_REQUIRED",
            }
            for r in rows
        ],
        "maximum_wall_seconds": 14400,
        "no_cartesian_product": True,
        "reuse_policy": "exact historical seed42 scores or checkpoint; otherwise train only missing cells",
        "maximum_pretraining_stages": 4,
    }
    write(root / "evaluation_registry/phase22_compute_plan.json", compute)
    public.append("evaluation_registry/phase22_compute_plan.json")
    p = {
        "schema_version": "1.0.0",
        "id": "phase22_protocol_v1",
        "tasks": TASKS,
        "created_at": datetime.now(UTC).isoformat(),
        "seeds": SEEDS,
        "status": "FROZEN",
        "parent_protocol_fingerprint": parents["fingerprint"],
        "dataset": "amlsim",
        "split": "amlsim_temporal_v1",
        "target_unit": "transaction",
        "subgraph_unit": "source_alert_or_matched_negative",
        "evidence_class": "CONTROLLED_SYNTHETIC",
        "threshold": 0.5,
        "primary_metric": "illicit_pr_auc",
        "secondary_metrics": ["roc_auc", "illicit_f1", "mcc", "brier", "ece_10_equal_width"],
        "materiality": {"absolute_ap": 0.01, "absolute_brier": 0.001, "absolute_coverage": 0.01},
        "statistics": {
            "resamples": 2000,
            "seed": 210167,
            "correction": "Holm",
            "resampling_unit": "UNAVAILABLE_AMLSIM_DEPENDENCE_GROUPS",
            "policy": "reuse Phase21 grouping eligibility: withhold AMLSim prediction-level CIs/p-values; five-seed deltas descriptive only; never substitute iid transactions",
        },
        "test_exposure": "HISTORICAL_TEST_EXPOSURE_PREEXISTS",
        "compute": compute,
        "models": rows,
        "comparisons": comparisons,
        "readiness": readiness,
        "selection_policy": "existing engine validation criterion and epoch budget; no retuning",
        "subgraph_membership_seed": 42,
        "device_policy": "CUDA new fits; CPU historical checkpoints/scores explicitly disclosed",
        "blocked_task_policy": "null metrics; future contracts only; no partial annotations, providers or pseudo labels",
        "amendment_policy": "phase22_protocol_v2 required before new comparisons",
        "bindings": [binding(root / name, root) for name in dict.fromkeys(public)],
        "local_bindings": list({x["path"]: x for x in local}.values()),
        "git_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=root, text=True
        ).strip(),
    }
    p["fingerprint"] = digest(p)
    write(root / "evaluation_registry/phase22_protocol.yaml", p)
    return protocol(root)
