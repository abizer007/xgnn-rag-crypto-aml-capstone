"""Validate Phase 3 registries and real AMLSim artifact evidence."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, cast

import jsonschema
import yaml

from cetra_aml.data.integrity import sha256_file
from cetra_aml.data.local import discover_local_datasets, inspect_sources
from cetra_aml.data.motifs import load_motif_library, validate_motif_library
from cetra_aml.data.real_pipeline import validate_amlsim_splits

ROOT = Path(__file__).resolve().parents[1]


def _json(relative: str) -> dict[str, Any]:
    return cast(dict[str, Any], json.loads((ROOT / relative).read_text(encoding="utf-8")))


def _validate_checksum_manifest(relative: str, artifact_relative: str) -> None:
    manifest = _json(relative)
    actual = sha256_file(ROOT / artifact_relative)
    if actual != manifest["checksum"]:
        raise ValueError(f"checksum mismatch: {artifact_relative}")


def _validate_schema(document_relative: str, schema_relative: str) -> None:
    jsonschema.Draft202012Validator(_json(schema_relative)).validate(_json(document_relative))


def main() -> int:
    roles = yaml.safe_load((ROOT / "data_registry/dataset_roles.yaml").read_text(encoding="utf-8"))
    role_schema = _json("src/cetra_aml/schemas/dataset_role_registry.schema.json")
    jsonschema.Draft202012Validator(role_schema).validate(roles)
    identifiers = [record["canonical_identifier"] for record in roles["roles"]]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("duplicate canonical identifiers in dataset role registry")

    summary = yaml.safe_load(
        (ROOT / "data_registry/checksums/raw/summary.yaml").read_text(encoding="utf-8")
    )
    entries = [
        json.loads(line)
        for line in (ROOT / summary["records"]).read_text(encoding="utf-8").splitlines()
        if line
    ]
    if len(entries) != summary["file_count"]:
        raise ValueError("raw integrity registry file count mismatch")
    if sum(entry["byte_size"] for entry in entries) != summary["byte_size"]:
        raise ValueError("raw integrity registry byte total mismatch")
    if any(len(entry["sha256"]) != 64 for entry in entries):
        raise ValueError("raw integrity registry contains an invalid SHA-256")
    elliptic2 = next(
        record for record in roles["roles"] if record["canonical_identifier"] == "elliptic2"
    )
    if summary["zero_byte_files"] and elliptic2["integration_status"] != "BLOCKED_SCHEMA":
        raise ValueError("zero-byte raw data is not represented by a fail-closed status")
    if summary["html_disguised_as_data"]:
        raise ValueError("HTML masquerading as raw data")
    discovery = discover_local_datasets()
    if discovery["valid"] is not True:
        raise ValueError(f"unaccounted local folders: {discovery['unaccounted_folders']}")
    sources = inspect_sources()
    if sources["valid"] is not True:
        raise ValueError("malformed source.txt entry")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    source_urls = {
        str(url) for record in sources["sources"] for url in cast(list[object], record["urls"])
    }
    missing_urls = sorted(url for url in source_urls if url not in readme)
    if missing_urls:
        raise ValueError(f"source URLs missing from README: {missing_urls}")
    if "D:\\Capstone" in readme or "D:/Capstone" in readme:
        raise ValueError("README exposes an absolute local repository path")

    prepared_manifest = _json("data/prepared/amlsim/manifest.json")
    for name, expected in prepared_manifest["prepared_checksums"].items():
        if sha256_file(ROOT / "data/prepared/amlsim" / name) != expected:
            raise ValueError(f"prepared AMLSim checksum mismatch: {name}")

    split_result = validate_amlsim_splits()
    if not split_result["valid"]:
        raise ValueError(f"invalid AMLSim splits: {split_result['issues']}")
    _validate_checksum_manifest(
        "data/prepared/amlsim/graph/manifest.json",
        "data/prepared/amlsim/graph/account_transaction_graph.npz",
    )
    _validate_schema(
        "data/prepared/amlsim/graph/manifest.json",
        "src/cetra_aml/schemas/prepared_graph_manifest.schema.json",
    )
    _validate_schema(
        "data/prepared/amlsim/structural_features/manifest.json",
        "src/cetra_aml/schemas/structural_feature_manifest.schema.json",
    )
    _validate_schema(
        "data/prepared/amlsim/temporal_features/manifest.json",
        "src/cetra_aml/schemas/temporal_feature_manifest.schema.json",
    )
    _validate_checksum_manifest(
        "data/prepared/amlsim/structural_features/manifest.json",
        "data/prepared/amlsim/structural_features/node_features.npz",
    )
    _validate_checksum_manifest(
        "data/prepared/amlsim/temporal_features/manifest.json",
        "data/prepared/amlsim/temporal_features/transaction_features.npz",
    )
    _validate_checksum_manifest(
        "data/prepared/amlsim/motifs/manifest.json",
        "data/prepared/amlsim/motifs/matches.jsonl",
    )
    motif_result = validate_motif_library(load_motif_library())
    if motif_result["valid"] is not True:
        raise ValueError(f"invalid motif library: {motif_result['issues']}")
    motif_schema = _json("src/cetra_aml/schemas/motif_match.schema.json")
    motif_validator = jsonschema.Draft202012Validator(motif_schema)
    motif_path = ROOT / "data/prepared/amlsim/motifs/matches.jsonl"
    for line in motif_path.read_text(encoding="utf-8").splitlines():
        motif_validator.validate(json.loads(line))
    report = (ROOT / "docs/phase_3_report.md").read_text(encoding="utf-8")
    required_report_facts = [
        "P001\u2013P019 status",
        str(summary["file_count"]),
        f"{summary['byte_size']:,}",
        "No models were trained",
        "Phase 4 was not started",
    ]
    if any(fact not in report for fact in required_report_facts):
        raise ValueError("Phase 3 report is missing a required consistency fact")

    print(
        f"Phase 3 validation passed: {len(identifiers)} roles, "
        f"{len(entries)} raw inventory records, AMLSim artifacts and motif library valid."
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        print(f"Phase 3 validation failed: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
