"""Human-only qrels freeze and post-human descriptive retrieval evaluation."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

from cetra_aml.knowledge.human_annotation import (
    annotation_path,
    package,
    raw_records,
    validate_annotations,
)
from cetra_aml.knowledge.human_metrics import agreement, metrics
from cetra_aml.knowledge.human_protocol import METHODS, PRIVATE, REG, check_seal, now, sealed
from cetra_aml.knowledge.provenance import ROOT, file_sha256, read, require
from cetra_aml.knowledge.query_execution import RESULT_PATH


def compute_agreement(root: Path = ROOT) -> dict[str, Any]:
    """Freeze agreement before any human adjudication, with query-cluster intervals."""
    validated = validate_annotations(root)
    path = root / REG / "phase16_agreement.json"
    if path.exists():
        result = read(path)
        check_seal(result)
        require(result["annotation_checksums"] == validated["checksums"], "raw annotation changed")
        return dict(result)
    protocol, items = package(root)
    a, b = [raw_records(who, items, protocol, root, complete=True) for who in ("ANN_A", "ANN_B")]
    mapping = read(root / PRIVATE / "evaluator_mapping.json")
    av, bv = [r["judgment"] for r in a], [r["judgment"] for r in b]
    summary = agreement(av, bv)
    strata = {}
    for field in ("dataset", "query_family"):
        for value in sorted({m[field] for m in mapping}):
            idx = [i for i, m in enumerate(mapping) if m[field] == value]
            strata[field + ":" + value] = agreement([av[i] for i in idx], [bv[i] for i in idx])
    clusters: dict[str, list[int]] = defaultdict(list)
    for i, m in enumerate(mapping):
        clusters[m["query_id"]].append(i)
    cluster_rows = list(clusters.values())
    rng = np.random.default_rng(1600)
    samples: dict[str, list[float]] = defaultdict(list)
    for _ in range(1000):
        indices = [
            i
            for j in rng.integers(0, len(cluster_rows), len(cluster_rows))
            for i in cluster_rows[j]
        ]
        result = agreement([av[i] for i in indices], [bv[i] for i in indices])
        for key in ("ordinal_alpha", "quadratic_kappa", "binary", "exact"):
            if result[key] is not None:
                samples[key].append(result[key])
    return sealed(
        path,
        {
            "schema_version": "1.0.0",
            "frozen_at": now(),
            "annotation_checksums": validated["checksums"],
            "summary": summary,
            "strata": strata,
            "descriptive_95_intervals": {
                k: np.percentile(v, [2.5, 97.5]).tolist() for k, v in samples.items()
            },
            "adjudication_required": [
                x["candidate_id"]
                for x, y in zip(a, b, strict=True)
                if x["judgment"] != y["judgment"] or x["judgment"] == "X"
            ],
            "reliability_claim": "No universal alpha threshold; interpret variation, missingness, and sample size cautiously",
        },
    )


def freeze_qrels(root: Path = ROOT) -> dict[str, Any]:
    """Freeze resolved human labels separately; never modify either raw input."""
    agree = compute_agreement(root)
    protocol, items = package(root)
    a, b = [raw_records(who, items, protocol, root, complete=True) for who in ("ANN_A", "ANN_B")]
    adjudication_items = [r for r in items if r["candidate_id"] in agree["adjudication_required"]]
    adjudicated = (
        raw_records("ADJUDICATOR", adjudication_items, protocol, root, complete=True)
        if adjudication_items
        else []
    )
    by_id = {r["candidate_id"]: r for r in adjudicated}
    require(
        all(r["judgment"] != "X" for r in adjudicated),
        "PHASE16_CONTEXT_REPAIR_REQUIRED; X cannot become benign",
    )
    require(
        all(r["timestamp"] > agree["frozen_at"] for r in adjudicated),
        "adjudication predates agreement",
    )
    mapping = {m["candidate_id"]: m for m in read(root / PRIVATE / "evaluator_mapping.json")}
    records = []
    for x, y in zip(a, b, strict=True):
        cid = x["candidate_id"]
        final = by_id.get(cid, x)["judgment"]
        require(type(final) is int and final in range(4), "unresolved judgment")
        m = mapping[cid]
        records.append(
            {
                "candidate_id": cid,
                "query_id": m["query_id"],
                "chunk_id": m["chunk_id"],
                "grade": final,
                "binary_relevance": final >= 2,
                "raw_A": x["judgment"],
                "raw_B": y["judgment"],
                "adjudicated": cid in by_id,
                "pool": m["pool"],
                "dataset": m["dataset"],
                "family": m["query_family"],
            }
        )
    destination = root / REG / "phase16_qrels_freeze.json"
    if destination.exists():
        existing = read(destination)
        check_seal(existing)
        require(
            existing["records"] == records
            and existing["annotation_checksums"] == agree["annotation_checksums"],
            "qrels mutation requires a new version",
        )
        return dict(existing)
    return sealed(
        destination,
        {
            "schema_version": "1.0.0",
            "qrels_id": "phase16-qrels-v1",
            "frozen_at": now(),
            "protocol_fingerprint": protocol["fingerprint"],
            "annotation_checksums": agree["annotation_checksums"],
            "agreement_fingerprint": agree["fingerprint"],
            "adjudication_checksum": file_sha256(annotation_path("ADJUDICATOR", root))
            if adjudicated
            else None,
            "records": records,
        },
    )


def aggregate(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Give queries equal weight and explicitly count undefined pooled recalls."""
    output = {}
    for key in (
        "nDCG@1",
        "nDCG@3",
        "nDCG@5",
        "Precision@1",
        "Precision@3",
        "Precision@5",
        "POOLED_RECALL@1",
        "POOLED_RECALL@3",
        "POOLED_RECALL@5",
        "MRR@5",
    ):
        values = [r[key] for r in rows if r[key] is not None]
        output[key] = {
            "n": len(values),
            "excluded": len(rows) - len(values),
            "mean": float(np.mean(values)) if values else None,
            "median": float(np.median(values)) if values else None,
            "IQR": np.percentile(values, [25, 75]).tolist() if values else None,
        }
    return output


