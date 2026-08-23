"""Immutable, checksum-verified Phase 3 split registry records."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from pathlib import Path

from cetra_aml.data.integrity import sha256_file, stable_sha256
from cetra_aml.data.models import JsonRecord
from cetra_aml.schema_validation import validate_record


def _artifact_checksum_matches(path: Path, expected: str) -> bool:
    """Accept byte-exact or Git-LF hashes for tracked text, and exact hashes for binaries."""
    if sha256_file(path) == expected:
        return True
    if path.suffix.lower() not in {".json", ".yaml", ".yml"}:
        return False
    payload = path.read_bytes()
    if b"\r\n" not in payload:
        return False
    normalized = payload.replace(b"\r\n", b"\n")
    return hashlib.sha256(normalized).hexdigest() == expected


class SplitImmutabilityError(ValueError):
    """Raised when an existing split identifier resolves to different membership."""


def build_split_manifest(
    *,
    split_id: str,
    dataset_id: str,
    dataset_fingerprint: str,
    strategy: str,
    seed: int,
    configuration_checksum: str,
    source_checksum_manifest: str,
    adapter_version: str,
    partitions: Mapping[str, JsonRecord],
    constraints: JsonRecord,
    unknown_label_policy: str,
    code_version: str = "phase3-1.1.0",
) -> JsonRecord:
    """Create and schema-validate a deterministic split manifest."""
    if set(partitions) != {"train", "validation", "test"}:
        raise ValueError("split partitions must be train, validation and test")
    payload: JsonRecord = {
        "schema_version": "1.1.0",
        "split_id": split_id,
        "dataset_id": dataset_id,
        "dataset_fingerprint": dataset_fingerprint,
        "strategy": strategy,
        "seed": seed,
        "configuration_checksum": configuration_checksum,
        "source": {
            "checksum_manifest": source_checksum_manifest,
            "adapter_version": adapter_version,
        },
        "partitions": dict(partitions),
        "constraints": constraints,
        "unknown_label_policy": unknown_label_policy,
        "code_version": code_version,
        "created_by": "cetra_aml.data.split_registry",
        "immutable": True,
    }
    payload["split_fingerprint"] = stable_sha256(payload)
    validate_record(payload, "split_manifest")
    return payload


def write_immutable_manifest(path: Path, manifest: JsonRecord) -> str:
    """Write once, or prove an existing manifest is byte-equivalent in meaning."""
    validate_record(manifest, "split_manifest")
    serialized = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    if path.exists():
        existing = json.loads(path.read_text(encoding="utf-8"))
        if existing != manifest:
            raise SplitImmutabilityError(
                f"immutable split {manifest['split_id']} already exists with different content"
            )
        return sha256_file(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(serialized, encoding="utf-8")
    return sha256_file(path)


def validate_registered_split(path: Path, *, repository_root: Path) -> JsonRecord:
    """Validate schema, fingerprint, and every referenced partition artifact."""
    manifest = json.loads(path.read_text(encoding="utf-8"))
    validate_record(manifest, "split_manifest")
    expected_fingerprint = manifest["split_fingerprint"]
    unsigned = {key: value for key, value in manifest.items() if key != "split_fingerprint"}
    issues: list[JsonRecord] = []
    if stable_sha256(unsigned) != expected_fingerprint:
        issues.append({"code": "SPLIT_FINGERPRINT_MISMATCH", "severity": "BLOCKER"})
    partitions = manifest["partitions"]
    if isinstance(partitions, dict):
        for partition, raw in partitions.items():
            if not isinstance(raw, dict):
                issues.append({"code": "INVALID_PARTITION", "partition": partition})
                continue
            artifact = repository_root / str(raw["ids_file"])
            if not artifact.is_file():
                issues.append({"code": "IDS_FILE_MISSING", "partition": partition})
            elif not _artifact_checksum_matches(artifact, str(raw["ids_checksum"])):
                issues.append({"code": "IDS_CHECKSUM_MISMATCH", "partition": partition})
    return {
        "split_id": manifest["split_id"],
        "valid": not issues,
        "issues": issues,
        "manifest_checksum": sha256_file(path),
    }
