"""Public evidence inventory and immutable Phase 21 preregistration."""

from __future__ import annotations

import collections
import importlib
import platform
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import torch

from .contracts import ROOT, binding, check_binding, digest, protocol, read, write


def inventory(root: Path = ROOT) -> list[dict[str, Any]]:
    """Inventory frozen models and prediction paths without opening prediction arrays."""
    rows: list[dict[str, Any]] = []
    for name in ("mda_b", "mda_d"):
        source = root / f"evaluation_registry/{name}_evidence.json"
        frozen = read(root / f"evaluation_registry/{name}_frozen_configs.yaml")[
            "frozen_configurations"
        ]
        for r in read(source)["results"]:
            f = next(
                v
                for v in frozen
                if v["dataset_id"] == r["dataset_id"]
                and v["model_name"] == r["model_name"]
                and v["split_id"] == r["split_id"]
            )
            a = r["artifacts"]
            pred = (
                {
                    "path": a["prediction_manifest"]["artifact"],
                    "sha256": a["prediction_manifest"]["checksum"],
                }
                if name == "mda_b"
                else {"path": a["predictions"], "sha256": a["prediction_checksum"]}
            )
            rows.append(
                {
                    "id": r["experiment_id"],
                    "dataset": r["dataset_id"],
                    "model": r["model_name"],
                    "split": r["split_id"],
                    "seed": r["seed"],
                    "split_fingerprint": r["split_fingerprint"],
                    "prediction": pred,
                    "checkpoint": {
                        "path": f["checkpoint_artifact"],
                        "sha256": f["checkpoint_checksum"],
                    },
                    "source": binding(source, root),
                    "configuration": f.get("selected_configuration", f.get("selected_config")),
                    "feature_fingerprint": r["feature_fingerprint"],
                    "dataset_fingerprint": r["dataset_fingerprint"],
                    "target_unit": "transaction_node"
                    if name == "mda_b"
                    else "account_address"
                    if r["dataset_id"] == "ethereum_fraud"
                    else "connected_component_subgraph",
                }
            )
    for phase in (5, 6):
        source = root / f"evaluation_registry/phase{phase}_evidence.json"
        for r in read(source)["runs"]:
            record = read(root / f"experiments/registry/{r['experiment_id']}.json")
            rows.append(
                {
                    "id": r["experiment_id"],
                    "dataset": "amlsim",
                    "model": f"phase{phase}_" + r["model_name"],
                    "split": r["split_id"],
                    "seed": record["seed"],
                    "split_fingerprint": r["split_fingerprint"],
                    "prediction": record["predictions"],
                    "checkpoint": record["checkpoint"],
                    "source": binding(source, root),
                    "configuration": record["model_configuration"],
                    "feature_fingerprint": r["feature_fingerprint"],
                    "dataset_fingerprint": record["dataset_checksum"],
                    "target_unit": "transaction",
                }
            )
    for candidate in ("f0", "f1"):
        source = root / f"evaluation_registry/mda_f_{candidate}_canonical_result.json"
        r = read(source)
        f = next(
            c
            for c in read(root / "evaluation_registry/mda_f_frozen_configs.yaml")["candidates"]
            if c["candidate_id"].lower() == candidate
        )
        rows.append(
            {
                "id": "mda_f_" + candidate,
                "dataset": "elliptic2",
                "model": r["scientific_display_name"],
                "split": r["split_id"],
                "seed": r["seed"],
                "split_fingerprint": r["split_fingerprint"],
                "prediction": r["prediction_artifact"],
                "checkpoint": f["artifact"],
                "source": binding(source, root),
                "configuration": f["configuration"],
                "feature_fingerprint": "SEE_MDA_F_FROZEN_CONFIG",
                "dataset_fingerprint": "SEE_MDA_F_EVIDENCE",
                "target_unit": r["prediction_unit"],
            }
        )
    for row in rows:
        row["task_id"] = (
            "amlsim_transaction_alert_membership_v1"
            if row["dataset"] == "amlsim"
            else "ethereum_account_address_v1"
            if row["dataset"] == "ethereum_fraud"
            else "elliptic2_subgraph_v1"
            if row["dataset"] == "elliptic2"
            else row["dataset"] + "_transaction_node_v1"
        )
        try:
            check_binding(row["prediction"], root)
            check_binding(row["checkpoint"], root)
            row["status"] = "ELIGIBLE"
        except (ValueError, OSError) as exc:
            row["status"] = "INELIGIBLE_ARTIFACT_MISSING"
            row["reason"] = str(exc)
    return rows


