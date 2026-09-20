"""Independent evaluation lanes and explicitly dependency-gated evidence reuse."""

from __future__ import annotations

import pickle
import time
from pathlib import Path
from typing import Any

import numpy as np

from .contracts import ROOT, Predictions, array_digest, binding, check_binding, digest, read, write
from .metrics import metrics
from .predictive import experiment, load_predictions, resources
from .statistics import bootstrap, holm, permutation


def statistical(p: dict[str, Any], root: Path = ROOT) -> dict[str, Any]:
    """Run the small frozen seed42 family with exact paired IDs and grouped resampling."""
    boot = []
    tests = []
    for spec in p["primary_comparisons"]:
        pair = []
        for model in (spec["a"], spec["b"]):
            pair.append(
                next(
                    r
                    for r in p["predictions"]
                    if r["dataset"] == spec["dataset"]
                    and r["model"] == model
                    and (r["dataset"] == "ethereum_fraud" or r["split"] == "elliptic_temporal_v1")
                )
            )
        run_id = "phase21-statistics-" + digest(spec)[:16]
        path = root / f"evaluation_registry/phase21_statistics_runs/{run_id}.json"
        if path.exists():
            cell = read(path)
            if cell["protocol_fingerprint"] != p["fingerprint"]:
                raise ValueError("statistics cache mismatch")
        else:
            started = time.perf_counter()
            a, groups = load_predictions(pair[0], p["predictions"], root)
            b, other = load_predictions(pair[1], p["predictions"], root)
            a.aligned(b)
            if not np.array_equal(groups, other):
                raise ValueError("paired group assignment mismatch")
            ci = bootstrap(
                a, groups, seed=p["bootstrap"]["seed"], resamples=p["bootstrap"]["resamples"], b=b
            )
            test = permutation(
                a, b, groups, seed=p["statistics"]["seed"], resamples=p["statistics"]["resamples"]
            )
            individual = []
            for row, pred in zip(pair, (a, b), strict=True):
                individual.append(
                    {
                        "model_id": row["id"],
                        **bootstrap(
                            pred,
                            groups,
                            seed=p["bootstrap"]["seed"],
                            resamples=p["bootstrap"]["resamples"],
                        ),
                    }
                )
            unit = "account_address" if spec["dataset"] == "ethereum_fraud" else "native_time_step"
            cell = {
                "schema_version": "1.0.0",
                "run_id": run_id,
                "protocol_fingerprint": p["fingerprint"],
                "comparison": spec,
                "status": "VALID",
                "paired_unit": unit,
                "prediction_bindings": [r["prediction"] for r in pair],
                "label_checksum": array_digest(a.labels),
                "id_checksum": array_digest(a.ids),
                "seed": 42,
                "sample_count": len(a.ids),
                "ci": ci,
                "test": test,
                "individual_intervals": individual,
                "elapsed_seconds": time.perf_counter() - started,
                "resources": resources(),
                "limitations": [
                    "Previously exposed historical benchmark; not pristine confirmatory test",
                    "Few temporal blocks and cross-block dependence limit Elliptic inference"
                    if unit == "native_time_step"
                    else "Independent-account assumption conditional on source benchmark; hidden relations unavailable",
                ],
            }
            experiment(pair[0], p, cell["elapsed_seconds"], cell, root)
            write(path, cell)
            print(run_id, "VALID", flush=True)
        tests.append(cell)
        boot.extend(cell["individual_intervals"])
    adjusted = holm([c["test"]["raw_p"] for c in tests])
    for cell, q in zip(tests, adjusted, strict=True):
        cell["test"]["adjusted_p"] = q
        cell["test"]["correction"] = "Holm_five_primary_comparisons"
        cell["test"]["ci"] = cell["ci"]["intervals"]["illicit_pr_auc"]
    value = {
        "schema_version": "1.0.0",
        "protocol_fingerprint": p["fingerprint"],
        "comparisons": tests,
        "status": "PARTIAL_DATASET_COVERAGE",
        "inference_scope": "seed42_paired_predictions; five-seed distributions separate",
    }
    write(root / "evaluation_registry/phase21_statistics.json", value)
    write(
        root / "evaluation_registry/phase21_bootstrap_results.json",
        {
            "schema_version": "1.0.0",
            "protocol_fingerprint": p["fingerprint"],
            "results": list({v["model_id"]: v for v in boot}.values()),
            "unavailable": {
                "elliptic2": "shared-context dependence unresolved",
                "amlsim": "account/alert dependence groups not bound",
            },
        },
    )
    return value


