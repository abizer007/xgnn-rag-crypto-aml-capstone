"""Offline and local integrity validation for the capability-aware query benchmark."""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

from cetra_aml.knowledge.provenance import ROOT, file_sha256, fingerprint, read, require
from cetra_aml.knowledge.query_benchmark import (
    CAPABILITIES,
    FAMILIES,
    ROUTES,
    load,
    parent_checks,
    render,
    route_ids,
)
from cetra_aml.knowledge.query_execution import (
    QUERY_PATHS,
    RESULT_PATH,
    cache_key,
    groups,
    verify_freeze,
)
from cetra_aml.schema_validation import validate_record


def validate(
    root: Path = ROOT, *, real_local: bool = False, require_ready: bool = False
) -> dict[str, Any]:
    """Verify regenerated text, applicability, route lineage, blinding and exact pooling."""
    validate_record(read(root / "evaluation_registry/phase15_preflight.json"), "phase15_preflight")
    snapshot = verify_freeze(root)["payload"]
    checks = parent_checks(root, real_local=real_local)
    for path in [
        *QUERY_PATHS,
        "knowledge_registry/phase15_query_snapshot.json",
        "evaluation_registry/phase15_query_firewall.yaml",
        "evaluation_registry/phase15_scope_resolution.json",
    ]:
        validate_record(read(root / path), "phase15_artifact")
    cases_record = read(root / QUERY_PATHS[0])["payload"]
    require(
        cases_record["ground_truth_label_used_for_selection"] is False
        and cases_record["future_relevance_used_for_selection"] is False,
        "selection leakage",
    )
    if real_local:
        for path, checksum in cases_record["source_bindings"].items():
            require(file_sha256(root / path) == checksum, "case source changed")
        from cetra_aml.knowledge.query_benchmark import build_cases

        replay, _ = build_cases(root)
        require(replay == cases_record["records"], "case selection replay differs")
    cases = {c["case_id"]: c for c in cases_record["records"]}
    require(
        len(cases) == 18
        and Counter(c["dataset"] for c in cases.values())
        == {"ethereum": 6, "elliptic2": 6, "amlsim": 6},
        "case population mismatch",
    )
    capabilities = read(root / QUERY_PATHS[3])["payload"]
    for dataset, states in CAPABILITIES.items():
        require(list(capabilities[dataset].values()) == states, "capability mismatch")
    require(
        read(root / QUERY_PATHS[2])["payload"]["source_ids"] == ROUTES, "route membership mismatch"
    )
    queries = read(root / QUERY_PATHS[1])["payload"]
    expected = {(c["case_id"], family) for c in cases.values() for family in FAMILIES[c["dataset"]]}
    require(
        len(queries) == len(expected) == 48
        and {(q["case_id"], q["family"]) for q in queries} == expected,
        "query family coverage",
    )
    forbidden = (
        "source_label",
        "outcome_cohort",
        "false_positive",
        "false_negative",
        "retrieved_passage",
        "relevance_label",
        "0x",
    )
    for q in queries:
        text, structured = render(cases[q["case_id"]], q["family"])
        require(
            q["text"] == text
            and q["structured"] == structured
            and q["text_hash"] == fingerprint(text),
            "serializer replay mismatch",
        )
        require(not any(token in text.lower() for token in forbidden), "query leakage")
        require(q["case_id"] not in text, "private identifier in query")
        require(
            cases[q["case_id"]]["graph_explanation"]["status"] == "UNAVAILABLE_EVIDENCE_GATED",
            "unsupported graph evidence",
        )
    firewall = read(root / "evaluation_registry/phase15_query_firewall.yaml")["payload"]
    require(
        firewall["query_snapshot_frozen"] is True
        and all(v is False for k, v in firewall.items() if k != "query_snapshot_frozen"),
        "query firewall violation",
    )
    scope = read(root / "evaluation_registry/phase15_scope_resolution.json")["payload"]
    require(
        scope["new_predictive_inference"] == 0 and scope["phase6_substitution"] is False,
        "AMLSim restoration prohibited",
    )
    if not (root / RESULT_PATH).exists():
        require(not require_ready, "retrieval not executed")
        return {"status": "FROZEN_NOT_EXECUTED", "queries": 48}
    data = read(root / RESULT_PATH)
    validate_record(data, "phase15_artifact")
    runs = data["payload"]["records"]
    require(len(runs) == 228, "method run count")
    expected_runs = {(q["query_id"], r, m) for q, r, m in groups(queries)}
    require(
        {(r["query_id"], r["route"], r["method"]) for r in runs} == expected_runs,
        "missing or duplicate method runs",
    )
    chunks = read(root / "knowledge_registry/phase13_chunks.json")["records"]
    chunk_map = {c["chunk_id"]: c for c in chunks}
    anchors = {
        a["anchor_id"]: a for a in read(root / "knowledge_registry/phase13_anchors.json")["records"]
    }
    query_map = {q["query_id"]: q for q in queries}
    pooled: dict[str, set[str]] = defaultdict(set)
    for run in runs:
        require(
            datetime.fromisoformat(run["executed_at"])
            >= datetime.fromisoformat(snapshot["freeze_timestamp"]),
            "retrieval before freeze",
        )
        q = query_map[run["query_id"]]
        require(
            run["cache_key"] == cache_key(q, run["route"], run["method"], snapshot["fingerprint"]),
            "cache binding mismatch",
        )
        result = run["result"]
        require(
            result["query_text_hash"] == q["text_hash"]
            and result["retrieval_method"] == run["method"],
            "result query/method mismatch",
        )
        require(
            result["retrieval_config_fingerprint"]
            == fingerprint(read(root / "configs/retrieval/phase14.json")),
            "retrieval config mismatch",
        )
        hits = result["hits"]
        require(
            len(hits) >= 10 and len({h["chunk_id"] for h in hits}) == len(hits),
            "ranking depth or duplicates",
        )
        eligible = route_ids(chunks, run["route"])
        for rank, hit in enumerate(hits, 1):
            cid = hit["chunk_id"]
            require(cid in eligible and hit["rank"] == rank, "route/rank violation")
            for field in ("source_id", "source_sha256", "anchor_ids", "metadata"):
                require(hit[field] == chunk_map[cid][field], "citation lineage mismatch")
            require(
                bool(hit["anchor_ids"])
                and all(
                    a in anchors and anchors[a]["source_sha256"] == hit["source_sha256"]
                    for a in hit["anchor_ids"]
                ),
                "anchor failure",
            )
        if run["route"] == "REGULATION_TYPOLOGY":
            pooled[run["query_id"]].update(h["chunk_id"] for h in hits[:5])
    pool_path = root / "evaluation_registry/phase16_candidate_pool_manifest.json"
    require(pool_path.exists() or not require_ready, "pool absent")
    if pool_path.exists():
        manifest = read(pool_path)
        validate_record(manifest, "phase15_artifact")
        pool = manifest["payload"]
        require(
            pool["status"] == "JUDGMENTS_NOT_STARTED" and pool["judgment_count"] == 0,
            "judgments forbidden",
        )
        observed: dict[str, set[str]] = defaultdict(set)
        for row in pool["records"]:
            require(
                set(row)
                == {
                    "candidate_id",
                    "query_id",
                    "query_text",
                    "local_evidence_reference",
                    "source_authority",
                    "publication_date",
                    "currentness",
                },
                "annotation blinding violation",
            )
            require(
                row["query_text"] == query_map[row["query_id"]]["text"], "annotation query mismatch"
            )
            ref = row["local_evidence_reference"]
            require(
                ref["anchor_ids"] == chunk_map[ref["chunk_id"]]["anchor_ids"],
                "pool anchor mismatch",
            )
            observed[row["query_id"]].add(ref["chunk_id"])
        require(
            observed == pooled
            and sum(map(len, observed.values()))
            == len(pool["records"])
            == pool["deduplicated_candidates"],
            "pool union mismatch",
        )
        if real_local:
            private = read(root / pool["private_manifest_path"])["payload"]
            require(
                {r["candidate_id"] for r in private}
                == {r["candidate_id"] for r in pool["records"]},
                "private pool mapping",
            )
    require(
        data["payload"]["query_tokens"]["truncation_count"] == 0
        and all(a["truncation_count"] == 0 for a in data["payload"]["pair_audits"]),
        "truncated inputs",
    )
    require(
        all(v == 0 for v in data["payload"]["prohibited_compute"].values()), "prohibited compute"
    )
    ledger = load("planning/master_work_breakdown.yaml", root)
    tasks = ledger["tasks"]
    require(len(tasks) == 200, "ledger size")
    completion_path = root / "evaluation_registry/phase15_completion.json"
    if completion_path.exists():
        completion = read(completion_path)
        validate_record(completion, "phase15_completion")
        require(
            {t["id"]: t["status"] for t in tasks if 94 <= t["canonical_number"] <= 102}
            == completion["task_statuses"],
            "Phase15 ledger mismatch",
        )
        for path, checksum in completion["artifact_bindings"].items():
            require(file_sha256(root / path) == checksum, "completion artifact changed: " + path)
    require(
        all(
            t["status"] == "planned" for t in tasks if t["id"] in {f"P{i}" for i in range(103, 109)}
        ),
        "Phase16 begun",
    )
    return {
        "status": "READY",
        "queries": 48,
        "method_runs": len(runs),
        "parent_bindings_checked": len(checks),
        "orphan_ids": 0,
        "anchor_failures": 0,
        "source_checksum_mismatches": 0,
        "leakage_violations": 0,
    }
