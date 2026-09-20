"""Phase21 validators: independently gate predictive, statistical and full readiness."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np

from cetra_aml.schema_validation import validate_record

from .contracts import ROOT, array_digest, check_binding, digest, protocol, read
from .predictive import aggregate_seeds, load_predictions
from .statistics import holm


def validate(
    root: Path = ROOT,
    *,
    real_local: bool = False,
    predictive_ready: bool = False,
    statistical_ready: bool = False,
    scientific_ready: bool = False,
) -> dict[str, Any]:
    """Check fingerprints, exact memberships, receipts, seed completeness and upstream gates."""
    # Offline validation checks tracked hashes; only --real-local requires ignored binaries.
    if real_local:
        p = protocol(root)
    else:
        p = read(root / "evaluation_registry/phase21_protocol.yaml")
        if digest({k: v for k, v in p.items() if k != "fingerprint"}) != p["fingerprint"]:
            raise ValueError("protocol tampering")
        for b in p["bindings"]:
            if not b["path"].startswith(("artifacts/", "data/")):
                check_binding(b, root)
    firewall = read(root / "evaluation_registry/phase21_firewall.yaml")
    for k in (
        "phase16_partial_labels_accessed",
        "test_tuning_performed",
        "test_threshold_tuning",
        "seed_cherry_picking",
        "cross_dataset_edge_invention",
        "feature_semantics_invented",
        "Phase22_tasks_executed",
    ):
        if firewall[k] is not False:
            raise ValueError("firewall violation: " + k)
    if firewall["protocol_fingerprint"] != p["fingerprint"]:
        raise ValueError("firewall binding")
    evidence = read(root / "evaluation_registry/phase21_evidence.json")
    for a in evidence["artifacts"]:
        check_binding(a, root)
    results = read(root / "evaluation_registry/phase21_predictive_results.json")
    validate_record(results, "phase21_result")
    if len(results["results"]) != sum(r["status"] == "ELIGIBLE" for r in p["predictions"]):
        raise ValueError("silent omission of eligible model")
    if real_local:
        for r in results["results"]:
            pred, _ = load_predictions(r, p["predictions"], root)
            if (
                array_digest(pred.labels) != r["label_checksum"]
                or array_digest(pred.ids) != r["id_checksum"]
                or array_digest(pred.scores) != r["prediction_checksum"]
            ):
                raise ValueError("raw prediction binding mismatch")
            check_binding(r["checkpoint"], root)
    studies = read(root / "evaluation_registry/phase21_seed_results.json")["studies"]
    if {s["model_id"] for s in studies} != set(p["five_seed_models"]):
        raise ValueError("missing seed study")
    for study in studies:
        expected = aggregate_seeds(study["per_seed"], p["seeds"])
        for key in ("status", "mean", "std", "completed_seeds", "missing_or_failed_seeds"):
            if study[key] != expected[key]:
                raise ValueError("seed aggregation mismatch")
        valid = [r for r in study["per_seed"] if r["status"] == "VALID"]
        if real_local:
            reference = None
            for r in valid:
                pred, _ = load_predictions(r, p["predictions"], root)
                if reference is not None:
                    reference.aligned(pred)
                reference = pred
                check_binding(r["checkpoint"], root)
        if len({digest(r["configuration"]) for r in valid}) != 1:
            raise ValueError("seed-specific configuration change")
    stats = read(root / "evaluation_registry/phase21_statistics.json")["comparisons"]
    if [c["comparison"] for c in stats] != p["primary_comparisons"]:
        raise ValueError("comparison family mismatch")
    adjusted = holm([c["test"]["raw_p"] for c in stats])
    for c, q in zip(stats, adjusted, strict=True):
        if (
            c["test"]["adjusted_p"] != q
            or c["ci"]["resamples"] != p["bootstrap"]["resamples"]
            or c["test"]["resamples"] != p["statistics"]["resamples"]
        ):
            raise ValueError("invalid statistics")
        if not np.isfinite(c["test"]["effect_size_ap"]):
            raise ValueError("effect absent")
    for path in (root / "evaluation_registry/phase21_runs").glob("*.json"):
        validate_record(read(path), "experiment_result")
    baseline = {
        t["id"]: t for t in read(root / "evaluation_registry/phase21_ledger_baseline.json")["tasks"]
    }
    tasks = read(root / "planning/master_work_breakdown.yaml")["tasks"]
    if len(tasks) != 200 or len({t["id"] for t in tasks}) != 200:
        raise ValueError("ledger coverage")
    for t in tasks:
        if not 151 <= t["canonical_number"] <= 168 and t != baseline[t["id"]]:
            raise ValueError("upstream/downstream task changed")
        if t["canonical_title"] != baseline[t["id"]]["canonical_title"]:
            raise ValueError("canonical title changed")
    for name in ("rag_status", "report_status"):
        r = read(root / f"evaluation_registry/phase21_{name}.json")
        if r["status"] != "BLOCKED_UPSTREAM" or r["metrics"] is not None:
            raise ValueError("fabricated downstream readiness")
    if predictive_ready and not evidence["predictive_ready"]:
        raise ValueError("predictive not ready")
    if statistical_ready and not evidence["statistical_ready"]:
        raise ValueError("statistics not ready")
    if scientific_ready and not evidence["scientific_ready"]:
        raise ValueError(
            "FULL_PHASE21_SCIENTIFIC_READY=false: P160/P161 and partial lanes remain blocked"
        )
    return {
        "status": "PASS",
        "real_local": real_local,
        "prediction_sets": len(results["results"]),
        "five_seed_studies": len(studies),
        "comparisons": len(stats),
        "scientific_ready": False,
    }
