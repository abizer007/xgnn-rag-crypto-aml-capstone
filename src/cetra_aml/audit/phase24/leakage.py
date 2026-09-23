"""Independent split, temporal, preprocessing, and frozen-selection audit."""

from __future__ import annotations

from itertools import combinations
from pathlib import Path
from typing import Any

import numpy as np

from .contracts import read, safe_path, sha


def check_partitions(partitions: dict[str, Any]) -> list[str]:
    """Detect duplicate IDs and pairwise target-unit overlaps without exposing IDs."""
    errors = []
    for name, ids in partitions.items():
        if len(np.unique(ids)) != len(ids):
            errors.append(f"duplicate target IDs in {name}")
    for left, right in combinations(partitions, 2):
        if np.intersect1d(partitions[left], partitions[right]).size:
            errors.append(f"target overlap: {left}/{right}")
    return errors


def check_policy(record: dict[str, Any]) -> list[str]:
    """Fail explicit future use, forbidden fit partitions, and target-derived inputs."""
    errors = []
    if record.get("future_records_used") or record.get("future_topology_used"):
        errors.append("future evidence exposed to training")
    if record.get("feature_max_time", -float("inf")) > record.get("prediction_time", float("inf")):
        errors.append("future timestamp in feature")
    if "fit_partition" in record and record["fit_partition"] not in {"train", "train_only"}:
        errors.append("preprocessing fit outside training")
    if record.get("calibration_partition", "validation") not in {"validation", "training_oof"}:
        errors.append("calibration test use")
    if record.get("target_derived_features"):
        errors.append("target-derived feature included")
    return errors


