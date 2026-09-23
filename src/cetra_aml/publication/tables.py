"""Registry projections: no metric fitting, bootstrapping or predictive inference."""

from __future__ import annotations

from typing import Any

from .contracts import Asset, Sources, evidence_class, literal

EV = "evaluation_registry/"
COMMON = "AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled."
SEEDS = "SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed."
STATS = "Non-significance != equivalence. CIs and permutation p-values answer different questions. Historical test exposure preexists; group-independence limitations apply. Mixed evidence must not be simplified to significant improvement."


def projection(
    s: Sources, path: str, base: str, fields: dict[str, str]
) -> dict[str, dict[str, Any]]:
    """Project named source fields into a row without converting or rounding values."""
    return {name: s.cell(path, base + "/" + pointer) for name, pointer in fields.items()}


def build_tables(s: Sources) -> list[Asset]:
    """Build the complete publication table inventory from frozen structured sources."""
    assets: list[Asset] = []
    dp, rp = "data_registry/datasets.yaml", "data_registry/dataset_roles.yaml"
    roles = s.read(rp)["roles"]
    rows = []
    for i, d in enumerate(s.read(dp)["datasets"]):
        j = next(j for j, r in enumerate(roles) if r["canonical_identifier"] == d["id"])
        row = projection(
            s,
            dp,
            f"/datasets/{i}",
            {
                "dataset": "id",
                "labels": "label_semantics",
                "rights": "licence_status",
                "local_status": "acquisition_status",
                "feature_semantics": "feature_groups",
                "limitations": "known_limitations",
            },
        )
        row.update(
            projection(
                s,
                rp,
                f"/roles/{j}",
                {
                    "prediction_unit": "natural_observation_unit",
                    "graph": "graph_format",
                    "temporal": "timestamp_availability",
                    "role": "research_role",
                    "domain": "domain",
                },
            )
        )
        row["evidence_class"] = literal(evidence_class(d["id"], roles[j]["origin"]))
        row["prevalence"] = literal("N/A: split-specific prevalence in primary results")
        rows.append(row)
    assets.append(
        Asset(
            "dataset_matrix",
            "Dataset and task matrix",
            rows,
            COMMON
            + " Pending terms do not permit redistribution. Auxiliary fraud/spam benchmarks are not cryptocurrency AML ground truth.",
        )
    )

    path = EV + "phase21_predictive_results.json"
    boot = EV + "phase21_bootstrap_results.json"
    bs = {r["model_id"]: i for i, r in enumerate(s.read(boot)["results"])}
    rows = []
    for i, r in enumerate(s.read(path)["results"]):
        row = projection(
            s,
            path,
            f"/results/{i}",
            {
                "dataset": "dataset",
                "task": "task_id",
                "unit": "target_unit",
                "split": "split",
                "model": "model",
                "seed": "seed",
                "AP": "metrics/illicit_pr_auc",
                "ROC_AUC": "metrics/roc_auc",
                "F1": "metrics/illicit_f1",
                "MCC": "metrics/mcc",
                "prevalence": "metrics/prevalence",
                "threshold_policy": "threshold_source",
                "status": "status",
            },
        )
        row["evidence_class"] = literal(evidence_class(r["dataset"]))
        for name, key in [("CI_low", "low"), ("CI_high", "high")]:
            row[name] = (
                s.cell(boot, f"/results/{bs[r['id']]}/intervals/illicit_pr_auc/{key}")
                if r["id"] in bs
                else literal("N/A")
            )
        rows.append(row)
    assets.append(
        Asset(
            "primary_results",
            "Dataset/task-specific predictive results",
            rows,
            COMMON + " Each row retains its split and fixed threshold policy; no global ranking.",
        )
    )

    for name, file, key, fields, note in [
        (
            "five_seed",
            "phase21_seed_results.json",
            "studies",
            {
                "dataset": "dataset",
                "model": "model",
                "split": "split",
                "mean_AP": "mean",
                "SD": "std",
                "median": "median",
                "minimum": "minimum",
                "maximum": "maximum",
                "seeds": "seeds",
                "status": "status",
            },
            SEEDS,
        ),
        (
            "temporal",
            "phase21_temporal_results.json",
            "results",
            {
                "dataset": "dataset",
                "model": "model",
                "random_AP": "random_ap",
                "temporal_AP": "temporal_ap",
                "absolute_delta": "absolute_delta",
                "relative_delta": "relative_delta",
                "scope": "scope",
                "status": "status",
            },
            "Random and temporal test populations differ. These differences are descriptive, not paired causal effects.",
        ),
        (
            "robustness",
            "phase21_robustness_results.json",
            "results",
            {
                "dataset": "dataset",
                "model": "model",
                "severity": "severity",
                "clean_AP": "clean_ap",
                "AP": "metrics/illicit_pr_auc",
                "delta": "absolute_delta",
                "status": "status",
            },
            "Single-seed missing-measurement stress; no criminal strategy interpretation.",
        ),
        (
            "operational",
            "phase21_operational_results.json",
            "new_training_runs",
            {
                "dataset": "dataset",
                "model": "model",
                "seed": "seed",
                "device": "device",
                "training_seconds": "training_seconds",
                "inference_seconds": "inference_seconds",
                "resources": "resources",
                "VRAM_allocated_mib": "peak_cuda_allocated_mib",
                "VRAM_reserved_mib": "peak_cuda_reserved_mib",
            },
            "Historical batch measurements. Process-lifetime memory is not stage-increment memory. Full pipeline and cold-start latency unavailable.",
        ),
    ]:
        path = EV + file
        rows = []
        for i, r in enumerate(s.read(path)[key]):
            row = projection(s, path, f"/{key}/{i}", fields)
            row["evidence_class"] = literal(evidence_class(r["dataset"]))
            rows.append(row)
        assets.append(Asset(name, name.replace("_", " ").title(), rows, COMMON + " " + note))

    path = EV + "phase21_statistics.json"
    rows = []
    for i, r in enumerate(s.read(path)["comparisons"]):
        row = projection(
            s,
            path,
            f"/comparisons/{i}",
            {
                "dataset": "comparison/dataset",
                "A": "comparison/a",
                "B": "comparison/b",
                "AP_effect": "test/effect_size_ap",
                "CI_low": "test/ci/low",
                "CI_high": "test/ci/high",
                "raw_p": "test/raw_p",
                "Holm_p": "test/adjusted_p",
                "test": "test/test",
                "resampling_unit": "paired_unit",
                "limitations": "limitations",
            },
        )
        t = r["test"]
        mixed = t["adjusted_p"] < 0.05 and t["ci"]["low"] <= 0 <= t["ci"]["high"]
        row["interpretation"] = literal(
            "MIXED_STATISTICAL_EVIDENCE" if mixed else t["interpretation"]
        )
        row["evidence_class"] = literal(evidence_class(r["comparison"]["dataset"]))
        rows.append(row)
    assets.append(Asset("statistics", "Frozen paired statistical comparisons", rows, STATS))

    path = EV + "phase21_graph_utility.json"
    rows = []
    # Export only explicitly matched topology effects, never unrelated feature/GNN deltas.
    for name in s.read(path)["evidence"]["aggregates"]:
        row = {
            "comparison": literal(name),
            "dataset": literal("elliptic2"),
            "evidence_class": literal("HISTORICAL_DEVELOPMENT"),
        }
        row.update(
            projection(
                s,
                path,
                f"/evidence/aggregates/{name}",
                {k: k for k in s.read(path)["evidence"]["aggregates"][name]},
            )
        )
        rows.append(row)
    assets.append(
        Asset(
            "graph_utility",
            "Matched topology-control effects",
            rows,
            "Historical development matched controls only; not new final-test topology estimates. Real/no-edge/shuffled controls do not establish universal graph value.",
        )
    )
    rows = []
    for i, _ in enumerate(s.read(path)["evidence"]["three_seed_table"]):
        row = projection(
            s,
            path,
            f"/evidence/three_seed_table/{i}",
            {
                k: k
                for k in [
                    "seed",
                    "real_pr_auc",
                    "no_edge_pr_auc",
                    "shuffled_pr_auc",
                    "real_minus_no_edge",
                    "real_minus_shuffled",
                ]
            },
        )
        row.update(
            {
                "dataset": literal("elliptic2"),
                "evidence_class": literal("HISTORICAL_DEVELOPMENT"),
                "scope": literal(
                    "Matched development controls; no final-test graph utility estimate"
                ),
            }
        )
        rows.append(row)
    assets.append(
        Asset(
            "graph_controls",
            "REAL_GRAPH / NO_EDGE / SHUFFLED_GRAPH",
            rows,
            "Only matched controls; feature-HGB versus GCN is never used as topology value.",
        )
    )

    rows, components, blocked = [], [], []
    for n in range(169, 186):
        path = EV + f"phase22_p{n}.json"
        d = s.read(path)
        if n in {179, 185}:
            rows.append(
                {
                    "task": literal(f"P{n}"),
                    "status": s.cell(path, "/status"),
                    "scope": literal("Frozen operational/governance replay; see dedicated tables"),
                    "AP_delta": literal("N/A"),
                    "evidence_class": literal(
                        "HISTORICAL_DEVELOPMENT" if n == 179 else "ENGINEERING_ONLY"
                    ),
                }
            )
        elif d.get("blocker"):
            row = projection(
                s,
                path,
                "/readiness",
                {
                    "task": "task_id",
                    "component": "title",
                    "status": "state",
                    "blocker": "blocker",
                    "required_missing_evidence": "required_future_artifact",
                },
            )
            row.update(
                {
                    "AP_delta": literal("N/A"),
                    "evidence_class": literal("BLOCKED_UPSTREAM"),
                    "upstream": literal(
                        "Phase16"
                        if n in {180, 181, 182, 184}
                        else "Phase17/18"
                        if n == 183
                        else "component contract"
                    ),
                }
            )
            blocked.append(row)
            rows.append(row)
        else:
            for i, r in enumerate(d["results"]):
                row = projection(
                    s,
                    path,
                    f"/results/{i}",
                    {
                        "task": "comparison/task",
                        "component": "comparison/component",
                        "parent": "comparison/parent",
                        "variant": "comparison/variant",
                        "kind": "comparison/kind",
                        "dataset": "dataset",
                        "AP_delta": "delta_summary/mean",
                        "SD": "delta_summary/std",
                        "minimum": "delta_summary/minimum",
                        "maximum": "delta_summary/maximum",
                        "classification": "component_value",
                        "evidence_class": "evidence_class",
                        "limitations": "limitations",
                    },
                )
                row["status"] = s.cell(path, "/readiness/state")
                # Exact per-seed compute deltas are preserved without re-aggregation.
                row["cost"] = s.cell(
                    EV + "research_claims_phase22.yaml",
                    f"/claims/{next(j for j, c in enumerate(s.read(EV + 'research_claims_phase22.yaml')['claims']) if c['id'] == 'C22-' + r['ablation_id'])}/compute_cost_evidence",
                )
                rows.append(row)
                components.append(row)
    assets.append(
        Asset(
            "ablation_matrix",
            "Component studies including blocked rows",
            rows,
            COMMON
            + " "
            + SEEDS
            + " P170 removes direct temporal fusion only; P174 masks relation values, not edges; P175 removes subgraph BCE only.",
        )
    )
    assets.append(
        Asset(
            "component_value",
            "Component value, variability and cost",
            sorted(components, key=lambda r: str(r["task"]["value"])),
            COMMON + " " + SEEDS + " No subjective ranking; ordered by task ID.",
        )
    )

    for task, file in [
        ("P155", "phase21_inductive_results.json"),
        ("P157", "phase21_cross_dataset_results.json"),
        ("P158", "phase21_cross_chain_results.json"),
        ("P160", "phase21_rag_status.json"),
        ("P161", "phase21_report_status.json"),
    ]:
        path = EV + file
        d = s.read(path)
        row = {
            "task": literal(task),
            "status": s.cell(path, "/status"),
            "blocker": s.cell(path, "/reason" if "reason" in d else "/dependency"),
            "AP_delta": literal("N/A"),
            "evidence_class": literal(
                "BLOCKED_UPSTREAM" if task in {"P160", "P161"} else "NOT_EVALUABLE"
            ),
        }
        row["required_missing_evidence"] = (
            s.cell(path, "/required_inputs")
            if "required_inputs" in d
            else literal(
                "Verified split/feature-target mapping"
                if task in {"P155", "P157", "P158"}
                else "Real reports and blinded human semantic-support evaluation"
            )
        )
        row["upstream"] = literal(
            "Phase16"
            if task == "P160"
            else "Phase17/18"
            if task == "P161"
            else "dataset/split contracts"
        )
        blocked.append(row)
    assets.append(
        Asset(
            "blocked_studies",
            "Blocked and unevaluable studies",
            sorted(blocked, key=lambda r: str(r["task"]["value"])),
            "Missing scientific prerequisites are not zero-performance results. No retrieval/report score bars.",
        )
    )

    path = EV + "phase22_p179.json"
    rows, coverage, budgets = [], [], []
    for i, r in enumerate(s.read(path)["results"]):
        base = f"/results/{i}"
        common = projection(
            s,
            path,
            base,
            {
                "model": "model",
                "dataset": "dataset",
                "method": "selected_calibrator",
                "limitations": "limitations",
            },
        )
        common["evidence_class"] = literal(evidence_class(r["dataset"]))
        row = dict(common)
        row.update(
            projection(
                s,
                path,
                base,
                {
                    "Brier_before": "raw_uncalibrated/brier",
                    "Brier_after": "calibrated_no_abstention/brier",
                    "ECE_before": "raw_uncalibrated/ece",
                    "ECE_after": "calibrated_no_abstention/ece",
                    "AP_change": "delta/pr_auc",
                },
            )
        )
        rows.append(row)
        for k in r["calibrated_with_abstention"]:
            coverage.append(
                {
                    **common,
                    **projection(
                        s,
                        path,
                        base + "/calibrated_with_abstention/" + k,
                        {
                            k: k
                            for k in [
                                "coverage_target",
                                "coverage",
                                "positive_abstention_rate",
                                "precision",
                                "recall",
                                "abstention_route",
                            ]
                        },
                    ),
                }
            )
        for j, _ in enumerate(r["review_capacity"]["capacity_by_calibrated_threshold"]):
            budgets.append(
                {
                    **common,
                    **projection(
                        s,
                        path,
                        base + f"/review_capacity/capacity_by_calibrated_threshold/{j}",
                        {
                            k: k
                            for k in [
                                "budget",
                                "threshold",
                                "precision",
                                "recall",
                                "alerts",
                                "capacity_overrun",
                            ]
                        },
                    ),
                }
            )
    assets.extend(
        [
            Asset(
                "calibration",
                "Frozen calibration before and after",
                rows,
                "Aggregate Brier/ECE only; no reconstructed reliability curves. Probability quality and ranking are distinct; isotonic ties may change AP.",
            ),
            Asset(
                "abstention",
                "Coverage and abstention",
                coverage,
                "Abstention requires manual review; abstained does not mean safe.",
            ),
            Asset(
                "review_budget",
                "Review-budget performance",
                budgets,
                "Deprioritized does not mean benign; budgets frozen on validation.",
            ),
        ]
    )

    path = EV + "phase22_p185.json"
    row = projection(
        s,
        path,
        "",
        {
            k: k
            for k in [
                "package_identity",
                "backend_loading_seconds",
                "dashboard_loading_and_view_seconds",
                "overhead_seconds",
                "browser_render_seconds",
                "startup_seconds",
                "limitations",
                "status",
            ]
        },
    )
    row["evidence_class"] = literal("ENGINEERING_ONLY")
    assets.append(
        Asset(
            "dashboard_overhead",
            "Dashboard-free package identity and display overhead",
            [row],
            "Identical scientific packages do not imply the dashboard has no value. Browser/startup measurements are unavailable or historical.",
        )
    )
    return assets
