"""Independent cross-artifact verification for the Phase 25H package."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import numpy as np

from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.evaluation.phase25h import (
    ASSESSMENT_ROOT,
    FREEZE_RECEIPT_PATH,
    GCN_REGISTRY_ROOT,
    HGB_REPRODUCTION_PATH,
    PROTOCOL_ID,
    _read_json,
    build_model_inventory,
    recover_assessment,
    validate_freeze_receipt,
)
from cetra_aml.schema_validation import validate_record


def _write_json(path: Path, value: object) -> None:
    atomic_write_text(path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def _verify_synthetic_package(root: Path) -> dict[str, Any]:
    output_root = root / "artifacts/phase25h/synthetic_rehearsal"
    recovery = recover_assessment(root, output_root)
    final = output_root / "final"
    manifest = _read_json(final / "execution_manifest.json")
    validate_record(manifest, "phase25h_execution_manifest")
    if manifest["synthetic"] is not True or manifest["test_partition_accessed"] is not False:
        raise ValueError("synthetic rehearsal is mislabeled")
    for name, raw in cast(Mapping[str, Any], manifest["aggregate_outputs"]).items():
        entry = cast(Mapping[str, Any], raw)
        path = root / str(entry["path"])
        if sha256_file(path) != entry["sha256"]:
            raise ValueError(f"synthetic aggregate hash drift: {name}")
    temporal = _read_json(final / "temporal_metrics.json")
    paired = _read_json(final / "paired_comparisons.json")
    summary = _read_json(final / "summary.json")
    validate_record(temporal, "phase25h_temporal_metrics")
    validate_record(paired, "phase25h_paired_comparisons")
    validate_record(summary, "phase25h_summary")
    undefined = [
        reason
        for run in cast(Sequence[Mapping[str, Any]], temporal["runs"])
        for step in cast(Sequence[Mapping[str, Any]], run["steps"])
        for reason in cast(Sequence[str], step["undefined_metrics"])
    ]
    if not any("single_class_population" in reason for reason in undefined):
        raise ValueError("synthetic rehearsal did not exercise undefined single-class metrics")
    return {
        "status": "PASS",
        "completed_run_count": len(cast(Sequence[Any], manifest["completed_runs"])),
        "model_keys": sorted(
            {str(run["model_key"]) for run in cast(Sequence[Mapping[str, Any]], temporal["runs"])}
        ),
        "paired_comparison_count": len(cast(Sequence[Any], paired["comparisons"])),
        "undefined_metric_cases_present": True,
        "incomplete_staging_preserved": len(cast(Sequence[Any], recovery["incomplete_staging"])),
        "test_partition_accessed": False,
    }


def _gcn_evidence(root: Path) -> dict[str, Any]:
    records: list[dict[str, Any]] = []
    for path in sorted((root / GCN_REGISTRY_ROOT).glob("*.json")):
        record = _read_json(path)
        validate_record(record, "phase25h_gcn_experiment")
        records.append(record)
    if len(records) != 15:
        raise ValueError("strict GCN evidence does not contain 15 completed runs")
    by_topology: dict[str, list[float]] = {}
    for record in records:
        model = cast(Mapping[str, Any], record["model"])
        training = cast(Mapping[str, Any], record["training"])
        dataset = cast(Mapping[str, Any], record["dataset"])
        firewall = cast(Mapping[str, Any], dataset["firewall"])
        if any(bool(value) for value in firewall.values()):
            raise ValueError("strict GCN firewall record contains future access")
        topology = str(model["topology"])
        metric = cast(Mapping[str, Any], cast(Mapping[str, Any], record["metrics"])["validation"])
        by_topology.setdefault(topology, []).append(float(metric["average_precision"]))
        if int(training["maximum_epochs"]) != 200:
            raise ValueError("strict GCN optimization budget drift")
    return {
        "status": "PASS",
        "run_count": len(records),
        "topologies": {
            key: {
                "count": len(values),
                "average_precision_mean": float(np.mean(values)),
                "average_precision_sample_standard_deviation": float(np.std(values, ddof=1)),
            }
            for key, values in sorted(by_topology.items())
        },
        "checkpoint_sha256": [
            cast(Mapping[str, Any], cast(Mapping[str, Any], record["artifacts"])["checkpoint"])[
                "sha256"
            ]
            for record in records
        ],
        "test_partition_accessed": False,
    }


def validate_phase25h(
    root: Path | None = None, *, ignore_verification: bool = False
) -> dict[str, Any]:
    """Verify every non-assessment Phase 25H artifact without opening locked data."""
    base = project_root() if root is None else root
    freeze = validate_freeze_receipt(base)
    hgb = _read_json(base / HGB_REPRODUCTION_PATH)
    validate_record(hgb, "phase25h_hgb_reproduction")
    if float(hgb["maximum_metric_delta"]) != 0.0:
        raise ValueError("HGB validation reconstruction is not exact")
    equivalence = _read_json(base / "evaluation_registry/phase25h/historical_gcn_equivalence.json")
    validate_record(equivalence, "phase25h_gcn_equivalence")
    metadata_addendum = _read_json(
        base / "evaluation_registry/phase25h/graphsage_metadata_addendum.json"
    )
    validate_record(metadata_addendum, "phase25h_metadata_addendum")
    gcn = _gcn_evidence(base)
    synthetic = _verify_synthetic_package(base)
    inventory = build_model_inventory(base)

    if (base / "evaluation_registry/phase25h/owner_authorization.json").exists():
        raise ValueError("Phase 25H package unexpectedly contains owner authorization")
    assessment = base / ASSESSMENT_ROOT
    if assessment.exists() and ((assessment / "final").exists() or (assessment / "runs").exists()):
        raise ValueError("real Phase 25H assessment evidence exists before authorization")
    original_protocol_hash = sha256_file(
        base / "configs/models/phase25f/final_evaluation_protocol.yaml"
    )
    if original_protocol_hash != "65ed5734bba747d118b640344b00f3ad4c08d2213744bd6e50f34b42d8e44d70":
        raise ValueError("immutable Phase 25F protocol changed")
    required_docs = [
        "docs/phase25/phase25h_temporal_protocol_repair.md",
        "docs/phase25/phase25h_corrected_gcn_benchmark.md",
        "docs/phase25/phase25h_hgb_reproduction.md",
        "docs/phase25/phase25h_graphsage_metadata_addendum.md",
        "docs/phase25/phase25h_independent_preparation_audit.md",
        "docs/phase25/phase25h_completion_report.md",
    ]
    missing_docs = [path for path in required_docs if not (base / path).is_file()]
    if missing_docs:
        raise FileNotFoundError(f"Phase 25H documents missing: {missing_docs}")
    addendum = (base / "docs/phase25/phase25h_graphsage_metadata_addendum.md").read_text(
        encoding="utf-8"
    )
    if (
        "explicit root transformation" not in addendum
        or "historical records remain immutable" not in addendum
    ):
        raise ValueError("GraphSAGE metadata addendum is incomplete")
    benchmark = (base / "docs/phase25/phase25h_corrected_gcn_benchmark.md").read_text(
        encoding="utf-8"
    )
    if "artificial self-edges" not in benchmark:
        raise ValueError("shuffled-topology limitation is not preserved")

    verification_path = base / "evaluation_registry/phase25h/verification.json"
    verification_status = "PENDING_QUALITY_GATE_RECORD"
    readiness = "PREPARATION_PARTIALLY_COMPLETE"
    if verification_path.exists() and not ignore_verification:
        verification = _read_json(verification_path)
        validate_record(verification, "phase25h_verification")
        verification_status = str(verification["status"])
        readiness = str(verification["readiness_classification"])
    return {
        "status": verification_status,
        "readiness_classification": readiness,
        "protocol_id": PROTOCOL_ID,
        "protocol_sha256": freeze["protocol_sha256"],
        "dependency_count": freeze["dependency_count"],
        "selected_model_count": len(inventory),
        "strict_gcn": gcn,
        "hgb_validation_reproduction": {
            "status": hgb["status"],
            "prediction_sha256": cast(Mapping[str, Any], hgb["validation_predictions"])["sha256"],
            "maximum_metric_delta": hgb["maximum_metric_delta"],
        },
        "historical_gcn_equivalence": {
            "all_equivalent_within_tolerance": equivalence["all_equivalent_within_tolerance"],
            "historical_fitting_contract_compliant": False,
        },
        "synthetic_rehearsal": synthetic,
        "phase25f_protocol_sha256": original_protocol_hash,
        "owner_authorization_present": False,
        "test_partition_accessed": False,
        "final_assessment_status": "NOT_EXECUTED",
    }


def build_verification_record(quality_gates_path: Path, root: Path | None = None) -> dict[str, Any]:
    """Bind independently executed quality-gate results to the verified evidence package."""
    base = project_root() if root is None else root
    quality_gates = _read_json(quality_gates_path)
    results = cast(Sequence[Mapping[str, Any]], quality_gates["results"])
    if not results or any(result["status"] != "PASS" for result in results):
        raise ValueError("all registered Phase 25H quality gates must pass")
    existing_path = base / "evaluation_registry/phase25h/verification.json"
    core = validate_phase25h(base, ignore_verification=True)
    receipt = _read_json(base / FREEZE_RECEIPT_PATH)
    findings = [{"id": f"P25G-F{index:02d}", "status": "RESOLVED"} for index in range(1, 9)]
    record = {
        "schema_version": "2.0.0",
        "phase": "PHASE_25H",
        "protocol_id": PROTOCOL_ID,
        "protocol_sha256": core["protocol_sha256"],
        "status": "PASS",
        "readiness_classification": "ASSESSMENT_READY_PENDING_OWNER_AUTHORIZATION",
        "findings": findings,
        "quality_gates": quality_gates,
        "dependency_closure": {
            "sha256": cast(Mapping[str, Any], receipt["source_state"])["dependency_closure_sha256"],
            "count": len(
                cast(
                    Sequence[Any], cast(Mapping[str, Any], receipt["source_state"])["dependencies"]
                )
            ),
        },
        "checkpoint_sha256": cast(Mapping[str, Any], core["strict_gcn"])["checkpoint_sha256"],
        "hgb_prediction_sha256": cast(Mapping[str, Any], core["hgb_validation_reproduction"])[
            "prediction_sha256"
        ],
        "synthetic_rehearsal": core["synthetic_rehearsal"],
        "test_partition_accessed": False,
        "final_assessment_status": "NOT_EXECUTED",
        "generated_at": datetime.now(tz=UTC).isoformat(),
    }
    validate_record(record, "phase25h_verification")
    _write_json(existing_path, record)
    return record
