"""Bounded saved-artifact Phase19 integration; real model calls are never made."""

from __future__ import annotations

import argparse
import json
import time

from cetra_aml.integration.batch import run_batch
from cetra_aml.integration.contracts import CONFIG, LOCAL
from cetra_aml.integration.fixtures import FixtureSources
from cetra_aml.integration.reporting import publish
from cetra_aml.integration.sources import RealSources
from cetra_aml.integration.storage import atomic_json, verify_bindings
from cetra_aml.knowledge.provenance import ROOT, read, require


def main() -> None:
    """Expose one orchestration CLI with audit, fixture, single case and batch modes."""
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    for name in ("audit", "fixture", "batch", "report"):
        mode.add_argument("--" + name, action="store_true")
    mode.add_argument("--case")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--profile", action="store_true", help="Profiles are always retained")
    args = parser.parse_args()
    if args.audit:
        config = read(ROOT / CONFIG)
        verify_bindings(ROOT, config["parent_bindings"])
        verify_bindings(
            ROOT, read(ROOT / "knowledge_registry/phase15_cases.json")["payload"]["source_bindings"]
        )
        print(json.dumps({"status": "PARENTS_VERIFIED", "case_count": len(config["case_ids"])}))
        return
    if args.report:
        runs = [read(p) for p in (ROOT / LOCAL / "runs").glob("*.json")]
        original = [
            r
            for r in runs
            if len(r["records"]) == 18 and r["cache_hits"] == 0 and r["failed_count"] == 0
        ]
        cached = [r for r in runs if len(r["records"]) == 18 and r["cache_hits"] == 18]
        require(bool(original) and bool(cached), "BATCH_AND_RESUME_REQUIRED")
        print(json.dumps(publish(ROOT, original[-1], cached[-1]), indent=2))
        return
    wall = time.perf_counter()
    source = FixtureSources(provider_ready=True) if args.fixture else RealSources(ROOT)
    initialization = time.perf_counter() - wall
    output = ROOT / ("data/investigations/phase19-fixture-v2" if args.fixture else LOCAL)
    manifest = run_batch(source, ROOT, output, case_id=args.case, resume=args.resume)
    manifest["source_initialization_seconds"] = initialization
    if args.fixture:
        atomic_json(ROOT / "evaluation_registry/phase19_fixture_results.json", manifest)
    print(
        json.dumps(
            {
                k: manifest[k]
                for k in (
                    "run_id",
                    "completed_count",
                    "partial_count",
                    "failed_count",
                    "cache_hits",
                )
            }
        )
    )
    if manifest["failed_count"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
