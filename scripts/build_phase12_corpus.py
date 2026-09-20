"""Acquire the curated Phase 12 sources or freeze a reviewed acquisition snapshot."""

from __future__ import annotations

import argparse
import json
import platform
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from typing import Any

from cetra_aml.knowledge.acquisition import acquire
from cetra_aml.knowledge.provenance import (
    ROOT,
    file_sha256,
    fingerprint,
    freeze_json,
    read,
    require,
    validate_schema,
    validate_sources,
)

CANDIDATES = "knowledge_registry/phase12_candidates.json"
SNAPSHOT = "knowledge_registry/phase12_snapshot.json"


def acquire_one(source: dict[str, Any]) -> dict[str, Any]:
    """Persist one attempt receipt, including explicit network or integrity failure."""
    start = time.perf_counter()
    now = datetime.now(UTC).isoformat()
    event: dict[str, Any] = {
        "source_id": source["source_id"],
        "started_at": now,
        "url": source["official_url"],
    }
    try:
        result, mode = acquire(source, allow_network=True)
        event.update(outcome=mode, source=result)
    except Exception as exc:
        result = dict(source)
        result.update(
            acquisition_status="QUARANTINED_SOURCE"
            if isinstance(exc, ValueError)
            else "ACQUISITION_BLOCKED",
            acquisition_error=f"{type(exc).__name__}: {exc}",
        )
        event.update(outcome=result["acquisition_status"], source=result)
    event["finished_at"] = datetime.now(UTC).isoformat()
    event["elapsed_seconds"] = time.perf_counter() - start
    path = (
        ROOT
        / "data/knowledge"
        / source["snapshot_id"]
        / "attempts"
        / (source["source_id"] + "-" + now.replace(":", "-") + ".json")
    )
    freeze_json(path, event)
    print(
        json.dumps({k: event[k] for k in ("source_id", "outcome", "elapsed_seconds")}), flush=True
    )
    return event


def main() -> None:
    """No arguments perform offline validation; network requires --acquire."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--acquire", action="store_true")
    parser.add_argument("--freeze", action="store_true")
    args = parser.parse_args()
    candidates = read(ROOT / CANDIDATES)
    validate_schema(candidates, "registry")
    validate_sources(candidates["sources"])
    if (ROOT / SNAPSHOT).exists():
        from validate_phase12 import validate

        validate(real_local=True)
        print("Frozen snapshot verified; no network request or mutation.")
        return
    if args.acquire:
        with ThreadPoolExecutor(max_workers=3) as pool:
            list(pool.map(acquire_one, candidates["sources"]))
    if args.freeze:
        attempts = sorted(
            (ROOT / "data/knowledge" / candidates["snapshot_id"] / "attempts").glob("*.json")
        )
        events = [read(p) for p in attempts]
        sources = []
        for source in candidates["sources"]:
            history = sorted(
                [e for e in events if e["source_id"] == source["source_id"]],
                key=lambda e: e["started_at"],
            )
            require(bool(history), "every candidate needs an acquisition attempt")
            sources.append(history[-1]["source"])
        seen_hashes: set[str] = set()
        seen_identities: set[tuple[str, str, str]] = set()
        for source in sources:
            if source["acquisition_status"] != "ACQUIRED":
                continue
            key = (
                source["authority"],
                source["canonical_title"].casefold(),
                source["document_version"],
            )
            if source["raw_sha256"] in seen_hashes or key in seen_identities:
                source["acquisition_status"] = "DUPLICATE"
            seen_hashes.add(source["raw_sha256"])
            seen_identities.add(key)
        validate_sources(sources)
        registry = dict(candidates, sources=sources)
        freeze_json(ROOT / "knowledge_registry/phase12_sources.json", registry)
        events_record = {
            "schema_version": "1.0.0",
            "events": events,
            "commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
            "working_tree_dirty": True,
            "configuration_sha256": file_sha256(ROOT / CANDIDATES),
            "dataset_id": "NOT_APPLICABLE_SOURCE_CORPUS",
            "split_id": "NOT_APPLICABLE",
            "seed": "NOT_APPLICABLE_DETERMINISTIC_IO",
            "hardware": "CPU_ONLY",
            "environment": f"Python {platform.python_version()}; pypdf 6.10.0; standard library HTTP",
            "resource_peaks": "NOT_MEASURED",
            "predictive_model_runs": 0,
            "llm_calls": 0,
            "embedding_calls": 0,
            "gpu_runs": 0,
            "raw_large_data_rebuilds": 0,
        }
        freeze_json(ROOT / "evaluation_registry/phase12_acquisition_events.json", events_record)
        snapshot = {
            "schema_version": "1.0.0",
            "snapshot_id": candidates["snapshot_id"],
            "snapshot_date": candidates["snapshot_date"],
            "registry_sha256": file_sha256(ROOT / "knowledge_registry/phase12_sources.json"),
            "candidate_sha256": file_sha256(ROOT / CANDIDATES),
            "taxonomy_sha256": file_sha256(ROOT / "knowledge_registry/phase12_taxonomy.json"),
            "compatibility_sha256": file_sha256(
                ROOT / "knowledge_registry/phase12_case_compatibility.json"
            ),
            "acquisition_events_sha256": file_sha256(
                ROOT / "evaluation_registry/phase12_acquisition_events.json"
            ),
            "source_ids": [s["source_id"] for s in sources],
            "source_checksums": {
                s["source_id"]: s["raw_sha256"]
                for s in sources
                if s["acquisition_status"] == "ACQUIRED"
            },
            "phase12_tasks": [f"P{i:03}" for i in range(69, 79)],
            "phase13_tasks": [f"P{i:03}" for i in range(79, 84)],
            "parsing_executed": False,
            "grounding_ready": False,
        }
        snapshot["fingerprint"] = fingerprint(snapshot)
        validate_schema(snapshot, "snapshot")
        freeze_json(ROOT / SNAPSHOT, snapshot)
        print("Frozen", snapshot["fingerprint"])
    elif not args.acquire:
        print("Candidate schema and source policy valid; no network requested.")


if __name__ == "__main__":
    main()
