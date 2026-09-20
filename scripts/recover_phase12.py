"""Freeze Phase 12R from verified local inputs and cached official API responses only."""

from __future__ import annotations

import argparse
import copy
import platform
import subprocess
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from cetra_aml.knowledge.provenance import (
    ROOT,
    file_sha256,
    fingerprint,
    freeze_json,
    read,
    require,
)
from cetra_aml.knowledge.recovery import (
    EVIDENCE,
    REGISTRY,
    SNAPSHOT,
    V1,
    V1_FINGERPRINT,
    V2,
    inspect_manual_inputs,
    match_doj,
    schema_validate,
    validate_recovery,
)

AUDIT = "evaluation_registry/phase12_recovery_audit.json"
COVERAGE = "knowledge_registry/phase12_v2_coverage.json"
RUNS = "evaluation_registry/phase12_recovery_experiment_records.json"
RIGHTS = (
    "Scoped local research only: official public publication and user-acquired local copy. "
    "FATF current written-content terms permit attributed use subject to exceptions; PDF "
    "imprints say all rights reserved. Conflict retained, no blanket redistribution grant. "
    "Raw and future normalized text stay ignored; third-party material requires review."
)
REASONS = {
    "P069": "Predeclared primary-only source selection and bounded 18-source inventory retained.",
    "P070": "All four required FATF versions verified from native cover and citing reference; historical 2021 companion preserved.",
    "P071": "OFAC guidance, FAQs and two dated structured lists reused with unchanged checksums.",
    "P072": "Six FinCEN official sources reused with unchanged identity and provenance.",
    "P073": "Four DOJ records acquired: one reused, three exact official API identities recovered; procedural status retained.",
    "P074": "Controlled 23-topic taxonomy retained; coverage recomputed from accepted source content and bounded FATF probes.",
    "P075": "Official threat-pattern evidence retained, including FinCEN trend analysis; no model-derived source selection.",
    "P076": "Historical Force/Silk Road sentencing record recovered by exact title, date, URL and UUID.",
    "P077": "Local research processing and provenance reviewed separately from unresolved redistribution; both Git permissions false.",
    "P078": "Immutable v2 membership and checksums frozen with supersession link; v1 evidence and quarantine preserved.",
}


