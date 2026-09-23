"""Validate Phase 3 registries and real AMLSim artifact evidence."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any, cast

import jsonschema
import yaml

from cetra_aml.data.integrity import sha256_file, stable_sha256
from cetra_aml.data.local import discover_local_datasets, inspect_sources
from cetra_aml.data.motifs import load_motif_library, validate_motif_library
from cetra_aml.data.real_pipeline import validate_amlsim_splits

ROOT = Path(__file__).resolve().parents[1]


def missing_documented_sources(source_urls: set[str], readme: str, catalog: str) -> list[str]:
    """Require every local source URL in README or its explicitly linked dataset catalog."""
    documentation = readme
    if "docs/dataset_catalog.md" in readme:
        documentation += "\n" + catalog
    return sorted(url for url in source_urls if url not in documentation)


def _registry_checksum_matches(path: Path, expected: str) -> bool:
    """Accept byte-exact or Git-LF tracked-text hashes without changing content checks."""
    payload = path.read_bytes()
    checksums = {hashlib.sha256(payload).hexdigest()}
    if path.suffix.lower() in {".json", ".yaml", ".yml"} and b"\r\n" in payload:
        checksums.add(hashlib.sha256(payload.replace(b"\r\n", b"\n")).hexdigest())
    return expected in checksums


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
    missing_urls = missing_documented_sources(
        source_urls, readme, (ROOT / "docs/dataset_catalog.md").read_text(encoding="utf-8")
    )
    if missing_urls:
        raise ValueError(
            f"source URLs missing from README and linked dataset catalog: {missing_urls}"
        )
    if "D:\\Capstone" in readme or "D:/Capstone" in readme:
        raise ValueError("README exposes an absolute local repository path")

    feature_registry = yaml.safe_load(
        (ROOT / "data_registry/features.yaml").read_text(encoding="utf-8")
    )
    feature_schema = _json("src/cetra_aml/schemas/feature_registry.schema.json")
    jsonschema.Draft202012Validator(feature_schema).validate(feature_registry)
    feature_ids = [record["feature_id"] for record in feature_registry["features"]]
    if len(feature_ids) != len(set(feature_ids)):
        raise ValueError("duplicate Phase 3 feature identifier")

    artifact_registry = yaml.safe_load(
        (ROOT / "evaluation_registry/phase3_artifacts.yaml").read_text(encoding="utf-8")
    )
    artifact_schema = _json("src/cetra_aml/schemas/phase3_artifact_registry.schema.json")
    jsonschema.Draft202012Validator(artifact_schema).validate(artifact_registry)
    artifact_ids: list[str] = []
    for artifact in artifact_registry["artifacts"]:
        artifact_ids.append(str(artifact["artifact_id"]))
        artifact_path = ROOT / str(artifact["path"])
        if not artifact_path.is_file() or not _registry_checksum_matches(
            artifact_path, artifact["checksum"]
        ):
            raise ValueError(f"Phase 3 artifact registry checksum mismatch: {artifact_path}")
    if len(artifact_ids) != len(set(artifact_ids)):
        raise ValueError("duplicate Phase 3 artifact identifier")

    split_schema = _json("src/cetra_aml/schemas/split_manifest.schema.json")
    leakage_schema = _json("src/cetra_aml/schemas/leakage_audit.schema.json")
    split_directory = ROOT / "data_registry/split_indices/amlsim"
    split_manifests = sorted(split_directory.glob("amlsim_*_v1.json"))
    for split_path in split_manifests:
        jsonschema.Draft202012Validator(split_schema).validate(
            json.loads(split_path.read_text(encoding="utf-8"))
        )
        audit_path = split_path.with_suffix(".leakage.json")
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator(leakage_schema).validate(audit)
        unsigned = {key: value for key, value in audit.items() if key != "audit_fingerprint"}
        if stable_sha256(unsigned) != audit["audit_fingerprint"] or audit["passed"] is not True:
            raise ValueError(f"invalid leakage audit: {audit_path}")

    real_amlsim_available = (ROOT / "data/prepared/amlsim/transactions.npz").is_file()
    if real_amlsim_available:
        prepared_manifest = _json("data/prepared/amlsim/manifest.json")
        for name, expected in prepared_manifest["prepared_checksums"].items():
            if sha256_file(ROOT / "data/prepared/amlsim" / name) != expected:
                raise ValueError(f"prepared AMLSim checksum mismatch: {name}")
        split_result = validate_amlsim_splits()
        if not split_result["valid"]:
            raise ValueError(f"invalid AMLSim splits: {split_result['issues']}")
    graph_artifact = ROOT / "data/prepared/amlsim/graph/account_transaction_graph.npz"
    if graph_artifact.is_file():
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
    for manifest_relative, artifact_relative in (
        (
            "data/prepared/amlsim/structural_features/manifest.json",
            "data/prepared/amlsim/structural_features/node_features.npz",
        ),
        (
            "data/prepared/amlsim/temporal_features/manifest.json",
            "data/prepared/amlsim/temporal_features/transaction_features.npz",
        ),
        (
            "data/prepared/amlsim/motifs/manifest.json",
            "data/prepared/amlsim/motifs/matches.jsonl",
        ),
    ):
        if (ROOT / artifact_relative).is_file():
            _validate_checksum_manifest(manifest_relative, artifact_relative)
    motif_result = validate_motif_library(load_motif_library())
    if motif_result["valid"] is not True:
        raise ValueError(f"invalid motif library: {motif_result['issues']}")
    motif_schema = _json("src/cetra_aml/schemas/motif_match.schema.json")
    motif_validator = jsonschema.Draft202012Validator(motif_schema)
    motif_path = ROOT / "data/prepared/amlsim/motifs/matches.jsonl"
    if motif_path.is_file():
        for line in motif_path.read_text(encoding="utf-8").splitlines():
            motif_validator.validate(json.loads(line))
    report = (ROOT / "docs/phase_3_report.md").read_text(encoding="utf-8")
    required_report_facts = [
        "P001\u2013P019 status",
        str(summary["file_count"]),
        f"{summary['byte_size']:,}",
        "No models were trained",
        "Existing Phase 4",
    ]
    if any(fact not in report for fact in required_report_facts):
        raise ValueError("Phase 3 report is missing a required consistency fact")

    print(
        f"Phase 3 validation passed: {len(identifiers)} roles, "
        f"{len(entries)} raw inventory records, {len(split_manifests)} immutable splits, "
        f"{len(feature_ids)} features, {len(artifact_ids)} artifacts and motif library valid; "
        f"real AMLSim validation={'executed' if real_amlsim_available else 'skipped (not local)'}."
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        print(f"Phase 3 validation failed: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