def robustness(p: dict[str, Any], root: Path = ROOT) -> dict[str, Any]:
    """Offline missing-measurement stress with unchanged labels and train-only imputation."""
    from cetra_aml.data.mda_d import fit_train_preprocessing, load_ethereum_accounts

    target = root / "evaluation_registry/phase21_robustness_results.json"
    if target.exists():
        return dict(read(target))
    selected = [
        r
        for r in p["predictions"]
        if r["dataset"] == "ethereum_fraud" and r["model"] in p["robustness"]["models"]
    ]
    data = load_ethereum_accounts(root)
    split = read(root / f"data_registry/split_indices/ethereum_fraud/{selected[0]['split']}.json")
    with np.load(root / split["indices_artifact"], allow_pickle=False) as arr:
        train, test = arr["train"], arr["test"]
    x, pre = fit_train_preprocessing(data.features, train)
    results = []
    for row in selected:
        if pre["fingerprint"] != row["feature_fingerprint"]:
            raise ValueError("robustness preprocessing changed")
        model = pickle.loads(check_binding(row["checkpoint"], root).read_bytes())
        clean, _groups = load_predictions(row, p["predictions"], root)
        score = model.predict_proba(x[test])[:, 1]
        if not np.allclose(score, clean.scores, rtol=1e-12, atol=1e-12):
            raise ValueError("frozen inference parity failed")
        draws = np.random.default_rng(p["robustness"]["seed"]).random(x[test].shape)
        for severity in p["robustness"]["rates"]:
            started = time.perf_counter()
            mask = draws < severity
            perturbed = np.where(mask, 0, x[test])
            changed = model.predict_proba(perturbed)[:, 1]
            pred = Predictions(clean.ids, clean.labels, changed)
            run_id = "phase21-robustness-" + digest([row["id"], severity])[:16]
            path = root / f"artifacts/phase21/{run_id}.npz"
            path.parent.mkdir(parents=True, exist_ok=True)
            np.savez_compressed(path, ids=pred.ids, label=pred.labels, probability=pred.scores)
            baseline = metrics(clean)["illicit_pr_auc"]
            result = {
                "run_id": run_id,
                "model": row["model"],
                "dataset": row["dataset"],
                "seed": 42,
                "severity": severity,
                "perturbation_seed": p["robustness"]["seed"],
                "parent": row["prediction"],
                "prediction": binding(path, root),
                "clean_ap": baseline,
                "metrics": metrics(pred),
                "label_checksum": array_digest(clean.labels),
                "labels_unchanged": True,
                "changed_record_count": int(mask.any(axis=1).sum()),
                "changed_value_count": int(mask.sum()),
                "status": "VALID",
                "elapsed_seconds": time.perf_counter() - started,
                "resources": resources(),
            }
            result["absolute_delta"] = result["metrics"]["illicit_pr_auc"] - baseline
            result["relative_delta"] = result["absolute_delta"] / baseline if baseline else None
            experiment(
                {**row, "prediction": result["prediction"]},
                p,
                result["elapsed_seconds"],
                result,
                root,
            )
            results.append(result)
    value = {
        "schema_version": "1.0.0",
        "protocol_fingerprint": p["fingerprint"],
        "results": results,
        "scope": "SINGLE_SEED_OFFLINE_MISSING_MEASUREMENT_STRESS_NOT_CRIMINAL_STRATEGY",
        "graph_robustness": "HISTORICAL_PHASE7_ONLY",
    }
    write(target, value)
    return value


