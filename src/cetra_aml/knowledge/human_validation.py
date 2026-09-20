"""Progression-aware Phase 16 validation without changing historical validators."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from cetra_aml.knowledge.human_annotation import package, raw_records, validate_annotations
from cetra_aml.knowledge.human_protocol import (
    GATE,
    MANIFEST,
    PLAN,
    PRIVATE,
    PROTOCOL,
    REG,
    check_seal,
    schema,
)
from cetra_aml.knowledge.provenance import ROOT, file_sha256, read, require
from cetra_aml.knowledge.query_benchmark import parent_checks
from cetra_aml.knowledge.query_execution import RESULT_PATH, verify_freeze
from cetra_aml.knowledge.retrieval_build import corpus


def validate(
    root: Path = ROOT,
    *,
    real_local: bool = False,
    require_annotations: bool = False,
    require_ready: bool = False,
) -> dict[str, Any]:
    """Check all frozen dependencies and return an honest human-gated Stage A state."""
    snapshot = verify_freeze(root)["payload"]
    corpus(root, real_local=real_local)
    plan, protocol, secondary = [
        read(root / p) for p in (PLAN, PROTOCOL, REG + "phase16_secondary_retrieval.json")
    ]
    for value in (plan, protocol, secondary):
        check_seal(value)
    for value, definition in ((plan, "plan"), (protocol, "protocol"), (secondary, "secondary")):
        schema(value, definition, root)
    from cetra_aml.schema_validation import validate_record

    for run in secondary["records"]:
        validate_record(run["result"], "phase14_result")
    require(
        protocol["plan_fingerprint"] == secondary["plan_fingerprint"] == plan["fingerprint"],
        "plan binding mismatch",
    )
    require(
        protocol["secondary_fingerprint"] == secondary["fingerprint"], "secondary binding mismatch"
    )
    for p, h in plan["bindings"].items():
        require(file_sha256(root / p) == h, "frozen input changed: " + p)
    for row in snapshot["parent_checks_before"]:
        if real_local or not row["path"].startswith("data/"):
            require(
                file_sha256(root / row["path"]) == row["sha256"], "Phase14 frozen artifact changed"
            )
    manifest = read(root / MANIFEST)
    schema(manifest, "manifest", root)
    require(
        manifest["protocol_fingerprint"] == protocol["fingerprint"], "manifest protocol mismatch"
    )
    require(
        sum(manifest["counts"].values())
        == manifest["total_items"]
        == len(manifest["candidate_ids"])
        == manifest["per_annotator"],
        "workload mismatch",
    )
    require(
        manifest["counts"]["PRIMARY"] == 734
        and manifest["two_annotator_total"] == 2 * manifest["total_items"],
        "independent workload mismatch",
    )
    runs = read(root / RESULT_PATH)["payload"]["records"] + secondary["records"]
    require(len(secondary["records"]) == 144, "secondary workload mismatch")
    require(
        all(
            snapshot["freeze_timestamp"] < r["executed_at"] < protocol["freeze_timestamp"]
            for r in runs
        ),
        "PHASE16_EVALUATION_FIREWALL_INVALID",
    )
    require(
        all(plan["frozen_at"] < r["executed_at"] for r in secondary["records"]),
        "secondary retrieval predates design",
    )
    ledger = yaml.safe_load(
        (root / "planning/master_work_breakdown.yaml").read_text(encoding="utf-8")
    )["tasks"]
    require(len(ledger) == 200 and len({r["id"] for r in ledger}) == 200, "ledger IDs")
    statuses = {r["id"]: r["status"] for r in ledger if "P103" <= r["id"] <= "P108"}
    require(all(v == "planned" for v in statuses.values()), "Stage A cannot promote tasks")
    counts = {}
    if real_local:
        parent_checks(root)
        _, items = package(root)
        mapping = read(root / PRIVATE / "evaluator_mapping.json")
        pairs = {(m["query_id"], m["chunk_id"]) for m in mapping}
        require(len(pairs) == len(items), "duplicate private query-chunk pair")
        primary_pairs = {(m["query_id"], m["chunk_id"]) for m in mapping if m["pool"] == "PRIMARY"}
        original = read(root / REG / "phase16_candidate_pool_manifest.json")["payload"]["records"]
        require(
            primary_pairs
            == {(r["query_id"], r["local_evidence_reference"]["chunk_id"]) for r in original},
            "primary pool changed",
        )
        for index, run in enumerate(runs):
            if run["route"] != "REGULATION_TYPOLOGY":
                continue
            depth = 10 if index < 228 and run["query_id"] in plan["depth_subset"] else 5
            require(
                all(
                    (run["query_id"], h["chunk_id"]) in pairs for h in run["result"]["hits"][:depth]
                ),
                "pool lineage missing required result",
            )
        require(
            all(
                m["query_snapshot_fingerprint"] == snapshot["fingerprint"]
                and m["retrieval_snapshot_fingerprint"] == snapshot["parent_fingerprint"]
                for m in mapping
            ),
            "item parent binding mismatch",
        )
        counts = {a: len(raw_records(a, items, protocol, root)) for a in ("ANN_A", "ANN_B")}
    if require_annotations or require_ready:
        validate_annotations(root)
    require(not require_ready, "PHASE16_SCIENTIFIC_COMPLETION_REVIEW_REQUIRED")
    return {
        "status": GATE,
        "stage": "ANNOTATION_REQUIRED",
        "protocol_fingerprint": protocol["fingerprint"],
        "counts": manifest["counts"],
        "total_items": manifest["total_items"],
        "annotations_observed": counts if real_local else "NOT_INSPECTED_OFFLINE",
        "P103_P108": statuses,
        "legacy": "LEGACY_PROGRESSION_GUARD_EXPECTED_FAILURE; historical Phase13/14 semantics preserved",
    }