def audit(root: Path = ROOT) -> dict[str, Any]:
    """Freeze selected experiments before any new Phase 21 score reads."""
    if (root / "evaluation_registry/phase21_protocol.yaml").exists():
        return protocol(root)
    ledger = read(root / "planning/master_work_breakdown.yaml")
    tasks = ledger["tasks"]
    rows = inventory(root)
    registry = read(root / "data_registry/datasets.yaml")
    matrix = []
    for d in registry["datasets"]:
        dataset = d["id"]
        manifest = root / f"data/prepared/{dataset}/manifest.json"
        splits = list((root / f"data_registry/split_indices/{dataset}").glob("*.json"))
        matrix.append(
            {
                "dataset": dataset,
                "preparation": d.get("real_data_validation_status", "UNKNOWN"),
                "prepared_manifest_available": manifest.exists(),
                "label_semantics": d["label_semantics"],
                "timestamps": d["timestamp_semantics"],
                "native_features": d["feature_groups"],
                "graph_topology": d["edge_types"],
                "target_task": d["task_type"],
                "license": d["licence_status"],
                "rights_to_process": "EXISTING_LOCAL_RESEARCH_SCOPE_ONLY_TERMS_UNRESOLVED",
                "edge_features": "SEE_DATASET_NATIVE_MANIFEST",
                "typology_labels": "SIMULATOR_SOURCE_ALERT_ONLY"
                if dataset == "amlsim"
                else "UNAVAILABLE",
                "inductive_split": "NOT_EVALUABLE_VALID_SPLIT_UNAVAILABLE",
                "cross_dataset_compatibility": "NO_VERIFIED_SHARED_SEMANTICS",
                "splits": [binding(s, root) for s in splits],
                "canonical_models": [r["id"] for r in rows if r["dataset"] == dataset],
                "target_units": sorted({r["target_unit"] for r in rows if r["dataset"] == dataset}),
            }
        )
    readiness = []
    for t in tasks:
        if 151 <= t["canonical_number"] <= 168:
            i = t["canonical_number"]
            state = (
                "DEPENDENCY_BLOCKED"
                if i in (160, 161)
                else "READY_FOR_FRAMEWORK_ONLY"
                if i in (155, 157, 158)
                else "PARTIAL_DATASET_COVERAGE"
            )
            readiness.append(
                {
                    "id": t["id"],
                    "title": t["canonical_title"],
                    "readiness": state,
                    "prior_status": t["status"],
                }
            )
    selected = [
        r
        for r in rows
        if (
            r["dataset"] == "ethereum_fraud"
            and r["model"] in ("histogram_gradient_boosting", "random_forest")
        )
        or (
            r["dataset"] == "elliptic"
            and r["split"] == "elliptic_temporal_v1"
            and r["model"]
            in (
                "feature_baseline",
                "gcn",
                "temporal_gnn",
                "cetra_motif_elliptic",
                "cetra_rare_adapted",
            )
        )
    ]
    bindings = []
    paths = [
        "evaluation_registry/metrics.yaml",
        "configs/models/mda_b/canonical.yaml",
        "evaluation_registry/mda_b_frozen_configs.yaml",
        "evaluation_registry/mda_d_frozen_configs.yaml",
        "evaluation_registry/mda_f_frozen_configs.yaml",
        "evaluation_registry/phase11_protocol.yaml",
        "evaluation_registry/phase11_governance_policies.yaml",
    ]
    paths += [
        f"evaluation_registry/{name}_evidence.json"
        for name in (
            "mda_b",
            "mda_c",
            "mda_d",
            "mda_e",
            "mda_f",
            "phase5",
            "phase6",
            "phase7",
            "phase8",
            "phase11",
            "phase16",
            "phase17",
            "phase18",
            "phase19",
            "phase20",
        )
    ]
    for path in paths:
        bindings.append(binding(root / path, root))
    for dataset in ("elliptic", "ethereum_fraud"):
        source_path = root / f"data/prepared/{dataset}/manifest.json"
        m = read(source_path)
        bindings += [
            binding(source_path, root),
            {"path": m["artifact"], "sha256": m["artifact_sha256"]},
        ]
    for r in selected:
        source_path = root / f"data_registry/split_indices/{r['dataset']}/{r['split']}.json"
        m = read(source_path)
        bindings += [
            binding(source_path, root),
            {"path": m["indices_artifact"], "sha256": m["indices_sha256"]},
        ]
    p = {
        "schema_version": "1.0.0",
        "phase": 21,
        "status": "FROZEN",
        "created_at": datetime.now(UTC).isoformat(),
        "seeds": [13, 29, 42, 71, 101],
        "seed_basis": "No existing canonical five-training-seed list; three development seeds and five synthesis fixture seeds are not training protocol",
        "threshold": 0.5,
        "threshold_source": "FIXED_0_5_NO_TEST_TUNING",
        "metrics": [
            "illicit_pr_auc",
            "roc_auc",
            "precision",
            "recall",
            "illicit_f1",
            "mcc",
            "brier",
            "ece_10_equal_width",
        ],
        "primary_metric": "illicit_pr_auc",
        "metric_registry_version": read(root / "evaluation_registry/metrics.yaml").get(
            "schema_version", "1.0.0"
        ),
        "predictions": rows,
        "five_seed_models": [r["id"] for r in selected],
        "selection_basis": "Frozen validation-selected configurations; feature baseline, GCN static reference, temporal reference and registered CETRA representatives. No Phase21 test-based selection.",
        "bindings": list({b["path"]: b for b in bindings}.values()),
        "bootstrap": {
            "seed": 210167,
            "resamples": 2000,
            "confidence": 0.95,
            "method": "group_percentile",
            "ethereum_unit": "account_address",
            "ethereum_rationale": "Unique benchmark accounts; intervals conditional on benchmark independent-account assumption; unknown cross-account dependence limits external validity",
            "elliptic_unit": "native_time_step",
            "elliptic_rationale": "Group dependent transactions by entire native test time step; few blocks and cross-step graph dependence limit precision",
            "elliptic2_unit": "UNAVAILABLE_SHARED_CONTEXT_DEPENDENCE_UNRESOLVED",
            "amlsim_unit": "UNAVAILABLE_ACCOUNT_ALERT_DEPENDENCE_NOT_BOUND",
        },
        "primary_comparisons": [
            {"dataset": "ethereum_fraud", "a": "histogram_gradient_boosting", "b": "random_forest"},
            {"dataset": "elliptic", "a": "feature_baseline", "b": "gcn"},
            {"dataset": "elliptic", "a": "temporal_gnn", "b": "gcn"},
            {"dataset": "elliptic", "a": "cetra_motif_elliptic", "b": "temporal_gnn"},
            {"dataset": "elliptic", "a": "cetra_rare_adapted", "b": "cetra_motif_elliptic"},
        ],
        "statistics": {
            "test": "paired_group_permutation",
            "seed": 210168,
            "resamples": 2000,
            "correction": "Holm",
            "family": "five_primary_seed42_comparisons",
            "effects": "absolute_AP_and_relative_AP_delta",
            "alternative": "two-sided",
            "seed_level_test": "SUPPLEMENTARY_NOT_PLANNED_SMALL_N",
        },
        "graph_materiality_margin_ap": 0.01,
        "graph_controls": "REUSE_MATCHED_HISTORICAL_ONLY_NO_NEW_PHASE22_ABLATION",
        "robustness": {
            "dataset": "ethereum_fraud",
            "models": ["histogram_gradient_boosting", "random_forest"],
            "type": "missing_feature_measurement",
            "rates": [0.05, 0.15, 0.30],
            "seed": 210164,
            "replacement": "train_mean_standardized_zero",
            "label_semantics": "missing measurements preserve existing labels; not a criminal evasion claim",
        },
        "governance": {
            "source": "phase11_frozen_policies",
            "minimum_group_positives": 30,
            "groups": "native_time_steps_only",
            "human_demographic_claims": False,
        },
        "compute": {
            "maximum_training_runs": 28,
            "estimated_training_seconds": 3600,
            "maximum_wall_seconds": 7200,
            "maximum_vram_gib": 5.5,
            "estimated_disk_gib": 0.5,
            "neural_device": "cuda",
            "cpu_fallback": "ON_OOM_ONLY_SAME_CONFIG_RECORDED",
            "seed42": "REUSE_IDENTICAL_FROZEN_ARTIFACTS",
            "order": [
                "TIER_A_REPLAY",
                "TIER_B_FROZEN_REPLAY",
                "TIER_C_FIVE_SEEDS",
                "TIER_D_NOT_SCHEDULED",
            ],
        },
        "exclusions": [
            "No incompatible feature/target transfer",
            "No inference on partial human labels",
            "No Elliptic2 iid confidence interval absent dependence audit",
            "Phase7/8 have no full raw score artifact; historical aggregate only",
            "Elliptic2 large-context seed extension not scheduled in bounded comparison; no five-seed claim",
            "No pristine-test claim: upstream test exposures preserved",
        ],
        "amendment_policy": "new_version_required_no_overwrite",
    }
    p["fingerprint"] = digest(p)
    write(
        root / "evaluation_registry/phase21_dataset_matrix.yaml",
        {"schema_version": "1.0.0", "datasets": matrix},
    )
    write(
        root / "evaluation_registry/phase21_model_eligibility.yaml",
        {"schema_version": "1.0.0", "models": rows, "task_readiness": readiness},
    )
    write(
        root / "evaluation_registry/phase21_ledger_baseline.json",
        {"tasks": tasks, "counts": dict(collections.Counter(t["status"] for t in tasks))},
    )
    write(root / "evaluation_registry/phase21_protocol.yaml", p)
    gpu = torch.cuda.is_available()
    compute = {
        "schema_version": "1.0.0",
        "cpu": platform.processor(),
        "python": platform.python_version(),
        "torch": torch.__version__,
        "cuda": torch.version.cuda,
        "cuda_available": gpu,
        "gpu": torch.cuda.get_device_name(0) if gpu else None,
        "vram_bytes": torch.cuda.get_device_properties(0).total_memory if gpu else None,
        "plan": p["compute"],
    }
    try:
        psutil = importlib.import_module("psutil")

        compute["ram_bytes"] = psutil.virtual_memory().total
        compute["driver"] = subprocess.run(
            ["nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader"],
            capture_output=True,
            text=True,
            check=False,
        ).stdout.strip()
    except (ImportError, OSError):
        compute["ram_bytes"] = None
        compute["driver"] = "UNAVAILABLE"
    write(root / "evaluation_registry/phase21_compute_plan.json", compute)
    write(
        root / "evaluation_registry/phase21_firewall.yaml",
        {
            "schema_version": "1.0.0",
            "protocol_fingerprint": p["fingerprint"],
            "phase16_partial_labels_accessed": False,
            "phase16_qrels_available": False,
            "final_retriever_available": False,
            "real_phase17_reports_available": 0,
            "test_tuning_performed": False,
            "test_threshold_tuning": False,
            "seed_cherry_picking": False,
            "cross_dataset_edge_invention": False,
            "feature_semantics_invented": False,
            "Phase22_tasks_executed": False,
            "events": [],
        },
    )
    return p
