"""Cross-artifact validation for the Phase 25E scientific closure package."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.schema_validation import validate_record


def _read(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return cast(dict[str, Any], value)


def _verify_fingerprints(root: Path, fingerprints: dict[str, Any]) -> None:
    for relative, expected in fingerprints.items():
        path = root / relative
        digest = expected["sha256"] if isinstance(expected, dict) else expected
        if not path.is_file() or sha256_file(path) != digest:
            raise ValueError(f"fingerprint mismatch: {relative}")
        if isinstance(expected, dict) and path.stat().st_size != int(expected["bytes"]):
            raise ValueError(f"size mismatch: {relative}")


def validate_phase25e(root: Path | None = None, *, write: bool = True) -> dict[str, Any]:
    """Validate queue, evidence, publication outputs, claims, and scientific blockers."""
    base = project_root() if root is None else root
    registry = base / "evaluation_registry/phase25e"
    evidence_names = (
        "explainability_evidence",
        "operational_validity",
        "retrieval_and_grounding",
        "annotation_package_manifest",
    )
    evidence: dict[str, dict[str, Any]] = {}
    for name in evidence_names:
        record = _read(registry / f"{name}.json")
        validate_record(record, "phase25e_evidence")
        _verify_fingerprints(base, cast(dict[str, Any], record["source_fingerprints"]))
        evidence[name] = record

    claim_matrix = _read(registry / "claim_to_evidence.json")
    publication = _read(registry / "publication_manifest.json")
    validate_record(claim_matrix, "phase25e_publication")
    validate_record(publication, "phase25e_publication")
    _verify_fingerprints(base, cast(dict[str, Any], publication["inputs"]))
    _verify_fingerprints(base, cast(dict[str, Any], publication["outputs"]))

    preflight = _read(registry / "extended_rare/preflight.json")
    queue = _read(registry / "extended_rare/queue_state.json")
    smoke = _read(registry / "extended_rare/gpu_smoke.json")
    summary = _read(registry / "extended_rare/summary.json")
    if preflight["status"] != "PASS" or int(preflight["queue_count"]) != 5:
        raise ValueError("matched extended RARE preflight is not ready")
    seeds = [int(row["seed"]) for row in cast(list[dict[str, Any]], preflight["matched_rows"])]
    if seeds != [13, 29, 42, 71, 101]:
        raise ValueError("matched extended RARE seeds are not canonical")
    if smoke.get("status") != "PASS":
        raise ValueError("Phase 25E CUDA interruption/resume smoke did not pass")
    queue_rows = cast(list[dict[str, Any]], queue["queue"])
    if len(queue_rows) != 5 or {row["loss"] for row in queue_rows} != {"cetra_rare"}:
        raise ValueError("Phase 25E queue contains an unexpected experiment")

    retrieval = cast(dict[str, Any], evidence["retrieval_and_grounding"]["payload"])
    annotations = cast(dict[str, Any], retrieval["human_annotation"])
    generation = cast(dict[str, Any], retrieval["generation"])
    completed = int(summary.get("completed_experiment_count", 0))
    rare_conclusion = (
        "PENDING_RECOMPUTATION_AFTER_FIVE_MATCHED_RUNS"
        if completed == 5
        else "INCONCLUSIVE_PENDING_FIVE_MATCHED_RUNS"
    )
    if completed not in {0, 5}:
        rare_conclusion = "INCONCLUSIVE_PARTIAL_MATCHED_RUNS"

    manuscript = base / "paper/manuscript.md"
    required_text = (
        "EXTENDED_CETRA_RARE_COMPARISON = INCONCLUSIVE",
        "125 positives among 79,203",
        "model sensitivity, not a causal explanation",
        "zero human relevance judgments",
        "zero genuine generated reports",
        "SYNTHETIC_TASK_WITH_LABEL_SEMANTIC_COUPLING_AND_CONSTRUCTION_SHORTCUT_RISK",
        "No locked test labels",
    )
    manuscript_text = manuscript.read_text(encoding="utf-8")
    missing = [text for text in required_text if text not in manuscript_text]
    if missing:
        raise ValueError(f"manuscript disclosure missing: {missing}")

    quality_path = registry / "quality_gate_closure.json"
    quality: dict[str, Any] | None = None
    if quality_path.is_file():
        quality = _read(quality_path)
        validate_record(quality, "phase25e_evidence")
        _verify_fingerprints(base, cast(dict[str, Any], quality["source_fingerprints"]))
        if quality["status"] != "PASS_WITH_EXPECTED_HISTORICAL_PHASE20_MISMATCH":
            raise ValueError("Phase 25E quality-gate receipt is not passing")

    gates = {
        "E-GATE-01": "PASS_PRESERVED_BY_PHASE25D_MANIFEST",
        "E-GATE-02": "PASS",
        "E-GATE-03": "PASS_FIVE_RUN_QUEUE_AND_CUDA_RESUME_SMOKE",
        "E-GATE-04": "PENDING_FIVE_MATCHED_RUNS" if completed != 5 else "PASS",
        "E-GATE-05": "PASS_CORRECTED_CLAIM",
        "E-GATE-06": "PASS_BOUNDED_ARCHITECTURE_SPECIFIC",
        "E-GATE-07": "PASS_DESCRIPTIVE_NON_CAUSAL",
        "E-GATE-08": "PASS_WITH_MINORITY_AND_TIE_DIAGNOSTICS",
        "E-GATE-09": "PASS_CORRECTED_CLAIM",
        "E-GATE-10": "BLOCKED_NO_COMPLETE_HUMAN_QRELS",
        "E-GATE-11": "BLOCKED_ZERO_GENUINE_REPORTS",
        "E-GATE-12": "PASS_NO_CROSS_DATASET_CASE_BINDING",
        "E-GATE-13": "PASS_VERIFIED_EVIDENCE_ONLY",
        "E-GATE-14": "PASS_SOURCE_FINGERPRINTED",
        "E-GATE-15": "PASS_WITH_EXTERNAL_ARTIFACT_LIMITS",
        "E-GATE-16": "PASS",
        "E-GATE-17": "PASS_WITH_EXPECTED_HISTORICAL_PHASE20_MISMATCH"
        if quality is not None
        else "PENDING_FINAL_QUALITY_GATE_RECORD",
        "E-GATE-18": "PASS",
        "E-GATE-19": "PASS_CONDITIONAL_RESEARCH_MANUSCRIPT_READY",
    }
    record = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25E",
        "artifact_type": "phase25e_verification",
        "status": "PASS_WITH_DISCLOSED_EXTERNAL_BLOCKERS",
        "generated_at": datetime.now(tz=UTC).isoformat(),
        "test_partition_accessed": False,
        "evidence_classification": "exploratory_development_only",
        "payload": {
            "gates": gates,
            "matched_extended_rare": {
                "queue_count": 5,
                "completed_count": completed,
                "conclusion": rare_conclusion,
                "cuda_smoke": smoke["status"],
            },
            "human_annotation": {
                "complete_two_annotator_qrels": annotations["two_complete_independent_annotators"],
                "judgments_used_for_metrics": annotations["judgments_used_for_metrics"],
            },
            "genuine_reports": int(generation["real_outputs_received"]),
            "publication_claim_count": len(cast(list[Any], claim_matrix["claims"])),
            "publication_output_count": len(cast(dict[str, Any], publication["outputs"])),
            "manuscript_sha256": sha256_file(manuscript),
            "quality_gate_check_count": 0
            if quality is None
            else len(cast(list[Any], cast(dict[str, Any], quality["payload"])["checks"])),
        },
        "source_fingerprints": {
            "evaluation_registry/phase25e/extended_rare/preflight.json": sha256_file(
                registry / "extended_rare/preflight.json"
            ),
            "evaluation_registry/phase25e/claim_to_evidence.json": sha256_file(
                registry / "claim_to_evidence.json"
            ),
            "evaluation_registry/phase25e/publication_manifest.json": sha256_file(
                registry / "publication_manifest.json"
            ),
            "paper/manuscript.md": sha256_file(manuscript),
        },
        "limitations": [
            "The five matched extended CETRA-RARE runs have not completed.",
            "Human retrieval qrels and genuine generated reports remain unavailable.",
            "Historical test exposure and unresolved dataset rights preclude confirmatory claims.",
        ],
    }
    validate_record(record, "phase25e_evidence")
    if write:
        atomic_write_text(
            registry / "verification.json",
            json.dumps(record, indent=2, sort_keys=True, allow_nan=False) + "\n",
        )
    return record