def build(root: Path = ROOT) -> None:
    """Ingest once; subsequent invocations validate frozen artifacts without network access."""
    if (root / SNAPSHOT).exists():
        validate_recovery(root, real_local=True, require_ready=True)
        return
    started = datetime.now(UTC)
    clock = time.perf_counter()
    manual = inspect_manual_inputs(list((root / "data/knowledge/manual_inbox").glob("*.pdf")))
    duration = time.perf_counter() - clock
    for item in manual:
        item["manual_input_path"] = Path(item["manual_input_path"]).relative_to(root).as_posix()
    unique = {m["source_id"]: m for m in manual if m["input_status"] == "VALIDATED_MANUAL_INPUT"}
    require(len(unique) == 4, "four unique FATF identities required")
    old_registry = read(root / "knowledge_registry/phase12_sources.json")
    sources = copy.deepcopy(old_registry["sources"])
    replacements = []
    api_dir = root / "data/knowledge" / V2 / "api"
    attempts = []
    for receipt_path in sorted(api_dir.glob("*.receipt.json")):
        receipt = read(receipt_path)
        raw = receipt_path.with_name(receipt_path.name.replace(".receipt.json", ".json"))
        require(file_sha256(raw) == receipt["raw_sha256"], "API receipt checksum mismatch")
        attempts.append(
            dict(
                receipt,
                raw_path=raw.relative_to(root).as_posix(),
                result_count=len(read(raw)["results"]),
            )
        )
    require(len(attempts) == 4, "expected four preserved API attempts")
    for source in sources:
        sid = source["source_id"]
        source.update(schema_version="1.1.0", snapshot_id=V2, snapshot_date="2026-09-06")
        recovery: dict[str, Any] = {
            "method": "REUSE_V1_BY_CHECKSUM",
            "ingested_at": started.isoformat(),
            "manual_acquisition": False,
            "manual_input_path": "NOT_APPLICABLE",
            "browser_retrieved_at": "UNKNOWN",
            "official_landing_page": source["currentness_evidence_url"],
            "origin_snapshot": V1,
            "lawful_local_processing_status": "PERMITTED_LOCAL_RESEARCH_ONLY",
            "local_processing_basis": RIGHTS,
            "identity": {},
            "api_url": "NOT_APPLICABLE",
            "api_uuid": "NOT_APPLICABLE",
        }
        if sid in unique:
            item = unique[sid]
            destination = root / "data/knowledge" / V2 / (sid + ".raw")
            payload = (root / item["manual_input_path"]).read_bytes()
            if destination.exists():
                require(file_sha256(destination) == item["raw_sha256"], "manual cache conflict")
            else:
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(payload)
            source.update(
                raw_path=destination.relative_to(root).as_posix(),
                raw_sha256=item["raw_sha256"],
                content_length=item["content_length"],
                acquisition_status="ACQUIRED",
                identity_check="PASSED",
                acquisition_error="NONE",
                integrity_facts={
                    "parser": "pypdf bounded native identity probe",
                    "page_count": item["page_count"],
                },
                topic_tags=[t for t in source["topic_tags"] if t in item["topic_pages"]],
                terms_review_note=RIGHTS,
            )
            recovery.update(
                method="MANUAL_OFFICIAL_BROWSER_DOWNLOAD",
                manual_acquisition=True,
                manual_input_path=item["manual_input_path"],
                identity=item,
            )
        elif source["acquisition_status"] != "ACQUIRED":
            name = sid + ("-bounded-query" if sid == "DOJ_AUDIA6_2026" else "")
            raw = api_dir / (name + ".json")
            receipt = read(api_dir / (name + ".receipt.json"))
            identity = match_doj(raw.read_bytes(), source)
            replacements.append(
                {
                    "source_id": sid,
                    "old_raw_path": source["raw_path"],
                    "old_sha256": source["raw_sha256"],
                    "old_state": "QUARANTINED_SOURCE",
                    "reason": "BOT_VERIFICATION_HTML",
                    "new_raw_path": raw.relative_to(root).as_posix(),
                    "new_sha256": receipt["raw_sha256"],
                    "api_uuid": identity["uuid"],
                }
            )
            source.update(
                raw_path=raw.relative_to(root).as_posix(),
                raw_sha256=receipt["raw_sha256"],
                content_length=receipt["bytes"],
                acquisition_status="ACQUIRED",
                identity_check="PASSED",
                acquisition_error="NONE",
                mime_type="application/json",
                final_url=receipt["final_url"],
                retrieved_at=receipt["retrieved_at"],
                integrity_facts={"parser": "DOJ News API exact record selector"},
            )
            recovery.update(
                method="OFFICIAL_DOJ_NEWS_API",
                identity=identity,
                api_url=receipt["official_api_url"],
                api_uuid=identity["uuid"],
            )
        source["recovery"] = recovery
    registry = dict(
        old_registry,
        schema_version="1.1.0",
        snapshot_id=V2,
        snapshot_date="2026-09-06",
        sources=sources,
    )
    schema_validate(registry, "registry", root)
    freeze_json(root / REGISTRY, registry)
    coverage = {
        "schema_version": "1.1.0",
        "snapshot_id": V2,
        "topics": {
            t: [s["source_id"] for s in sources if t in s["topic_tags"]]
            for t in read(root / "knowledge_registry/phase12_taxonomy.json")["topics"]
        },
        "scope": "Source content coverage only; no normalized corpus, anchors or retrieval evaluation.",
    }
    freeze_json(root / COVERAGE, coverage)
    audit = {
        "schema_version": "1.1.0",
        "snapshot_id": V2,
        "manual_inputs": manual,
        "duplicates": sum(m["input_status"] == "DUPLICATE_IDENTICAL_MANUAL_INPUT" for m in manual),
        "api_attempts": attempts,
        "quarantine_replacements": replacements,
        "rights_review": RIGHTS,
        "api_selection_note": "Full AudiA6 title query returned zero; one bounded query returned two records. Only exact title/date/URL/UUID admitted; unrelated result remains solely transport envelope.",
        "manual_time_note": "Ingestion time observed; exact earlier browser download time UNKNOWN.",
    }
    schema_validate(audit, "audit", root)
    freeze_json(root / AUDIT, audit)
    template = read(root / "evaluation_registry/phase12_experiment_records.json")["records"][0]
    records = []
    for i, event in enumerate(
        [
            *attempts,
            {
                "raw_sha256": fingerprint(manual),
                "raw_path": AUDIT,
                "retrieved_at": started.isoformat(),
                "elapsed_seconds": duration,
                "result_count": len(unique),
            },
        ]
    ):
        record = copy.deepcopy(template)
        end = datetime.fromisoformat(event["retrieved_at"])
        elapsed = event["elapsed_seconds"]
        record.update(
            experiment_id=f"phase12r-acquisition-{i + 1:03}",
            changed_variable=event["raw_path"],
            git_commit=subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=root, text=True
            ).strip(),
            configuration_checksum=fingerprint(
                {"snapshot": V2, "scope": "LOCAL_AND_CACHED_API_ONLY"}
            ),
            dataset_checksum=event["raw_sha256"],
            start_time=end.isoformat() if i < 4 else started.isoformat(),
            end_time=(end + timedelta(seconds=elapsed)).isoformat()
            if i < 4
            else (started + timedelta(seconds=elapsed)).isoformat(),
            elapsed_time=elapsed,
            software_environment=f"Python {platform.python_version()}; pypdf 6.10.0; CPU local recovery",
            failure_status="FAILED" if event["result_count"] == 0 else "SUCCEEDED",
            metrics={
                "result_count": event["result_count"],
                "seed_used": False,
                "measurement_scope": "HTTP request receipt"
                if i < 4
                else "Four manual native identity probes; aggregate",
            },
            artifacts={"raw_path": event["raw_path"], "audit": AUDIT},
        )
        records.append(record)
    freeze_json(root / RUNS, {"schema_version": "1.0.0", "records": records})
    preserved = {}
    for folder in ("knowledge_registry", "evaluation_registry"):
        for path in (root / folder).glob("phase12_*.json"):
            relative = path.relative_to(root).as_posix()
            if "_v2_" not in path.name and "_recovery_" not in path.name:
                preserved[relative] = file_sha256(path)
    for relative in (
        "docs/phase_12_report.md",
        "docs/phase_12_verification.md",
        "docs/knowledge_corpus_contract.md",
        "knowledge_registry/history/phase12_v1_validator.py.txt",
    ):
        preserved[relative] = file_sha256(root / relative)
    snapshot = {
        "schema_version": "1.1.0",
        "snapshot_id": V2,
        "snapshot_date": "2026-09-06",
        "supersedes_snapshot_id": V1,
        "supersedes_fingerprint": V1_FINGERPRINT,
        "reason": "MANUAL_OFFICIAL_FATF_RECOVERY_AND_DOJ_API_RECOVERY",
        "registry_sha256": file_sha256(root / REGISTRY),
        "audit_sha256": file_sha256(root / AUDIT),
        "coverage_sha256": file_sha256(root / COVERAGE),
        "experiment_records_sha256": file_sha256(root / RUNS),
        "preserved_v1_artifacts": preserved,
        "source_checksums": {s["source_id"]: s["raw_sha256"] for s in sources},
        "source_foundation_ready": True,
        "grounding_ready": False,
    }
    snapshot["fingerprint"] = fingerprint(snapshot)
    schema_validate(snapshot, "snapshot", root)
    freeze_json(root / SNAPSHOT, snapshot)
    evidence = {
        "schema_version": "1.1.0",
        "snapshot_id": V2,
        "snapshot_fingerprint": snapshot["fingerprint"],
        "recovery_path": "KB-RECOVERY-PATH-1",
        "status": "SOURCE_FOUNDATION_READY",
        "task_statuses": {p: "complete" for p in REASONS},
        "task_reasons": REASONS,
        "compute": {
            k: 0
            for k in [
                "llm_calls",
                "embeddings",
                "gpu_runs",
                "predictive_models",
                "fatf_downloads",
                "valid_v1_redownloads",
            ]
        },
        "network": {"doj_api_requests": len(attempts), "new_fatf_requests": 0},
        "quality": {
            "acquired": 18,
            "reused": 11,
            "manual_recovered": 4,
            "api_recovered": 3,
            "blocked": 0,
            "quarantined_active": 0,
            "quarantined_historical": 3,
            "structured": 2,
            "normalized_documents": 0,
            "real_anchors": 0,
        },
        "artifacts": {
            p: file_sha256(root / p)
            for p in [
                "src/cetra_aml/knowledge/recovery.py",
                "src/cetra_aml/schemas/phase12_recovery.schema.json",
                "scripts/recover_phase12.py",
                "scripts/validate_phase12.py",
                "tests/test_phase12_recovery.py",
                "docs/knowledge_recovery_contract.md",
            ]
        },
    }
    schema_validate(evidence, "evidence", root)
    freeze_json(root / EVIDENCE, evidence)
    print("Frozen " + V2 + " " + snapshot["fingerprint"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    if args.validate_only:
        validate_recovery(real_local=True, require_ready=True)
    else:
        build()