def audit(root: Path) -> dict[str, Any]:
    """Read exact split arrays and provenance; never train, infer, or repair science."""
    critical: list[str] = []
    gaps: list[str] = []
    records = []
    results = read(root, "evaluation_registry/phase21_predictive_results.json")["results"]
    pairs = sorted({(x["dataset"], x["split"]) for x in results})
    for dataset, split in pairs:
        path = f"data_registry/split_indices/{dataset}/{split}.json"
        manifest = read(root, path)
        partitions: dict[str, Any] = {}
        bindings = {}
        if "indices_artifact" in manifest:
            artifact = manifest["indices_artifact"]
            target = safe_path(root, artifact)
            bindings[artifact] = sha(target)
            if bindings[artifact] != manifest["indices_sha256"]:
                critical.append(f"split corruption: {path}")
            with np.load(target, allow_pickle=False) as data:
                partitions = {name: data[name].copy() for name in ("train", "validation", "test")}
            expected = {name: manifest["counts"][name]["rows"] for name in partitions}
        else:
            expected = {}
            for name, part in manifest["partitions"].items():
                target = safe_path(root, part["ids_file"])
                bindings[part["ids_file"]] = sha(target)
                if bindings[part["ids_file"]] != part["ids_checksum"]:
                    critical.append(f"split corruption: {path}/{name}")
                with np.load(target, allow_pickle=False) as data:
                    partitions[name] = data["tx_id"][data[part["array"]] == part["selector"]]
                expected[name] = part["count"]
        row_partitions = partitions
        unit = "transaction ID"
        if "indices_artifact" in manifest:
            prepared = read(root, f"data/prepared/{dataset}/manifest.json")
            key = (
                "address"
                if dataset == "ethereum_fraud"
                else "component_id"
                if dataset == "elliptic2"
                else "transaction_ids"
            )
            with np.load(safe_path(root, prepared["artifact"]), allow_pickle=False) as data:
                partitions = {name: data[key][indices] for name, indices in row_partitions.items()}
            unit = key
        findings = check_partitions(partitions)
        if any(len(partitions[name]) != count for name, count in expected.items()):
            findings.append("partition cardinality differs from manifest")
        temporal: dict[str, Any] = {}
        if "temporal" in split and dataset in {"elliptic", "elliptic_plus_plus"}:
            prepared = read(root, f"data/prepared/{dataset}/manifest.json")
            with np.load(safe_path(root, prepared["artifact"]), allow_pickle=False) as arrays:
                time = arrays["time_step"]
                temporal = {
                    k: {"min": int(time[v].min()), "max": int(time[v].max())}
                    for k, v in row_partitions.items()
                }
            if (
                temporal["train"]["max"] >= temporal["validation"]["min"]
                or temporal["validation"]["max"] >= temporal["test"]["min"]
            ):
                findings.append("temporal ordering violated")
        elif "temporal" in split:
            temporal = {k: v["time_range"] for k, v in manifest["partitions"].items()}
            if (
                temporal["train"]["maximum"] >= temporal["validation"]["minimum"]
                or temporal["validation"]["maximum"] >= temporal["test"]["minimum"]
            ):
                findings.append("registered temporal ordering violated")
            gaps.append(
                f"{split}: time ranges checked in manifest; per-transaction timestamp reconstruction not performed"
            )
        critical.extend(f"{split}: {e}" for e in findings)
        records.append(
            {
                "dataset": dataset,
                "split": split,
                "manifest": path,
                "manifest_sha256": sha(root / path),
                "bindings": bindings,
                "counts": {k: len(v) for k, v in partitions.items()},
                "claimed_isolation": manifest.get("policy", manifest.get("constraints")),
                "verified_isolation": unit + " disjoint",
                "stronger_isolation_not_claimed": "No additional entity, background-graph or inductive isolation inferred",
                "temporal": temporal,
                "findings": findings,
            }
        )
    preprocessing = []
    for dataset in sorted({x[0] for x in pairs}):
        path = f"data/prepared/{dataset}/manifest.json"
        prepared = read(root, path)

        def walk(value: Any, dataset: str = dataset, path: str = path) -> None:
            if isinstance(value, dict):
                if "fit_partition" in value:
                    critical.extend(f"{dataset}: {e}" for e in check_policy(value))
                    preprocessing.append({"dataset": dataset, "source": path, "record": value})
                for child in value.values():
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)

        walk(prepared.get("preprocessing", {}))
    calibration = read(root, "evaluation_registry/phase11_calibration_firewall.yaml")
    for name, model in calibration["models"].items():
        if model["fit_partition"] != "validation":
            critical.append(f"{name}: calibration fit partition violation")
    if calibration["test_score_transformed_before_freeze"]:
        critical.append("test calibration before freeze")
    seed_checks = []
    for phase in (21, 22):
        for study in read(root, f"evaluation_registry/phase{phase}_seed_results.json")["studies"]:
            runs = study["per_seed"]
            seeds = [x["seed"] for x in runs]
            expected_seeds = study["seeds"]
            if sorted(seeds) != sorted(expected_seeds) or len(set(seeds)) != len(seeds):
                critical.append(f"Phase{phase}: seed omission or duplication")
            identities = {
                (
                    x.get("split"),
                    x.get("split_fingerprint"),
                    x.get("id_checksum"),
                    x.get("label_checksum"),
                )
                for x in runs
            }
            if len(identities) != 1:
                critical.append(f"Phase{phase}: split/target identity changed between seeds")
            seed_checks.append(
                {
                    "phase": phase,
                    "model": study.get("model"),
                    "seeds": seeds,
                    "identities": [list(x) for x in identities],
                }
            )
    protocol = read(root, "evaluation_registry/phase22_protocol.yaml")
    gaps += [
        "Feature fit-partition provenance inspected, but no new fit or full causal re-derivation performed",
        "Graph visibility, resampling, class-weight and target-alias audit requires model-specific implementation review; not proven by split disjointness",
        "Anonymous feature semantics and source aggregate temporal safety remain unverified",
        "Historical test exposure limits confirmatory independence; test set is not pristine",
    ]
    return {
        "schema_version": "1.0.0",
        "audit_kind": "INDEPENDENT_CODEPATH_AUDIT",
        "status": "FAIL_MATERIAL_LEAKAGE_FOUND"
        if critical
        else "PARTIAL_AUDIT_EVIDENCE_UNAVAILABLE",
        "splits": records,
        "preprocessing": preprocessing,
        "calibration_source": "evaluation_registry/phase11_calibration_firewall.yaml",
        "calibration_models_checked": list(calibration["models"]),
        "seed_checks": seed_checks,
        "phase22_freeze": {
            k: protocol[k]
            for k in ("created_at", "fingerprint", "selection_policy", "test_exposure")
        },
        "critical_findings": critical,
        "coverage_gaps": gaps,
    }