def evaluate(root: Path = ROOT) -> dict[str, Any]:
    """Compute primary descriptives only after human freeze and depth sufficiency gate."""
    frozen = freeze_qrels(root)
    records = frozen["records"]
    additions = [r for r in records if r["pool"] == "DEPTH_AUDIT"]
    rate = sum(r["grade"] >= 2 for r in additions) / len(additions) if additions else 0
    grade3_queries = len({r["query_id"] for r in additions if r["grade"] == 3})
    gate = rate > 0.10 or grade3_queries >= 4
    depth = {
        "schema_version": "1.0.0",
        "qrels_fingerprint": frozen["fingerprint"],
        "binary_relevant_rate": rate,
        "new_relevant": sum(r["grade"] >= 2 for r in additions),
        "new_highly_relevant": sum(r["grade"] == 3 for r in additions),
        "queries_with_new_relevant": len({r["query_id"] for r in additions if r["grade"] >= 2}),
        "grade3_queries": grade3_queries,
        "POOL_DEPTH_INADEQUATE": gate,
    }
    sealed(root / REG / "phase16_pool_depth_audit.json", depth)
    require(not gate, "PHASE16_ADDITIONAL_TOP10_HUMAN_JUDGMENTS_REQUIRED")
    qrels: dict[str, dict[str, int]] = defaultdict(dict)
    info = {}
    for row in records:
        qrels[row["query_id"]][row["chunk_id"]] = row["grade"]
        info[row["query_id"]] = row
    primary = [
        r
        for r in read(root / RESULT_PATH)["payload"]["records"]
        if r["route"] == "REGULATION_TYPOLOGY"
    ]
    secondary = read(root / REG / "phase16_secondary_retrieval.json")["records"]
    values = []
    for run in primary + secondary:
        qid = run["query_id"]
        result = metrics([h["chunk_id"] for h in run["result"]["hits"]], qrels[qid])
        values.append(
            {
                "query_id": qid,
                "method": run["method"],
                "lane": run.get("lane", "PRIMARY"),
                "dataset": info[qid]["dataset"],
                "family": info[qid]["family"],
                **result,
            }
        )
    strata = {}
    for method in METHODS:
        rows = [r for r in values if r["method"] == method and r["lane"] == "PRIMARY"]
        strata[method] = aggregate(rows)
        for field in ("dataset", "family"):
            for key in sorted({r[field] for r in rows}):
                strata[method + ":" + field + ":" + key] = aggregate(
                    [r for r in rows if r[field] == key]
                )
    result = {
        "schema_version": "1.0.0",
        "qrels_fingerprint": frozen["fingerprint"],
        "per_query": values,
        "strata": strata,
        "limitation": "POOLED_RECALL is not exhaustive corpus recall. Small query sets and six-case subgroups support descriptive comparisons only.",
        "phase17_ready": False,
        "status": "PRIMARY_DESCRIPTIVES_COMPUTED_REVIEW_REQUIRED",
    }
    return sealed(root / REG / "phase16_metrics.json", result)


def resume(mode: str, root: Path = ROOT) -> dict[str, Any]:
    """Resume through explicit human-input, agreement, adjudication and qrels gates."""
    if mode == "report":
        from cetra_aml.knowledge.human_reporting import report

        return report(root)
    if mode == "validate_annotations":
        return validate_annotations(root)
    if mode == "compute_agreement":
        return compute_agreement(root)
    if mode in ("freeze_qrels", "adjudicate_check"):
        return freeze_qrels(root)
    if mode == "evaluate":
        return evaluate(root)
    return validate_annotations(root)
