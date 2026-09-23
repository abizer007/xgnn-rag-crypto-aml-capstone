"""Offline validation of Phase 12 contracts and honest acquisition state."""

from __future__ import annotations

import argparse
import ast
from pathlib import Path

import jsonschema
import yaml

from cetra_aml.knowledge.provenance import (
    ROOT,
    SCHEMA,
    file_sha256,
    fingerprint,
    local_path,
    read,
    require,
    validate_schema,
    validate_sources,
)


def validate(root: Path = ROOT, *, real_local: bool = False, require_ready: bool = False) -> None:
    """Validate tracked evidence; optionally check local raw bytes or require readiness."""
    schema = read(root / SCHEMA)
    jsonschema.Draft202012Validator.check_schema(schema)
    registry = read(root / "knowledge_registry/phase12_sources.json")
    snapshot = read(root / "knowledge_registry/phase12_snapshot.json")
    taxonomy = read(root / "knowledge_registry/phase12_taxonomy.json")
    compatibility = read(root / "knowledge_registry/phase12_case_compatibility.json")
    evidence = read(root / "evaluation_registry/phase12_corpus_evidence.json")
    coverage = read(root / "knowledge_registry/phase12_coverage.json")
    for value, definition in [
        (registry, "registry"),
        (snapshot, "snapshot"),
        (taxonomy, "taxonomy"),
        (compatibility, "compatibility"),
        (evidence, "evidence"),
        (coverage, "coverage"),
    ]:
        validate_schema(value, definition, root)
    validate_sources(registry["sources"], root)
    require(
        snapshot["fingerprint"]
        == fingerprint({k: v for k, v in snapshot.items() if k != "fingerprint"}),
        "snapshot fingerprint mismatch",
    )
    require(
        evidence["snapshot_fingerprint"] == snapshot["fingerprint"], "evidence snapshot mismatch"
    )
    for field, path in [
        ("registry_sha256", "knowledge_registry/phase12_sources.json"),
        ("candidate_sha256", "knowledge_registry/phase12_candidates.json"),
        ("taxonomy_sha256", "knowledge_registry/phase12_taxonomy.json"),
        ("compatibility_sha256", "knowledge_registry/phase12_case_compatibility.json"),
        ("acquisition_events_sha256", "evaluation_registry/phase12_acquisition_events.json"),
    ]:
        require(snapshot[field] == file_sha256(root / path), "frozen artifact changed: " + path)
    for path, checksum in evidence["artifacts"].items():
        historical = (
            "knowledge_registry/history/phase12_v1_validator.py.txt"
            if path == "scripts/validate_phase12.py"
            else "knowledge_registry/history/phase12_dataset_roles.yaml"
            if path == "data_registry/dataset_roles.yaml"
            else "knowledge_registry/history/phase12_data_local.py.txt"
            if path == "src/cetra_aml/data/local.py"
            else path
        )
        require(file_sha256(root / historical) == checksum, "evidence artifact changed: " + path)
    sources = registry["sources"]
    acquired = [s for s in sources if s["acquisition_status"] == "ACQUIRED"]
    require(snapshot["source_ids"] == [s["source_id"] for s in sources], "snapshot IDs mismatch")
    require(
        snapshot["source_checksums"] == {s["source_id"]: s["raw_sha256"] for s in acquired},
        "snapshot checksums mismatch",
    )
    require(
        all(
            s["snapshot_id"] == snapshot["snapshot_id"]
            and s["snapshot_date"] == snapshot["snapshot_date"]
            for s in sources
        ),
        "cross-snapshot source",
    )
    require(sum(not s["dynamic_source"] for s in sources) <= 25, "narrative source budget exceeded")
    require(sum(s["dynamic_source"] for s in sources) == 2, "structured resource count mismatch")
    for topic, entry in taxonomy["topics"].items():
        expected = [s["source_id"] for s in sources if topic in s["topic_tags"]]
        accepted = [s["source_id"] for s in acquired if topic in s["topic_tags"]]
        require(entry["candidate_source_ids"] == expected, "taxonomy mismatch")
        require(
            coverage["topics"][topic]
            == {
                "candidate_source_ids": expected,
                "acquired_source_ids": accepted,
                "status": "ACQUIRED_SOURCE_COVERAGE" if accepted else "ACQUISITION_GAP",
            },
            "unsupported coverage",
        )
    require(set(coverage["topics"]) == set(taxonomy["topics"]), "coverage taxonomy mismatch")
    for source in sources:
        require(set(source["topic_tags"]) <= set(taxonomy["topics"]), "uncontrolled topic")
        if real_local and source["raw_sha256"] != "UNKNOWN":
            path = local_path(root, source["raw_path"])
            require(
                path.is_file() and file_sha256(path) == source["raw_sha256"],
                "local raw checksum mismatch: " + source["source_id"],
            )
            require(path.stat().st_size == source["content_length"], "local raw length mismatch")
    case_schema = read(root / compatibility["case_schema"])
    for field in compatibility["future_context_fields"] + compatibility["frozen_fields"]:
        require(field in case_schema["properties"], "case compatibility field absent")
    require(
        set(compatibility["supported_review_reasons"])
        == set(case_schema["properties"]["reasons"]["items"]["enum"]),
        "review reasons changed",
    )
    for path, checksum in compatibility["phase11_files"].items():
        require(file_sha256(root / path) == checksum, "Phase 11 changed: " + path)
    tasks = yaml.safe_load((root / "planning/master_work_breakdown.yaml").read_text())["tasks"]
    require(
        [t["id"] for t in tasks if t["phase"] == 12] == snapshot["phase12_tasks"],
        "Phase 12 boundary changed",
    )
    require(
        [t["id"] for t in tasks if t["phase"] == 13] == snapshot["phase13_tasks"],
        "Phase 13 boundary changed",
    )
    phase13 = root / "evaluation_registry/phase13_evidence.json"
    if phase13.exists():
        require(
            {t["id"]: t["status"] for t in tasks if t["phase"] == 13}
            == read(phase13)["task_statuses"],
            "Phase 13 ledger lacks matching evidence",
        )
    else:
        require(
            all(t["status"] == "planned" for t in tasks if t["phase"] == 13),
            "Phase 13 executed without evidence",
        )
    require(
        {t["id"]: t["status"] for t in tasks if t["phase"] == 12}
        == (
            read(root / "evaluation_registry/phase12_recovery_evidence.json")["task_statuses"]
            if (root / "knowledge_registry/phase12_v2_snapshot.json").exists()
            else evidence["task_statuses"]
        ),
        "task evidence mismatch",
    )
    require(next(t for t in tasks if t["id"] == "P066")["status"] == "partial", "P066 changed")
    # Closed import boundary: these modules cannot transitively load model/data/RAG clients.
    allowed = {
        "__future__",
        "argparse",
        "ast",
        "collections",
        "concurrent",
        "datetime",
        "hashlib",
        "html",
        "io",
        "json",
        "jsonschema",
        "pathlib",
        "platform",
        "pypdf",
        "re",
        "subprocess",
        "sys",
        "time",
        "typing",
        "urllib",
        "xml",
        "yaml",
        "validate_phase12",
    }
    for relative in [
        "src/cetra_aml/knowledge/acquisition.py",
        "src/cetra_aml/knowledge/provenance.py",
        "scripts/build_phase12_corpus.py",
    ]:
        for node in ast.walk(ast.parse((root / relative).read_text(encoding="utf-8-sig"))):
            imports = (
                [n.name for n in node.names]
                if isinstance(node, ast.Import)
                else ([node.module or ""] if isinstance(node, ast.ImportFrom) else [])
            )
            for name in imports:
                require(
                    name.split(".")[0] in allowed or name.startswith("cetra_aml.knowledge."),
                    "forbidden phase dependency: " + name,
                )
    events = read(root / "evaluation_registry/phase12_acquisition_events.json")
    require(
        all(
            events[k] == 0
            for k in [
                "llm_calls",
                "embedding_calls",
                "gpu_runs",
                "predictive_model_runs",
                "raw_large_data_rebuilds",
            ]
        ),
        "forbidden compute",
    )
    correction = read(root / "evaluation_registry/phase12_environment_correction.json")
    validate_schema(correction, "environment_correction", root)
    require(
        correction["original_sha256"] == file_sha256(root / correction["original_artifact"]),
        "environment correction lineage mismatch",
    )
    require(
        correction["original_value"] == events["environment"],
        "environment correction original mismatch",
    )
    experiments = read(root / "evaluation_registry/phase12_experiment_records.json")
    for record in experiments["records"]:
        require(
            record["software_environment"] == correction["corrected_value"],
            "incorrect runtime metadata",
        )
        jsonschema.validate(
            record, read(root / "src/cetra_aml/schemas/experiment_result.schema.json")
        )
    require(len(experiments["records"]) == len(events["events"]), "acquisition run records missing")
    quality = evidence["quality"]
    require(quality["acquired_sources"] == len(acquired), "acquired count inflated")
    require(
        quality["canonical_grounding_documents"] == 0
        and quality["documents_with_anchors"] == 0
        and quality["anchor_count"] == 0,
        "Phase 13 work claimed",
    )
    require(
        quality["failed_acquisitions"]
        == sum(s["acquisition_status"] == "ACQUISITION_BLOCKED" for s in sources),
        "failure count mismatch",
    )
    require(
        quality["quarantined_sources"]
        == sum(s["acquisition_status"] == "QUARANTINED_SOURCE" for s in sources),
        "quarantine count mismatch",
    )
    require(not snapshot["grounding_ready"], "unanchored grounding readiness")
    if require_ready:
        require(
            False,
            "KB-PATH-4: critical official downloads blocked; parsing and anchors also deferred to P079/P082",
        )
    print(
        "Phase 12 validation PASS ("
        + ("real-local hashes" if real_local else "tracked contracts/offline")
        + "); historical v1 KB-PATH-4; v2 recovery and derived corpus readiness are checked separately."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--real-local", action="store_true")
    parser.add_argument("--require-ready", action="store_true")
    args = parser.parse_args()
    from cetra_aml.knowledge.recovery import SNAPSHOT, validate_recovery

    recovered = (ROOT / SNAPSHOT).exists()
    validate(real_local=args.real_local, require_ready=args.require_ready and not recovered)
    if recovered:
        validate_recovery(real_local=args.real_local, require_ready=args.require_ready)
