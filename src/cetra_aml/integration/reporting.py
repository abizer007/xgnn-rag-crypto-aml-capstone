"""Phase19 tracked engineering evidence and explicit scientific gates."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any

import jsonschema  # type: ignore[import-untyped]
import yaml

from cetra_aml.integration.contracts import CONFIG, LOCAL, STAGES
from cetra_aml.integration.package import validate_package
from cetra_aml.integration.storage import atomic_json, audit_events, verify_bindings
from cetra_aml.knowledge.provenance import file_sha256, fingerprint, read, require

TASKS = {
    f"P{i:03}": "complete" if i in (128, 130, 134, 135, 136) else "partial" for i in range(127, 138)
}


def artifact_schema(root: Path, value: Any, definition: str) -> None:
    """Validate a supporting versioned Phase19 contract without duplicating parent schemas."""
    schema = read(root / "src/cetra_aml/schemas/phase19_artifact.schema.json")
    schema["$ref"] = "#/$defs/" + definition
    jsonschema.Draft202012Validator(schema).validate(value)


REASONS = {
    "P127": "Registered Phase6 metadata adapter and per-target synthetic adapter test; no persisted individual Phase6 scores consumed.",
    "P128": "Twelve saved account/component detector outputs bound without cross-task comparison; six AMLSim prediction absences preserved.",
    "P129": "Interface complete; P052-P059 planned and no canonical intrinsic mask exists.",
    "P130": "Exact saved Phase11 calibration identity, probabilities, confidence, budget, review and abstention bound for twelve cases.",
    "P131": "All 48 frozen query mappings integrated; final retriever/alignment evidence pending Phase16.",
    "P132": "Saved retrieval and Phase17 contexts integrated; zero real reports, provider blocked.",
    "P133": "All cases reach provider gate and partial packages; full real inference pipeline remains blocked.",
    "P134": "Eighteen provisional machine packages schema validated with deterministic identities and explicit absence.",
    "P135": "Eighteen cases processed sequentially; second batch reuses all valid outputs.",
    "P136": "Checkpoint recovery, failure isolation, stale rejection and atomic writes verified on fixtures; real append-only audit chain verified.",
    "P137": "Executed integration stages profiled; full real end-to-end latency unavailable while report generation is blocked.",
}


def publish(root: Path, manifest: dict[str, Any], resume: dict[str, Any]) -> dict[str, Any]:
    """Publish non-content summaries only after real package validation."""
    require(not manifest["fixture_only"] and len(manifest["records"]) == 18, "REAL_BATCH_REQUIRED")
    require(manifest["failed_count"] == 0 and manifest["partial_count"] == 18, "BATCH_NOT_READY")
    require(resume["cache_hits"] == 18, "RESUME_NOT_VERIFIED")
    capabilities: Counter[str] = Counter()
    for row in manifest["records"]:
        package = read(Path(row["package_path"]))
        validate_package(package)
        for stage in STAGES[1:-1]:
            capabilities[stage + ":" + package["content"][stage]["status"]] += 1
    firewall: dict[str, Any] = {
        k: False
        for k in (
            "phase16_human_labels_accessed",
            "phase16_qrels_accessed",
            "canonical_retriever_selected",
            "predictive_training",
            "new_predictive_inference",
            "SHAP_recomputation",
            "calibration_refit",
            "retrieval_inference",
            "LLM_generation",
            "Phase18_real_metrics_used",
            "Phase20_tasks_executed",
        )
    }
    firewall["real_reports_generated"] = 0
    atomic_json(root / "evaluation_registry/phase19_firewall.yaml", firewall)
    atomic_json(root / "evaluation_registry/phase19_batch_manifest.json", manifest)
    atomic_json(root / "evaluation_registry/phase19_resume_manifest.json", resume)
    atomic_json(root / "evaluation_registry/phase19_profiling.json", manifest["profiling"])
    config = read(root / CONFIG)
    atomic_json(
        root / "evaluation_registry/phase19_hypotheses.yaml",
        {
            "schema_version": "1.0.0",
            "hypotheses": [
                {
                    "id": f"H19.{i}",
                    "status": "SUPPORTED_REAL_ARTIFACT_INTEGRATION"
                    if i != 4
                    else "SUPPORTED_IMPLEMENTATION",
                    "scientific_status": "NOT_ASSESSED_SCIENTIFICALLY",
                    "claim": text,
                    "evidence": "evaluation_registry/phase19_evidence.json",
                }
                for i, text in enumerate(
                    (
                        "Heterogeneous saved detector outputs preserve target semantics",
                        "Calibration, explanation and retrieval retain provenance",
                        "Capability absence permits honest partial packages",
                        "Recovery preserves deterministic outputs",
                        "Batch audit chains verify",
                        "Blocked stages retain null timings",
                    ),
                    1,
                )
            ],
        },
    )
    atomic_json(
        root / "evaluation_registry/research_claims_phase19.yaml",
        {
            "schema_version": "1.0.0",
            "scope": "IMPLEMENTATION_INTEGRATION_ONLY",
            "claims": [
                {
                    "id": f"C19-{i}",
                    "status": "SUPPORTED_IMPLEMENTATION",
                    "statement": reason,
                    "evidence": "evaluation_registry/phase19_batch_manifest.json",
                }
                for i, reason in enumerate(
                    (
                        REASONS["P128"],
                        REASONS["P130"],
                        REASONS["P129"],
                        REASONS["P134"],
                        REASONS["P136"],
                        REASONS["P137"],
                    ),
                    1,
                )
            ],
        },
    )
    paths = [p for p in (root / "src/cetra_aml/integration").glob("*.py")]
    paths += [
        root / p
        for p in (
            "scripts/run_phase19.py",
            "scripts/validate_phase19.py",
            "src/cetra_aml/schemas/phase19_investigation_package.schema.json",
            "tests/test_phase19.py",
        )
    ]
    paths.append(root / "src/cetra_aml/schemas/phase19_artifact.schema.json")
    evidence = {
        "schema_version": "1.0.0",
        "phase": "PHASE_19P",
        "decision": "INTEGRATION-PATH-1",
        "decision_name": "PROVISIONAL_CORE_PIPELINE_READY_REPORT_BLOCKED",
        "scientific_status": "SCIENTIFIC_INTEGRATION_PENDING",
        "task_statuses": TASKS,
        "task_reasons": REASONS,
        "parent_bindings": config["parent_bindings"],
        "config_fingerprint": fingerprint(config),
        "real_reports": 0,
        "case_count": 18,
        "dataset_counts": dict(Counter(r["dataset"] for r in manifest["records"])),
        "capability_counts": dict(capabilities),
        "failed_count": manifest["failed_count"],
        "partial_count": manifest["partial_count"],
        "schema_valid_packages": 18,
        "resume_cache_hits": resume["cache_hits"],
        "batch_fingerprint": fingerprint(manifest),
        "resume_fingerprint": fingerprint(resume),
        "profiling_fingerprint": fingerprint(manifest["profiling"]),
        "firewall": firewall,
        "package_hashes": {r["case_id"]: r["package_hash"] for r in manifest["records"]},
        "implementation_bindings": {p.relative_to(root).as_posix(): file_sha256(p) for p in paths},
        "fixture_results_fingerprint": file_sha256(
            root / "evaluation_registry/phase19_fixture_results.json"
        ),
    }
    atomic_json(root / "evaluation_registry/phase19_evidence.json", evidence)
    return evidence


def validate(
    root: Path, *, real_local: bool = False, engineering: bool = False, scientific: bool = False
) -> dict[str, Any]:
    """Validate actual artifacts, never equating engineering readiness with scientific readiness."""
    config = read(root / CONFIG)
    evidence = read(root / "evaluation_registry/phase19_evidence.json")
    artifact_schema(root, config, "config")
    artifact_schema(root, evidence, "evidence")
    for filename, definition in (
        ("phase19_batch_manifest.json", "batch"),
        ("phase19_resume_manifest.json", "batch"),
        ("phase19_fixture_results.json", "batch"),
        ("phase19_profiling.json", "profiling"),
        ("phase19_firewall.yaml", "firewall"),
        ("phase19_hypotheses.yaml", "hypotheses"),
        ("research_claims_phase19.yaml", "claims"),
    ):
        artifact_schema(root, read(root / "evaluation_registry" / filename), definition)
    verify_bindings(
        root,
        {
            p: h
            for p, h in config["parent_bindings"].items()
            if real_local or not p.startswith(("data/", "artifacts/"))
        },
    )
    verify_bindings(root, evidence["implementation_bindings"])
    require(evidence["config_fingerprint"] == fingerprint(config), "CONFIG_CHANGED")
    require(evidence["parent_bindings"] == config["parent_bindings"], "PARENT_BINDINGS_CHANGED")
    manifest = read(root / "evaluation_registry/phase19_batch_manifest.json")
    require(fingerprint(manifest) == evidence["batch_fingerprint"], "BATCH_HASH")
    resume_manifest = read(root / "evaluation_registry/phase19_resume_manifest.json")
    require(fingerprint(resume_manifest) == evidence["resume_fingerprint"], "RESUME_HASH")
    require(
        resume_manifest["cache_hits"] == 18
        and {r["case_id"]: r["package_hash"] for r in resume_manifest["records"]}
        == evidence["package_hashes"],
        "RESUME_CONTENT_CHANGED",
    )
    require(
        sorted(r["case_id"] for r in manifest["records"]) == config["case_ids"], "CASE_SET_CHANGED"
    )
    require(
        Counter(r["dataset"] for r in manifest["records"])
        == {"ethereum": 6, "elliptic2": 6, "amlsim": 6},
        "DATASET_COUNTS",
    )
    require(
        all(r["status"] == "PARTIAL_PROVIDER_BLOCKED" for r in manifest["records"]),
        "FALSE_REAL_COMPLETION",
    )
    for row in manifest["records"]:
        require([p["stage"] for p in row["profiles"]] == list(STAGES), "INCOMPLETE_PROFILE")
        for p in row["profiles"]:
            require(
                (p["elapsed_seconds"] is None) == (p["stage"] in ("report", "report_safety")),
                "BLOCKED_LATENCY",
            )
    firewall = read(root / "evaluation_registry/phase19_firewall.yaml")
    require(
        firewall == evidence["firewall"]
        and all(
            v is False or (k == "real_reports_generated" and v == 0) for k, v in firewall.items()
        ),
        "FIREWALL",
    )
    require(
        file_sha256(root / "evaluation_registry/phase19_fixture_results.json")
        == evidence["fixture_results_fingerprint"],
        "FIXTURE_RESULTS_CHANGED",
    )
    fixtures = read(root / "evaluation_registry/phase19_fixture_results.json")
    require(fixtures["failed_count"] == 0 and fixtures["completed_count"] == 3, "FIXTURE_FAILED")
    if real_local:
        bindings = read(root / "knowledge_registry/phase15_cases.json")["payload"][
            "source_bindings"
        ]
        verify_bindings(root, bindings)
        from cetra_aml.integration.sources import RealSources, input_fingerprint

        source = RealSources(root)
        for row in manifest["records"]:
            path = root / LOCAL / row["case_id"] / "package.json"
            package = read(path)
            case = next(c for c in source.cases if c["case_id"] == row["case_id"])
            validate_package(package, input_fingerprint(source, case))
            verify_bindings(root, package["content"]["provenance"]["case_source_bindings"])
            require(
                package["content"]["prediction"] == source.detection(case).record(),
                "PREDICTION_REPLAY_MISMATCH",
            )
            require(
                package["content"]["governance"] == source.governance(case).record(),
                "GOVERNANCE_REPLAY_MISMATCH",
            )
            require(
                package["content"]["explanation"]["value"] == source.explanation(case),
                "EXPLANATION_REPLAY_MISMATCH",
            )
            require(
                package["content"]["query_alignment"]["value"] == source.alignment(case),
                "ALIGNMENT_REPLAY_MISMATCH",
            )
            bundle = source.retrieval(case)
            # JSON converts the dataclass passage tuple to a list.
            require(
                fingerprint(package["content"]["retrieval"]["value"]) == fingerprint(bundle),
                "RETRIEVAL_REPLAY_MISMATCH",
            )
            require(package["content_hash"] == row["package_hash"], "PACKAGE_MANIFEST_MISMATCH")
        events = audit_events(root / LOCAL / "audit.jsonl")
        for event in events:
            artifact_schema(root, event, "audit")
        for checkpoint in (root / LOCAL).glob("*/*.checkpoint.json"):
            value = read(checkpoint)
            artifact_schema(root, value, "checkpoint")
            require(value["output_fingerprint"] == fingerprint(value["result"]), "CHECKPOINT_HASH")
        for run in (manifest, resume_manifest):
            require(
                events[run["audit_event_count"] - 1]["event_hash"] == run["audit_head"],
                "AUDIT_RUN_BINDING",
            )
    if engineering:
        require(
            evidence["schema_valid_packages"] == evidence["resume_cache_hits"] == 18,
            "ENGINEERING_NOT_READY",
        )
    if scientific:
        raise ValueError(
            "SCIENTIFIC_INTEGRATION_PENDING: Phase16 judgments/retriever, Phase17 real reports, Phase18 real evaluation"
        )
    tasks = yaml.safe_load(
        (root / "planning/master_work_breakdown.yaml").read_text(encoding="utf-8")
    )["tasks"]
    require({t["id"]: t["status"] for t in tasks if t["id"] in TASKS} == TASKS, "LEDGER_MISMATCH")
    return {
        "status": "ENGINEERING_READY_PROVISIONAL",
        "real_local": real_local,
        "packages": 18,
        "scientific_status": "SCIENTIFIC_INTEGRATION_PENDING",
    }
