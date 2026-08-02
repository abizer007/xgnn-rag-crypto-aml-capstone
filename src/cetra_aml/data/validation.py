"""Four-level validation for raw and canonical dataset representations."""

from __future__ import annotations

from collections import Counter
from datetime import datetime
from pathlib import Path

from cetra_aml.data.integrity import sha256_file
from cetra_aml.data.models import DatasetSpec, JsonRecord, JsonValue


def issue(level: str, code: str, message: str, *, severity: str = "error") -> JsonRecord:
    """Construct one stable validation issue."""
    return {"level": level, "code": code, "message": message, "severity": severity}


def validate_files(
    raw_root: Path, spec: DatasetSpec, *, raw_directory: Path | None = None
) -> JsonRecord:
    """Validate existence, size, suffix, and duplicate content of raw files."""
    issues: list[JsonRecord] = []
    hashes: dict[str, str] = {}
    for filename in spec.required_files:
        path = (raw_directory or raw_root / spec.dataset_id) / filename
        if not path.is_file():
            issues.append(issue("file", "MISSING_REQUIRED_FILE", filename))
            continue
        if path.stat().st_size == 0:
            issues.append(issue("file", "EMPTY_FILE", filename))
        if path.suffix.lower() not in {
            ".csv",
            ".mat",
            ".json",
            ".txt",
            ".zip",
            ".gz",
            ".tar",
        }:
            issues.append(issue("file", "UNEXPECTED_EXTENSION", filename))
        digest = sha256_file(path)
        if digest in hashes:
            issues.append(
                issue("file", "DUPLICATE_FILE_CONTENT", f"{filename} duplicates {hashes[digest]}")
            )
        hashes[digest] = filename
    return report(spec.dataset_id, "raw", issues)


def _records(payload: JsonRecord, key: str) -> list[dict[str, JsonValue]]:
    value = payload.get(key, [])
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, dict)]


def validate_payload(payload: JsonRecord, spec: DatasetSpec) -> JsonRecord:
    """Validate canonical schema, semantics, and research-integrity invariants."""
    issues: list[JsonRecord] = []
    metadata = payload.get("metadata")
    if not isinstance(metadata, dict) or metadata.get("dataset_id") != spec.dataset_id:
        issues.append(issue("schema", "DATASET_ID_MISMATCH", spec.dataset_id))
    nodes = _records(payload, "nodes")
    node_ids = [str(node.get("id")) for node in nodes]
    duplicates = [key for key, count in Counter(node_ids).items() if count > 1]
    if duplicates:
        issues.append(issue("schema", "DUPLICATE_NODE_ID", ",".join(sorted(duplicates))))
    node_set = set(node_ids)
    edges = _records(payload, "edges")
    edge_keys: list[tuple[str, str, str]] = []
    for edge in edges:
        source, target = str(edge.get("source")), str(edge.get("target"))
        relation = str(edge.get("relation", "default"))
        edge_keys.append((source, target, relation))
        if source not in node_set and spec.dataset_id not in {"amlsim"}:
            issues.append(issue("semantic", "ORPHAN_EDGE_SOURCE", source))
        if target not in node_set and spec.dataset_id not in {"amlsim"}:
            issues.append(issue("semantic", "ORPHAN_EDGE_TARGET", target))
        if spec.capabilities.supports_directed_edges and edge.get("directed") is not True:
            issues.append(issue("semantic", "DIRECTEDNESS_LOST", f"{source}->{target}"))
    if len(edge_keys) != len(set(edge_keys)):
        issues.append(issue("schema", "DUPLICATE_EDGE", "duplicate source/target/relation"))
    valid_units = node_set | {
        str(row.get("transaction_id", row.get("TransactionID")))
        for row in _records(payload, "transactions")
    }
    for transaction in _records(payload, "transactions"):
        timestamp = transaction.get("timestamp")
        if isinstance(timestamp, str):
            try:
                datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
            except ValueError:
                issues.append(issue("schema", "INVALID_TIMESTAMP", timestamp))
        elif timestamp is not None and not isinstance(timestamp, (int, float)):
            issues.append(issue("schema", "INVALID_TIMESTAMP", str(timestamp)))
    for label in _records(payload, "labels"):
        label_value = str(label.get("label", ""))
        if label_value.lower() not in {
            "licit",
            "illicit",
            "unknown",
            "fraud",
            "non_fraud",
            "laundering",
            "suspicious",
        }:
            issues.append(issue("schema", "INVALID_LABEL_DOMAIN", label_value))
        if str(label.get("unit_id")) not in valid_units:
            issues.append(issue("semantic", "ORPHAN_LABEL", str(label.get("unit_id"))))
    memberships = _records(payload, "subgraph_memberships")
    for membership in memberships:
        if str(membership.get("node_id")) not in node_set:
            issues.append(
                issue("semantic", "MISSING_SUBGRAPH_NODE", str(membership.get("node_id")))
            )
    labeled_subgraphs = {
        str(row.get("subgraph_id")) for row in _records(payload, "subgraph_labels")
    }
    member_subgraphs = {str(row.get("subgraph_id")) for row in memberships}
    for empty in sorted(labeled_subgraphs - member_subgraphs):
        issues.append(issue("semantic", "EMPTY_SUBGRAPH", empty))
    declared_relations = {str(row.get("relation")) for row in _records(payload, "relations")}
    used_relations = {str(row.get("relation")) for row in edges if "relation" in row}
    for relation in sorted(used_relations - declared_relations):
        issues.append(issue("schema", "UNDECLARED_RELATION_TYPE", relation))
    if spec.provenance == "SYNTHETIC" and isinstance(metadata, dict):
        if "SYNTHETIC" not in str(metadata.get("provenance", "")):
            issues.append(issue("research_integrity", "SYNTHETIC_PROVENANCE_LOST", spec.dataset_id))
    if spec.provenance.startswith("CROSS_DOMAIN"):
        issues.append(
            issue(
                "research_integrity",
                "CROSS_DOMAIN_NOT_AML",
                "Fraud-graph robustness only; not cryptocurrency AML.",
                severity="warning",
            )
        )
    return report(spec.dataset_id, "prepared", issues)


def report(dataset_id: str, stage: str, issues: list[JsonRecord]) -> JsonRecord:
    """Build a machine-readable deterministic validation report."""
    failures = sum(1 for item in issues if item.get("severity") == "error")
    return {
        "schema_version": "1.0.0",
        "dataset_id": dataset_id,
        "stage": stage,
        "valid": failures == 0,
        "error_count": failures,
        "warning_count": sum(1 for item in issues if item.get("severity") == "warning"),
        "issues": issues,
    }
