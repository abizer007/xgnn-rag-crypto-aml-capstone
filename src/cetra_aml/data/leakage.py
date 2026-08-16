"""Structured leakage auditing for immutable Phase 3 split artifacts."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.models import JsonRecord

PARTITIONS = ("train", "validation", "test")


@dataclass(frozen=True, slots=True)
class LeakagePolicy:
    """Declare which isolation guarantees a split is required to enforce."""

    entity_disjoint: bool = False
    subgraph_disjoint: bool = False
    node_disjoint_subgraph: bool = False
    connected_component_disjoint: bool = False
    typology_disjoint: bool = False
    temporal_ordered: bool = False
    detect_duplicate_records: bool = True
    detect_label_features: bool = True


def _pairs() -> tuple[tuple[str, str], ...]:
    return (("train", "validation"), ("train", "test"), ("validation", "test"))


def _record_fingerprint(record: Mapping[str, Any]) -> str:
    excluded = {"id", "split", "partition"}
    return stable_sha256({key: value for key, value in record.items() if key not in excluded})


def _partition_values(
    assignments: Mapping[str, Sequence[str]],
    records_by_id: Mapping[str, Mapping[str, Any]],
    field: str,
) -> dict[str, set[str]]:
    values: dict[str, set[str]] = {}
    for partition in PARTITIONS:
        partition_values: set[str] = set()
        for identifier in assignments.get(partition, ()):
            value = records_by_id[identifier].get(field)
            if isinstance(value, (list, tuple, set)):
                partition_values.update(str(item) for item in value)
            elif value is not None:
                partition_values.add(str(value))
        values[partition] = partition_values
    return values


def _overlap_count(values: Mapping[str, set[str]]) -> int:
    return sum(len(values[left] & values[right]) for left, right in _pairs())


def _check(code: str, severity: str, count: int, applicable: bool = True) -> JsonRecord:
    return {
        "code": code,
        "severity": severity,
        "applicable": applicable,
        "count": count,
        "passed": not applicable or count == 0,
    }


def audit_split(
    *,
    split_id: str,
    dataset_id: str,
    assignments: Mapping[str, Sequence[str]],
    records: Sequence[Mapping[str, Any]],
    policy: LeakagePolicy | None = None,
) -> JsonRecord:
    """Audit a split and return a deterministic machine-readable leakage report."""
    selected_policy = policy or LeakagePolicy()
    records_by_id: dict[str, Mapping[str, Any]] = {}
    duplicate_ids = 0
    for record in records:
        identifier = str(record["id"])
        if identifier in records_by_id:
            duplicate_ids += 1
        records_by_id[identifier] = record

    assigned_sets = {name: set(assignments.get(name, ())) for name in PARTITIONS}
    sample_overlap = sum(
        len(assigned_sets[left] & assigned_sets[right]) for left, right in _pairs()
    )
    assigned = set().union(*assigned_sets.values())
    missing_or_extra = len(assigned ^ set(records_by_id))

    entity_values = _partition_values(assignments, records_by_id, "entities")
    subgraph_values = _partition_values(assignments, records_by_id, "subgraph_id")
    node_values = _partition_values(assignments, records_by_id, "nodes")
    component_values = _partition_values(assignments, records_by_id, "component_id")
    typology_values = _partition_values(assignments, records_by_id, "typology")

    temporal_violations = 0
    ranges: dict[str, JsonRecord] = {}
    if selected_policy.temporal_ordered:
        numeric: dict[str, list[float]] = defaultdict(list)
        for partition in PARTITIONS:
            for identifier in assignments.get(partition, ()):
                timestamp = records_by_id[identifier].get("timestamp")
                if isinstance(timestamp, (int, float)):
                    numeric[partition].append(float(timestamp))
        if all(numeric[name] for name in PARTITIONS):
            for name in PARTITIONS:
                ranges[name] = {
                    "minimum": min(numeric[name]),
                    "maximum": max(numeric[name]),
                }
            if not (
                max(numeric["train"]) < min(numeric["validation"])
                and max(numeric["validation"]) < min(numeric["test"])
            ):
                temporal_violations = 1
        else:
            temporal_violations = 1

    fingerprints: dict[str, set[str]] = {}
    for partition in PARTITIONS:
        fingerprints[partition] = {
            _record_fingerprint(records_by_id[identifier])
            for identifier in assignments.get(partition, ())
            if identifier in records_by_id
        }
    duplicate_record_overlap = _overlap_count(fingerprints)

    suspicious_feature_names = {
        "label",
        "target",
        "ground_truth",
        "is_fraud",
        "is_illicit",
        "alert_type",
        "typology",
    }
    label_feature_count = 0
    for record in records:
        feature_names = record.get("feature_names", ())
        if isinstance(feature_names, (list, tuple, set)):
            label_feature_count += len(
                suspicious_feature_names & {str(value).lower() for value in feature_names}
            )

    checks = [
        _check("SAMPLE_OVERLAP", "BLOCKER", sample_overlap),
        _check("DUPLICATE_ID", "BLOCKER", duplicate_ids),
        _check("COVERAGE_MISMATCH", "ERROR", missing_or_extra),
        _check(
            "ENTITY_OVERLAP",
            "BLOCKER",
            _overlap_count(entity_values),
            selected_policy.entity_disjoint,
        ),
        _check(
            "SUBGRAPH_OVERLAP",
            "BLOCKER",
            _overlap_count(subgraph_values),
            selected_policy.subgraph_disjoint,
        ),
        _check(
            "NODE_OVERLAP",
            "BLOCKER",
            _overlap_count(node_values),
            selected_policy.node_disjoint_subgraph,
        ),
        _check(
            "CONNECTED_COMPONENT_OVERLAP",
            "BLOCKER",
            _overlap_count(component_values),
            selected_policy.connected_component_disjoint,
        ),
        _check(
            "TYPOLOGY_OVERLAP",
            "BLOCKER",
            _overlap_count(typology_values),
            selected_policy.typology_disjoint,
        ),
        _check("TIME_INVERSION", "BLOCKER", temporal_violations, selected_policy.temporal_ordered),
        _check(
            "DUPLICATE_RECORD_OVERLAP",
            "ERROR",
            duplicate_record_overlap,
            selected_policy.detect_duplicate_records,
        ),
        _check(
            "LABEL_DERIVED_FEATURE",
            "BLOCKER",
            label_feature_count,
            selected_policy.detect_label_features,
        ),
    ]
    failures = [str(check["code"]) for check in checks if check["passed"] is False]
    payload: JsonRecord = {
        "schema_version": "1.1.0",
        "audit_id": f"{split_id}:leakage-audit",
        "dataset_id": dataset_id,
        "split_id": split_id,
        "passed": not failures,
        "status": "PASS" if not failures else "FAIL",
        "checks": checks,
        "failures": failures,
        "overlap_detected": any(
            cast(int, check["count"]) > 0
            for check in checks
            if str(check["code"]).endswith("OVERLAP")
        ),
        "sample_overlap": sample_overlap,
        "entity_overlap": _overlap_count(entity_values),
        "subgraph_overlap": _overlap_count(subgraph_values),
        "typology_overlap": _overlap_count(typology_values),
        "duplicate_record_overlap": duplicate_record_overlap,
        "time_violations": temporal_violations,
        "temporal_ranges": ranges,
    }
    payload["audit_fingerprint"] = stable_sha256(payload)
    return payload


def write_audit(path: Path, report: JsonRecord) -> None:
    """Write a deterministic leakage report, creating parent directories."""
    import json

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
