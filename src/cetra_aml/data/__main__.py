"""Unified command-line interface for dataset integration and Phase 3 operations."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, cast

from cetra_aml.data.activation_a import (
    prepare_dataset as prepare_mda_dataset,
)
from cetra_aml.data.activation_a import (
    readiness as multi_dataset_readiness,
)
from cetra_aml.data.activation_a import (
    validate_prepared as validate_mda_prepared,
)
from cetra_aml.data.integrity import sha256_file
from cetra_aml.data.local import (
    discover_local_datasets,
    inspect_sources,
    inventory_local_files,
    load_dataset_roles,
    role_records,
    validate_integrity_registry,
)
from cetra_aml.data.models import JsonRecord
from cetra_aml.data.motifs import load_motif_library, validate_motif_library
from cetra_aml.data.real_pipeline import (
    build_amlsim_graph,
    build_amlsim_splits,
    build_amlsim_structural_features,
    build_amlsim_temporal_features,
    detect_amlsim_motifs,
    prepare_amlsim,
    validate_amlsim_splits,
)
from cetra_aml.data.registry import adapter_for, dataset_ids


def parser() -> argparse.ArgumentParser:
    """Build the backwards-compatible unified dataset CLI parser."""
    value = argparse.ArgumentParser(prog="python -m cetra_aml.data")
    value.add_argument("--raw-root", type=Path, default=Path("data"))
    value.add_argument("--processed-root", type=Path, default=Path("data/prepared"))
    value.add_argument("--manifest-output", type=Path, default=Path("data/manifests"))
    value.add_argument("--offline", action="store_true")
    value.add_argument("--dry-run", action="store_true")
    value.add_argument("--force", action="store_true")
    value.add_argument("--json", action="store_true", dest="json_output")
    value.add_argument(
        "--fixture", action="store_true", help="Use a small contract fixture, never real data."
    )
    sub = value.add_subparsers(dest="command", required=True)
    for command in (
        "list",
        "status",
        "discover",
        "inspect-sources",
        "profile-datasets",
        "verify-raw",
        "prepare-all",
        "validate-all",
        "validate-phase3",
        "phase3-status",
        "list-motifs",
    ):
        sub.add_parser(command)
    for command in (
        "describe",
        "inspect",
        "acquire",
        "verify",
        "extract",
        "prepare",
        "validate",
        "stats",
        "fingerprint",
        "build-splits",
        "validate-splits",
        "audit-splits",
        "build-graph",
        "inspect-graph",
        "validate-graph",
        "build-structural-features",
        "build-temporal-features",
        "detect-motifs",
    ):
        child = sub.add_parser(command)
        child.add_argument("dataset_positional", nargs="?", choices=dataset_ids())
        child.add_argument("--dataset", choices=dataset_ids())
        if command == "inspect":
            child.add_argument("--max-rows", type=int, default=5)
            child.add_argument("--max-files", type=int, default=50)
    readiness_parser = sub.add_parser("readiness")
    readiness_parser.add_argument("dataset_positional", nargs="?", choices=dataset_ids())
    readiness_parser.add_argument("--dataset", choices=dataset_ids())
    readiness_parser.add_argument("--all", action="store_true", dest="all_datasets")
    return value


def _dataset(args: argparse.Namespace) -> str:
    selected = args.dataset or args.dataset_positional
    if not selected:
        raise ValueError(f"{args.command} requires --dataset <dataset-id>")
    return str(selected)


def _adapter(args: argparse.Namespace, dataset_id: str) -> Any:
    return adapter_for(
        dataset_id,
        raw_root=args.raw_root,
        processed_root=args.processed_root,
        interim_root=args.processed_root.parent / "interim",
        manifest_root=args.manifest_output,
    )


def _unsupported(dataset_id: str, operation: str, reason: str) -> tuple[object, int]:
    return {
        "dataset_id": dataset_id,
        "operation": operation,
        "status": "UNSUPPORTED",
        "reason": reason,
    }, 0


def _phase3_unavailable(dataset_id: str, operation: str, reason: str) -> tuple[object, int]:
    """Return a fail-closed blocker for invalid/unavailable data, else unsupported."""
    role = next(role for role in role_records() if role["canonical_identifier"] == dataset_id)
    status = str(role["integration_status"])
    if status.startswith("BLOCKED"):
        reason_code = (
            "DATASET_NOT_ACQUIRED"
            if status in {"BLOCKED_ACCESS", "BLOCKED_ACQUISITION"}
            else f"DATASET_{status}"
        )
        return {
            "dataset_id": dataset_id,
            "operation": operation,
            "status": status,
            "reason_code": reason_code,
            "reason": reason,
        }, 1
    return _unsupported(dataset_id, operation, reason)


def _real_prepare(dataset_id: str, *, force: bool) -> JsonRecord:
    if dataset_id == "amlsim":
        return prepare_amlsim(force=force)
    if dataset_id in {
        "elliptic",
        "elliptic_plus_plus",
        "elliptic2",
        "ethereum_fraud",
        "yelpchi",
        "amazon_fraud_graph",
    }:
        return prepare_mda_dataset(dataset_id, force=force)
    role = next(role for role in role_records() if role["canonical_identifier"] == dataset_id)
    status = str(role["integration_status"])
    return {
        "dataset_id": dataset_id,
        "status": status if status.startswith("BLOCKED") else "PARTIAL",
        "reason": "Real schema was profiled, but no scalable prepared payload is implemented for this role in the current local snapshot.",
    }


def execute(args: argparse.Namespace) -> tuple[object, int]:
    """Execute one CLI operation and return its payload and process status."""
    command = args.command
    if args.force and not args.dry_run:
        print(
            "WARNING: --force permits replacement of this dataset's derived outputs.",
            file=sys.stderr,
        )
    if command == "list":
        return [
            {"dataset_id": key, "adapter": type(_adapter(args, key)).__name__}
            for key in dataset_ids()
        ], 0
    if command == "readiness":
        selected = args.dataset or args.dataset_positional
        if args.all_datasets and selected:
            raise ValueError("readiness accepts either --all or one dataset, not both")
        if not args.all_datasets and not selected:
            raise ValueError("readiness requires --all or --dataset <dataset-id>")
        return multi_dataset_readiness(None if args.all_datasets else str(selected)), 0
    if command == "status":
        return [_adapter(args, key).status() for key in dataset_ids()], 0
    if command == "discover":
        result = discover_local_datasets(args.raw_root)
        return result, 0 if result["valid"] is True else 1
    if command == "inspect-sources":
        result = inspect_sources(args.raw_root)
        return result, 0 if result["valid"] is True else 1
    if command == "profile-datasets":
        records = inventory_local_files(args.raw_root, checksums=False)
        return {
            "discovery": discover_local_datasets(args.raw_root),
            "roles": load_dataset_roles(),
            "file_count": len(records),
            "byte_size": sum(cast(int, record["byte_size"]) for record in records),
            "zero_byte_files": [
                record["relative_path"] for record in records if record["zero_byte"]
            ],
            "html_disguised_as_data": [
                record["relative_path"] for record in records if record["html_disguised_as_data"]
            ],
        }, 0
    if command == "verify-raw":
        result = validate_integrity_registry(args.raw_root)
        return result, 0 if result["valid"] is True else 1
    if command == "prepare-all" and not args.fixture:
        results = [_real_prepare(key, force=args.force) for key in dataset_ids()]
        return {"operation": command, "results": results}, 0
    if command in {"prepare-all", "validate-all"}:
        results = []
        failures = 0
        for key in dataset_ids():
            adapter = _adapter(args, key)
            result = (
                adapter.prepare(fixture=args.fixture, force=args.force)
                if command == "prepare-all"
                else adapter.validate_prepared()
            )
            results.append(result)
            if isinstance(result, dict) and (
                result.get("valid") is False or str(result.get("status", "")).startswith("BLOCKED")
            ):
                failures += 1
        return {
            "operation": command,
            "results": results,
            "failure_count": failures,
        }, 1 if failures else 0
    if command in {"validate-phase3", "phase3-status"}:
        discovery = discover_local_datasets(args.raw_root)
        sources = inspect_sources(args.raw_root)
        motifs = validate_motif_library()
        try:
            splits = validate_amlsim_splits()
        except FileNotFoundError:
            splits = {"valid": False, "issues": [{"code": "AMLSIM_SPLITS_ABSENT"}]}
        result = {"discovery": discovery, "sources": sources, "motifs": motifs, "splits": splits}
        valid = all(
            section.get("valid") is True
            for section in cast(dict[str, dict[str, object]], result).values()
        )
        return {"valid": valid, **result}, 0 if valid else 1
    if command == "list-motifs":
        library = load_motif_library()
        return {
            "schema_version": library["schema_version"],
            "risk_statement": library["risk_statement"],
            "motifs": library["motifs"],
        }, 0
    dataset_id = _dataset(args)
    if command == "prepare" and not args.fixture:
        result = _real_prepare(dataset_id, force=args.force)
        return result, 1 if str(result.get("status", "")).startswith("BLOCKED") else 0
    if command == "build-splits":
        if dataset_id == "amlsim":
            return build_amlsim_splits(force=args.force), 0
        if dataset_id in {
            "elliptic",
            "elliptic_plus_plus",
            "elliptic2",
            "ethereum_fraud",
            "yelpchi",
            "amazon_fraud_graph",
        }:
            prepared = prepare_mda_dataset(dataset_id, force=args.force)
            return {
                "dataset_id": dataset_id,
                "status": prepared.get("status"),
                "split_manifests": prepared.get("split_manifests", []),
            }, 0
        return _phase3_unavailable(
            dataset_id,
            command,
            "No validated local role-specific split builder for this dataset snapshot.",
        )
    if command == "validate-splits":
        if dataset_id == "amlsim":
            result = validate_amlsim_splits()
            return result, 0 if result["valid"] is True else 1
        if (_processed_path := Path("data/prepared") / dataset_id / "manifest.json").is_file():
            result = validate_mda_prepared(dataset_id)
            return result, 0 if result["valid"] is True else 1
        return _phase3_unavailable(
            dataset_id, command, "No generated split artifact exists for this dataset."
        )
    if command == "audit-splits":
        if dataset_id == "amlsim":
            root = Path("data_registry/split_indices/amlsim")
            reports = [
                json.loads(path.read_text(encoding="utf-8"))
                for path in sorted(root.glob("*.leakage.json"))
            ]
            valid = bool(reports) and all(report.get("passed") is True for report in reports)
            return {"dataset_id": dataset_id, "valid": valid, "reports": reports}, 0 if valid else 1
        reports = [
            json.loads(path.read_text(encoding="utf-8"))
            for path in sorted(
                (Path("data_registry/split_indices") / dataset_id).glob("*.leakage.json")
            )
        ]
        if reports:
            valid = all(report.get("passed") is True for report in reports)
            return {"dataset_id": dataset_id, "valid": valid, "reports": reports}, 0 if valid else 1
        return _phase3_unavailable(
            dataset_id, command, "No finalized split leakage audit exists for this dataset."
        )
    if command == "build-graph":
        if dataset_id == "amlsim":
            return build_amlsim_graph(force=args.force), 0
        return _phase3_unavailable(
            dataset_id,
            command,
            "The selected role is blocked, tabular-only, auxiliary, or not yet prepared.",
        )
    if command in {"inspect-graph", "validate-graph"}:
        if dataset_id == "amlsim":
            manifest_path = Path("data/prepared/amlsim/graph/manifest.json")
            graph_path = Path("data/prepared/amlsim/graph/account_transaction_graph.npz")
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            if command == "inspect-graph":
                return {"metadata_only": True, **manifest}, 0
            actual = sha256_file(graph_path)
            valid = actual == manifest["checksum"]
            return {
                "dataset_id": dataset_id,
                "graph_id": manifest["graph_id"],
                "valid": valid,
                "expected_checksum": manifest["checksum"],
                "actual_checksum": actual,
                "metadata_only": True,
                "graph_validation": manifest.get("validation", {}),
            }, 0 if valid else 1
        return _phase3_unavailable(
            dataset_id, command, "No validated prepared graph exists for this dataset."
        )
    if command == "build-structural-features":
        if dataset_id == "amlsim":
            return build_amlsim_structural_features(force=args.force), 0
        return _phase3_unavailable(
            dataset_id, command, "No validated prepared graph exists for this dataset."
        )
    if command == "build-temporal-features":
        if dataset_id == "amlsim":
            return build_amlsim_temporal_features(force=args.force), 0
        return _phase3_unavailable(
            dataset_id,
            command,
            "No validated causal event timeline is prepared for this dataset.",
        )
    if command == "detect-motifs":
        if dataset_id == "amlsim":
            return detect_amlsim_motifs(force=args.force), 0
        return _phase3_unavailable(
            dataset_id,
            command,
            "No validated motif-compatible prepared graph exists for this dataset.",
        )
    adapter = _adapter(args, dataset_id)
    if command == "describe":
        return adapter.describe(), 0
    if command == "inspect":
        return adapter.inspect(max_rows=args.max_rows, max_files=args.max_files), 0
    if command == "acquire":
        result = adapter.acquire(offline=args.offline, dry_run=args.dry_run)
        return result, 0 if result.get("outcome") == "ALREADY_LOCAL" else 2
    if command == "verify":
        result = adapter.verify_checksums()
        return result, 0 if result.get("valid") is True else 1
    if command == "extract":
        return adapter.extract(force=args.force), 0
    if command == "prepare":
        result = adapter.prepare(fixture=args.fixture, force=args.force)
        return result, 1 if str(result.get("status", "")).startswith("BLOCKED") else 0
    if command == "validate":
        project_raw = (Path(__file__).resolve().parents[3] / "data").resolve()
        mda_manifest = project_raw / "prepared" / dataset_id / "manifest.json"
        if (
            dataset_id != "amlsim"
            and args.raw_root.resolve() == project_raw
            and mda_manifest.is_file()
        ):
            result = validate_mda_prepared(dataset_id)
        else:
            result = (
                adapter.validate_prepared()
                if adapter.prepared_path.is_file()
                else adapter.validate_raw()
            )
        return result, 0 if result.get("valid") is True else 1
    if command == "stats":
        return adapter.statistics(), 0
    if command == "fingerprint":
        return adapter.fingerprint(), 0
    raise AssertionError(command)


def main(argv: list[str] | None = None) -> int:
    """Run the dataset CLI."""
    try:
        args = parser().parse_args(argv)
        result, status = execute(args)
    except (KeyError, ValueError, FileNotFoundError) as exc:
        print(json.dumps({"status": "FAILED", "error": str(exc)}, indent=2), file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return status


if __name__ == "__main__":
    raise SystemExit(main())