def historical_lanes(p: dict[str, Any], root: Path = ROOT) -> None:
    """Keep historical aggregates separate from newly measured scientific results."""
    common = {"schema_version": "1.0.0", "protocol_fingerprint": p["fingerprint"]}

    def save(name: str, value: dict[str, Any]) -> None:
        write(root / f"evaluation_registry/phase21_{name}.json", {**common, **value})

    predictive = read(root / "evaluation_registry/phase21_predictive_results.json")["results"]
    temporal = []
    for r in predictive:
        if "temporal" not in r["split"]:
            continue
        match = next(
            (
                v
                for v in predictive
                if v["dataset"] == r["dataset"]
                and v["model"] == r["model"]
                and "random" in v["split"]
            ),
            None,
        )
        if match is None:
            continue
        a, b = match["metrics"]["illicit_pr_auc"], r["metrics"]["illicit_pr_auc"]
        temporal.append(
            {
                "dataset": r["dataset"],
                "model": r["model"],
                "random_ap": a,
                "temporal_ap": b,
                "absolute_delta": b - a,
                "relative_delta": (b - a) / a if a else None,
                "source_ids": [match["id"], r["id"]],
                "status": "VALID",
                "scope": "HISTORICAL_SINGLE_SEED_RECOMPUTED_DIFFERENT_TEST_DISTRIBUTIONS",
            }
        )
    save(
        "temporal_results",
        {
            "results": temporal,
            "warning": "random and temporal test populations differ; differences are descriptive, not paired causal effects",
        },
    )
    for name, source in [
        ("rolling_results", "mda_c_evidence.json"),
        ("typology_results", "phase7_typology_held_out_evidence.json"),
        ("graph_utility", "mda_e_graph_utility.json"),
        ("explanation_results", "phase9a_diagnostics.json"),
    ]:
        path = root / "evaluation_registry" / source
        save(
            name,
            {
                "status": "PARTIAL",
                "provenance": "HISTORICAL_REFERENCE_ONLY_NOT_NEW_PHASE21_MEASUREMENT",
                "source": binding(path, root),
                "evidence": read(path),
                "limitations": {
                    "rolling_results": "Development/rolling evidence is not pristine prospective testing; overlapping folds are not iid",
                    "typology_results": "AMLSim simulator-grounded labels; no supervised unseen-class F1 invented",
                    "graph_utility": "Development controls only; no final graph superiority test",
                    "explanation_results": "TreeSHAP attribution, not causal inference; connectedness NOT_APPLICABLE; no human interpretability evidence",
                }[name],
            },
        )
    save(
        "inductive_results",
        {
            "status": "NOT_EVALUABLE",
            "reason": "NOT_EVALUABLE_VALID_SPLIT_UNAVAILABLE",
            "note": "Unique transaction IDs or labelled components do not establish underlying entity-disjointness",
        },
    )
    for name in ("cross_dataset_results", "cross_chain_results"):
        save(
            name,
            {
                "status": "NOT_EVALUABLE",
                "reason": "TRANSFER_NOT_EVALUABLE_FEATURE_SEMANTICS",
                "contract": {
                    "shared_features": [],
                    "semantic_equivalence": "UNVERIFIED",
                    "normalization_partition": "source_train",
                    "unit_mapping": None,
                    "target_mapping": None,
                },
                "evidence": "Anonymous Elliptic transaction features and Ethereum account aggregates lack defensible shared semantics; no invented zero-filled representation",
            },
        )
    save(
        "rag_status",
        {
            "status": "BLOCKED_UPSTREAM",
            "dependency": "DEPENDENCY_BLOCKED_PHASE16",
            "partial_labels_accessed": False,
            "metrics": None,
            "required_inputs": [
                "frozen_completed_human_qrels",
                "selected_retriever",
                "final_phase16_metrics",
                "query_family_results",
                "sensitivity_results",
            ],
        },
    )
    save(
        "report_status",
        {
            "status": "BLOCKED_UPSTREAM",
            "dependency": "DEPENDENCY_BLOCKED_PHASE17_PHASE18",
            "real_reports": 0,
            "human_report_assessments": 0,
            "metrics": None,
            "reuse": "existing Phase18 infrastructure only; no provider recovery or synthetic scientific assessment",
        },
    )
    save(
        "governance_results",
        {
            "status": "PARTIAL",
            "scope": "FAIRNESS_AND_GOVERNANCE_DIAGNOSTICS",
            "provenance": "FROZEN_PHASE11_HISTORICAL_POLICY_EVIDENCE",
            "capacity": read(root / "evaluation_registry/phase11_alert_capacity.json"),
            "abstention": read(root / "evaluation_registry/phase11_abstention.json"),
            "bindings": [
                binding(root / "evaluation_registry" / n, root)
                for n in (
                    "phase11_alert_capacity.json",
                    "phase11_abstention.json",
                    "phase11_governance_policies.yaml",
                )
            ],
            "demographic_fairness_claim": False,
            "no_auto_clear": "deprioritized, abstained and below-threshold do not mean benign or safe",
        },
    )
    seed_path = root / "evaluation_registry/phase21_seed_results.json"
    runs = (
        [r for study in read(seed_path)["studies"] for r in study["per_seed"] if r.get("device")]
        if seed_path.exists()
        else []
    )
    save(
        "operational_results",
        {
            "status": "PARTIAL",
            "new_training_runs": [
                {
                    "run_id": r["run_id"],
                    "dataset": r["dataset"],
                    "model": r["model"],
                    "seed": r["seed"],
                    "device": r["device"],
                    "training_seconds": r.get("training_seconds"),
                    "inference_seconds": r.get("inference_seconds"),
                    "sample_count": r.get("metrics", {}).get("sample_count"),
                    "resources": r["resources"],
                    "peak_cuda_allocated_mib": r["peak_allocated_mib"],
                    "peak_cuda_reserved_mib": r["peak_reserved_mib"],
                }
                for r in runs
            ],
            "historical_pre_report_pipeline": binding(
                root / "evaluation_registry/phase19_profiling.json", root
            ),
            "historical_dashboard": binding(
                root / "evaluation_registry/phase20_performance.json", root
            ),
            "full_pipeline_latency": None,
            "cold_start": None,
            "reason": "no real generated reports; measured model batches do not establish full-pipeline latency",
            "memory_scope": "PROCESS_LIFETIME_PEAK_NOT_STAGE_INCREMENT",
        },
    )
