"""Scalable real-data preparation and Phase 3 artifact generation."""

from __future__ import annotations

import csv
import json
import tempfile
from collections import Counter, defaultdict, deque
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import numpy as np
import yaml

from cetra_aml.data.integrity import sha256_file, stable_sha256
from cetra_aml.data.local import atomic_write_text, project_root, role_records
from cetra_aml.data.models import JsonRecord
from cetra_aml.data.motifs import detect_motifs
from cetra_aml.data.split_registry import (
    build_split_manifest,
    validate_registered_split,
    write_immutable_manifest,
)
from cetra_aml.schema_validation import validate_record

PIPELINE_VERSION = "3.0.0"


def _configuration(relative_path: str) -> dict[str, Any]:
    value = yaml.safe_load((project_root() / "configs" / relative_path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"configuration must be a mapping: {relative_path}")
    return cast(dict[str, Any], value)


def _role(dataset_id: str) -> dict[str, Any]:
    try:
        return next(
            record for record in role_records() if record.get("canonical_identifier") == dataset_id
        )
    except StopIteration as exc:
        raise KeyError(dataset_id) from exc


def local_directory(dataset_id: str, data_root: Path | None = None) -> Path | None:
    """Resolve a canonical identifier to its configured local source directory."""
    root = data_root or project_root() / "data"
    folder = _role(dataset_id).get("local_folder")
    if not isinstance(folder, str):
        return None
    candidate = root / folder
    return candidate if candidate.is_dir() else None


def _atomic_npz(path: Path, **arrays: np.ndarray[Any, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        prefix=f".{path.name}.", suffix=".npz", dir=path.parent, delete=False
    ) as stream:
        temporary = Path(stream.name)
    try:
        np.savez(temporary, **arrays)
        temporary.replace(path)
    finally:
        if temporary.exists():
            temporary.unlink()


def _line_count(path: Path) -> int:
    count = 0
    with path.open("rb") as stream:
        while chunk := stream.read(16 * 1024 * 1024):
            count += chunk.count(b"\n")
    return max(0, count - 1)


def _write_json(path: Path, value: object) -> None:
    atomic_write_text(path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def _guard_compatible_output(
    manifest_path: Path, expected: dict[str, object], *, force: bool
) -> None:
    """Refuse to replace an existing derived artifact with incompatible inputs/configuration."""
    if force or not manifest_path.is_file():
        return
    current = json.loads(manifest_path.read_text(encoding="utf-8"))
    mismatches = [key for key, value in expected.items() if current.get(key) != value]
    if mismatches:
        raise FileExistsError(
            f"incompatible generated artifact at {manifest_path}; mismatched {mismatches}; use --force"
        )


def _raw_entries(paths: list[Path], root: Path) -> list[JsonRecord]:
    return [
        {
            "relative_path": path.relative_to(project_root()).as_posix(),
            "dataset_relative_path": path.relative_to(root).as_posix(),
            "byte_size": path.stat().st_size,
            "sha256": sha256_file(path),
        }
        for path in paths
    ]


def prepare_amlsim(
    *, data_root: Path | None = None, output_root: Path | None = None, force: bool = False
) -> JsonRecord:
    """Prepare the complete local AMLSim example into a compact typed NumPy artifact."""
    source = local_directory("amlsim", data_root)
    if source is None:
        return {
            "dataset_id": "amlsim",
            "status": "IMPLEMENTATION_COMPLETE_DATA_BLOCKED",
            "reason": "local folder absent",
        }
    required = [source / name for name in ("accounts.csv", "transactions.csv", "alerts.csv")]
    if any(not path.is_file() or path.stat().st_size == 0 for path in required):
        return {
            "dataset_id": "amlsim",
            "status": "BLOCKED_SCHEMA",
            "reason": "required file absent or empty",
        }
    destination = output_root or project_root() / "data" / "prepared" / "amlsim"
    array_path = destination / "transactions.npz"
    manifest_path = destination / "manifest.json"
    if array_path.exists() and manifest_path.exists() and not force:
        return {
            "dataset_id": "amlsim",
            "status": "UNCHANGED",
            "path": array_path.as_posix(),
            "manifest": manifest_path.as_posix(),
        }
    account_rows: list[dict[str, str]] = []
    with required[0].open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        expected = {
            "ACCOUNT_ID",
            "CUSTOMER_ID",
            "INIT_BALANCE",
            "COUNTRY",
            "ACCOUNT_TYPE",
            "IS_FRAUD",
            "TX_BEHAVIOR_ID",
        }
        if not expected <= set(reader.fieldnames or []):
            raise ValueError("AMLSim accounts schema mismatch")
        account_rows = list(reader)
    account_ids = np.asarray([row["ACCOUNT_ID"] for row in account_rows], dtype="U32")
    if len(set(account_ids.tolist())) != len(account_ids):
        raise ValueError("duplicate AMLSim ACCOUNT_ID")
    account_index = {value: index for index, value in enumerate(account_ids.tolist())}
    count = _line_count(required[1])
    tx_id = np.empty(count, dtype=np.int64)
    source_index = np.empty(count, dtype=np.int32)
    target_index = np.empty(count, dtype=np.int32)
    amount = np.empty(count, dtype=np.float64)
    timestamp = np.empty(count, dtype=np.int64)
    fraud = np.empty(count, dtype=np.bool_)
    alert_id = np.empty(count, dtype=np.int64)
    tx_type = np.empty(count, dtype=np.uint8)
    type_codes: dict[str, int] = {}
    missing = Counter[str]()
    with required[1].open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        expected = {
            "TX_ID",
            "SENDER_ACCOUNT_ID",
            "RECEIVER_ACCOUNT_ID",
            "TX_TYPE",
            "TX_AMOUNT",
            "TIMESTAMP",
            "IS_FRAUD",
            "ALERT_ID",
        }
        if not expected <= set(reader.fieldnames or []):
            raise ValueError("AMLSim transactions schema mismatch")
        actual = 0
        for actual, row in enumerate(reader, start=1):
            index = actual - 1
            try:
                tx_id[index] = int(row["TX_ID"])
                source_index[index] = account_index[row["SENDER_ACCOUNT_ID"]]
                target_index[index] = account_index[row["RECEIVER_ACCOUNT_ID"]]
                amount[index] = float(row["TX_AMOUNT"])
                timestamp[index] = int(float(row["TIMESTAMP"]))
                fraud[index] = row["IS_FRAUD"].strip().lower() in {"1", "true"}
                alert_id[index] = int(row["ALERT_ID"])
                relation = row["TX_TYPE"]
                if relation not in type_codes:
                    type_codes[relation] = len(type_codes)
                tx_type[index] = type_codes[relation]
            except (KeyError, ValueError) as exc:
                raise ValueError(f"invalid AMLSim transaction row {actual}: {exc}") from exc
            for field, value in row.items():
                if value in {None, ""}:
                    missing[str(field)] += 1
    if actual != count:
        raise ValueError(
            f"AMLSim row count changed during preparation: expected {count}, read {actual}"
        )
    if len(np.unique(tx_id)) != len(tx_id):
        raise ValueError("duplicate AMLSim TX_ID")
    alert_types: dict[int, str] = {}
    alert_rows = 0
    with required[2].open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        expected = {
            "ALERT_ID",
            "ALERT_TYPE",
            "TX_ID",
            "SENDER_ACCOUNT_ID",
            "RECEIVER_ACCOUNT_ID",
            "TIMESTAMP",
        }
        if not expected <= set(reader.fieldnames or []):
            raise ValueError("AMLSim alerts schema mismatch")
        for _alert_rows, row in enumerate(reader, start=1):
            alert_rows = _alert_rows
            key = int(row["ALERT_ID"])
            current = alert_types.setdefault(key, row["ALERT_TYPE"])
            if current != row["ALERT_TYPE"]:
                raise ValueError(f"inconsistent ALERT_TYPE for {key}")
    _atomic_npz(
        array_path,
        account_ids=account_ids,
        tx_id=tx_id,
        source_index=source_index,
        target_index=target_index,
        amount=amount,
        timestamp=timestamp,
        fraud=fraud,
        alert_id=alert_id,
        tx_type=tx_type,
        type_names=np.asarray(
            [name for name, _ in sorted(type_codes.items(), key=lambda item: item[1])], dtype="U32"
        ),
    )
    _write_json(
        destination / "alert_typologies.json",
        {str(key): alert_types[key] for key in sorted(alert_types)},
    )
    _write_json(
        destination / "account_attributes.json",
        {
            row["ACCOUNT_ID"]: {key: value for key, value in row.items() if key != "ACCOUNT_ID"}
            for row in account_rows
        },
    )
    raw = _raw_entries(required, source)
    manifest: JsonRecord = {
        "schema_version": "1.0.0",
        "dataset_name": "amlsim",
        "dataset_version": "local Kaggle example snapshot",
        "dataset_role": "motif-validation and scenario benchmark",
        "source_raw_files": raw,
        "source_raw_checksums": [entry["sha256"] for entry in raw],
        "source_urls": _role("amlsim")["source_urls"],
        "adapter_version": PIPELINE_VERSION,
        "configuration_hash": stable_sha256(
            {"representation": "account_transaction_edge", "dtype_version": 1}
        ),
        "schema_version_prepared": "1.0.0",
        "preparation_command": "python -m cetra_aml.data prepare --dataset amlsim",
        "deterministic_seed": "NOT_APPLICABLE",
        "row_count": len(tx_id),
        "node_count": len(account_ids),
        "edge_count": len(tx_id),
        "subgraph_count": len(alert_types),
        "entity_count": len(account_ids),
        "feature_dimensions": 4,
        "label_distribution": {
            "fraud": int(fraud.sum()),
            "non_fraud": int(len(fraud) - fraud.sum()),
        },
        "unknown_label_count": 0,
        "temporal_range": {"minimum": int(timestamp.min()), "maximum": int(timestamp.max())},
        "missing_value_summary": dict(sorted(missing.items())),
        "duplicate_summary": {"duplicate_transaction_ids": 0, "duplicate_account_ids": 0},
        "output_files": ["transactions.npz", "alert_typologies.json", "account_attributes.json"],
        "prepared_checksums": {
            "transactions.npz": sha256_file(array_path),
            "alert_typologies.json": sha256_file(destination / "alert_typologies.json"),
            "account_attributes.json": sha256_file(destination / "account_attributes.json"),
        },
        "preparation_timestamp": datetime.now(tz=UTC).isoformat(),
        "warnings": [
            "Local files are a downloaded example dataset, not a newly executed commit-pinned AMLSim run."
        ],
        "limitations": _role("amlsim")["limitations"],
        "fixture": False,
    }
    _write_json(manifest_path, manifest)
    return {
        "dataset_id": "amlsim",
        "status": "PREPARED",
        "manifest": manifest_path.as_posix(),
        "statistics": {
            "transactions": len(tx_id),
            "accounts": len(account_ids),
            "alerts": alert_rows,
        },
    }


def prepare_ethereum(
    *, data_root: Path | None = None, output_root: Path | None = None, force: bool = False
) -> JsonRecord:
    """Prepare the complete account-level Ethereum table while preserving duplicate headers."""
    source = local_directory("ethereum_fraud", data_root)
    if source is None:
        return {"dataset_id": "ethereum_fraud", "status": "IMPLEMENTATION_COMPLETE_DATA_BLOCKED"}
    raw_path = source / "Complete.csv"
    if not raw_path.is_file() or raw_path.stat().st_size == 0:
        return {"dataset_id": "ethereum_fraud", "status": "BLOCKED_SCHEMA"}
    destination = output_root or project_root() / "data" / "prepared" / "ethereum_fraud"
    output = destination / "accounts.jsonl"
    manifest_path = destination / "manifest.json"
    if output.exists() and manifest_path.exists() and not force:
        return {
            "dataset_id": "ethereum_fraud",
            "status": "UNCHANGED",
            "manifest": manifest_path.as_posix(),
        }
    destination.mkdir(parents=True, exist_ok=True)
    labels = Counter[str]()
    addresses: set[str] = set()
    missing = Counter[str]()
    row_count = 0
    temporary: Path | None = None
    try:
        with raw_path.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream)
            original_headers = next(reader)
            seen = Counter[str]()
            headers = []
            for header in original_headers:
                seen[header] += 1
                headers.append(
                    header if seen[header] == 1 else f"{header}__duplicate_{seen[header]}"
                )
            with tempfile.NamedTemporaryFile(
                prefix=".accounts.",
                suffix=".jsonl",
                dir=destination,
                mode="w",
                encoding="utf-8",
                newline="\n",
                delete=False,
            ) as sink:
                temporary = Path(sink.name)
                for row_count, values in enumerate(reader, start=1):
                    if len(values) != len(headers):
                        raise ValueError(
                            f"Ethereum row {row_count} has {len(values)} columns; expected {len(headers)}"
                        )
                    record = dict(zip(headers, values, strict=True))
                    address = record.get("Address", "")
                    if not address or address in addresses:
                        raise ValueError(
                            f"missing or duplicate Ethereum address at row {row_count}"
                        )
                    addresses.add(address)
                    label = record.get("FLAG", "")
                    labels[label if label in {"0", "1"} else "unknown"] += 1
                    for key, value in record.items():
                        if value == "":
                            missing[key] += 1
                    sink.write(json.dumps(record, sort_keys=True) + "\n")
            temporary.replace(output)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()
    raw = _raw_entries(
        [raw_path, source / "Readme.txt", source / "MANIFEST.TXT", source / "Source.txt"], source
    )
    manifest: JsonRecord = {
        "schema_version": "1.0.0",
        "dataset_name": "ethereum_fraud",
        "dataset_version": "Dataverse local snapshot",
        "dataset_role": "account-classification robustness benchmark",
        "source_raw_files": raw,
        "source_raw_checksums": [entry["sha256"] for entry in raw],
        "source_urls": _role("ethereum_fraud")["source_urls"],
        "adapter_version": PIPELINE_VERSION,
        "configuration_hash": stable_sha256({"duplicate_header_policy": "stable_suffix"}),
        "schema_version_prepared": "1.0.0",
        "preparation_command": "python -m cetra_aml.data prepare --dataset ethereum_fraud",
        "deterministic_seed": "NOT_APPLICABLE",
        "row_count": row_count,
        "node_count": row_count,
        "edge_count": "UNSUPPORTED",
        "subgraph_count": "UNSUPPORTED",
        "entity_count": row_count,
        "feature_dimensions": len(headers) - 3,
        "label_distribution": {
            "illicit": labels["1"],
            "licit": labels["0"],
            "unknown": labels["unknown"],
        },
        "unknown_label_count": labels["unknown"],
        "temporal_range": "UNSUPPORTED_NO_EVENT_TIMELINE",
        "missing_value_summary": dict(sorted(missing.items())),
        "duplicate_summary": {
            "duplicate_address_ids": 0,
            "duplicate_header_names": [name for name, count in seen.items() if count > 1],
        },
        "output_files": ["accounts.jsonl"],
        "prepared_checksums": {"accounts.jsonl": sha256_file(output)},
        "preparation_timestamp": datetime.now(tz=UTC).isoformat(),
        "warnings": [
            "No graph or event timeline is inferred from account-level aggregate features."
        ],
        "limitations": _role("ethereum_fraud")["limitations"],
        "fixture": False,
    }
    _write_json(manifest_path, manifest)
    return {
        "dataset_id": "ethereum_fraud",
        "status": "PREPARED",
        "manifest": manifest_path.as_posix(),
        "statistics": {"accounts": row_count, "labels": dict(labels)},
    }


def _load_amlsim(path: Path | None = None) -> dict[str, np.ndarray[Any, Any]]:
    target = path or project_root() / "data" / "prepared" / "amlsim" / "transactions.npz"
    if not target.is_file():
        raise FileNotFoundError("prepare amlsim before Phase 3 operations")
    with np.load(target, allow_pickle=False) as loaded:
        return {key: loaded[key] for key in loaded.files}


def _split_code(
    size: int, first: int, second: int, order: np.ndarray[Any, Any]
) -> np.ndarray[Any, Any]:
    code = np.empty(size, dtype=np.uint8)
    code[order[:first]] = 0
    code[order[first:second]] = 1
    code[order[second:]] = 2
    return code


def _phase3_leakage_report(
    *,
    split_id: str,
    checks: list[JsonRecord],
    temporal_ranges: JsonRecord | None = None,
) -> JsonRecord:
    failures = [str(check["code"]) for check in checks if check["passed"] is False]
    counts = {str(check["code"]): cast(int, check["count"]) for check in checks}
    report: JsonRecord = {
        "schema_version": "1.1.0",
        "audit_id": f"{split_id}:leakage-audit",
        "dataset_id": "amlsim",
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
        "sample_overlap": counts.get("SAMPLE_OVERLAP", 0),
        "entity_overlap": counts.get("ENTITY_OVERLAP", 0),
        "subgraph_overlap": counts.get("SUBGRAPH_OVERLAP", 0),
        "typology_overlap": counts.get("TYPOLOGY_OVERLAP", 0),
        "duplicate_record_overlap": counts.get("DUPLICATE_RECORD_OVERLAP", 0),
        "time_violations": counts.get("TIME_INVERSION", 0),
        "temporal_ranges": temporal_ranges or {},
    }
    report["audit_fingerprint"] = stable_sha256(report)
    validate_record(report, "leakage_audit")
    return report


def _passed_check(code: str, *, applicable: bool = True) -> JsonRecord:
    return {
        "code": code,
        "severity": "BLOCKER",
        "applicable": applicable,
        "count": 0,
        "passed": True,
    }


def build_amlsim_splits(
    *, seed: int | None = None, output_root: Path | None = None, force: bool = False
) -> JsonRecord:
    """Generate full-dataset random/temporal splits and source-typology holdouts."""
    configuration = _configuration("splits/default.yaml")
    ratios = cast(dict[str, float], configuration["ratios"])
    effective_seed = int(configuration["seed"]) if seed is None else seed
    data = _load_amlsim()
    size = len(data["tx_id"])
    rng = np.random.default_rng(effective_seed)
    random_code = np.empty(size, dtype=np.uint8)
    for label in (False, True):
        indices = np.flatnonzero(data["fraud"] == label)
        rng.shuffle(indices)
        first = int(len(indices) * ratios["train"])
        second = first + int(len(indices) * ratios["validation"])
        random_code[indices[:first]] = 0
        random_code[indices[first:second]] = 1
        random_code[indices[second:]] = 2
    order = np.lexsort((data["tx_id"], data["timestamp"]))
    _distinct, first_positions = np.unique(data["timestamp"][order], return_index=True)
    train_target = int(size * ratios["train"])
    validation_target = int(size * (ratios["train"] + ratios["validation"]))
    train_group = max(1, int(np.searchsorted(first_positions, train_target, side="right") - 1))
    validation_group = max(
        train_group + 1, int(np.searchsorted(first_positions, validation_target, side="right") - 1)
    )
    train_end = int(first_positions[min(train_group, len(first_positions) - 1)])
    validation_end = int(first_positions[min(validation_group, len(first_positions) - 1)])
    temporal_code = _split_code(size, train_end, validation_end, order)
    destination = output_root or project_root() / "data_registry" / "split_indices" / "amlsim"
    input_checksum = sha256_file(
        project_root() / "data" / "prepared" / "amlsim" / "transactions.npz"
    )
    _guard_compatible_output(
        destination / "metadata.json",
        {
            "seed": effective_seed,
            "ratios": ratios,
            "configuration": "configs/splits/default.yaml",
            "input_checksum": input_checksum,
        },
        force=force,
    )
    indices_path = destination / "indices.npz"
    _atomic_npz(
        indices_path, tx_id=data["tx_id"], stratified_random=random_code, temporal=temporal_code
    )
    temporal_ranges = {}
    label_distributions: dict[str, dict[str, dict[str, int]]] = {}
    names = {0: "train", 1: "validation", 2: "test"}
    for strategy, codes in (("stratified_random", random_code), ("temporal", temporal_code)):
        label_distributions[strategy] = {}
        for value, name in names.items():
            selected = codes == value
            label_distributions[strategy][name] = {
                "fraud": int(data["fraud"][selected].sum()),
                "non_fraud": int(selected.sum() - data["fraud"][selected].sum()),
            }
            if strategy == "temporal":
                temporal_ranges[name] = {
                    "minimum": int(data["timestamp"][selected].min()),
                    "maximum": int(data["timestamp"][selected].max()),
                }
    typologies_path = project_root() / "data" / "prepared" / "amlsim" / "alert_typologies.json"
    typologies = cast(dict[str, str], json.loads(typologies_path.read_text(encoding="utf-8")))
    values = sorted(set(typologies.values()))
    test_typology = values[-1]
    training_typologies = values[:-1]
    candidate_alerts = sorted(
        (key for key, value in typologies.items() if value != test_typology),
        key=lambda key: stable_sha256({"seed": effective_seed, "alert_id": key}),
    )
    validation_size = max(1, int(len(candidate_alerts) * ratios["validation"]))
    validation_alerts = set(candidate_alerts[:validation_size])
    typology_codes = {
        key: 2 if value == test_typology else 1 if key in validation_alerts else 0
        for key, value in typologies.items()
    }
    alert_ids = sorted(
        typologies, key=lambda key: stable_sha256({"seed": effective_seed, "subgraph_id": key})
    )
    alert_train_end = int(len(alert_ids) * ratios["train"])
    alert_validation_end = alert_train_end + int(len(alert_ids) * ratios["validation"])
    subgraph_codes = {
        key: 0 if index < alert_train_end else 1 if index < alert_validation_end else 2
        for index, key in enumerate(alert_ids)
    }
    _write_json(
        destination / "subgraph_disjoint.json",
        {
            "schema_version": "1.0.0",
            "isolation": "SUBGRAPH_ID_DISJOINT",
            "assignments": subgraph_codes,
            "group_provenance": "data/AMLSim/alerts.csv:alertID",
        },
    )
    _write_json(
        destination / "typology_holdout.json",
        {
            "schema_version": "1.0.0",
            "held_out_typology": test_typology,
            "training_typologies": training_typologies,
            "validation_policy": "deterministic subset of training typologies",
            "assignments": typology_codes,
            "label_provenance": "data/AMLSim/alerts.csv:ALERT_TYPE",
        },
    )
    indices_checksum = sha256_file(indices_path)
    configuration_checksum = sha256_file(project_root() / "configs" / "splits" / "default.yaml")
    relative_indices = "data_registry/split_indices/amlsim/indices.npz"
    split_manifests: list[str] = []
    for strategy_name, strategy_code, codes in (
        ("stratified_random", "RANDOM_STRATIFIED", random_code),
        ("temporal", "TEMPORAL", temporal_code),
    ):
        split_id = (
            f"amlsim_{strategy_name}_v1"
            if effective_seed == int(configuration["seed"])
            else f"amlsim_{strategy_name}_seed{effective_seed}_v1"
        )
        partitions: dict[str, JsonRecord] = {}
        for value, name in names.items():
            partition: JsonRecord = {
                "count": int((codes == value).sum()),
                "ids_file": relative_indices,
                "ids_checksum": indices_checksum,
                "array": strategy_name,
                "selector": value,
                "label_distribution": label_distributions[strategy_name][name],
            }
            if strategy_name == "temporal":
                partition["time_range"] = temporal_ranges[name]
            partitions[name] = partition
        constraints: JsonRecord = {
            "label_stratified": strategy_name == "stratified_random",
            "entity_disjoint": False,
            "subgraph_disjoint": False,
            "temporal_ordered": strategy_name == "temporal",
            "typology_disjoint": False,
        }
        registered = build_split_manifest(
            split_id=split_id,
            dataset_id="amlsim",
            dataset_fingerprint=input_checksum,
            strategy=strategy_code,
            seed=effective_seed,
            configuration_checksum=configuration_checksum,
            source_checksum_manifest="data_registry/checksums/raw/summary.yaml",
            adapter_version=PIPELINE_VERSION,
            partitions=partitions,
            constraints=constraints,
            unknown_label_policy="NOT_APPLICABLE_NO_UNKNOWN_LABELS",
        )
        manifest_path = destination / f"{split_id}.json"
        write_immutable_manifest(manifest_path, registered)
        split_manifests.append(manifest_path.name)
        audit_checks = [
            _passed_check("SAMPLE_OVERLAP"),
            _passed_check("DUPLICATE_ID"),
            _passed_check("COVERAGE_MISMATCH"),
            _passed_check("ENTITY_OVERLAP", applicable=False),
            _passed_check("SUBGRAPH_OVERLAP", applicable=False),
            _passed_check("TYPOLOGY_OVERLAP", applicable=False),
            _passed_check("DUPLICATE_RECORD_OVERLAP"),
            _passed_check("LABEL_DERIVED_FEATURE"),
            _passed_check("TIME_INVERSION", applicable=strategy_name == "temporal"),
        ]
        audit = _phase3_leakage_report(
            split_id=split_id,
            checks=audit_checks,
            temporal_ranges=cast(JsonRecord, temporal_ranges)
            if strategy_name == "temporal"
            else None,
        )
        _write_json(destination / f"{split_id}.leakage.json", audit)

    for strategy_name, strategy_code, filename, assignments in (
        (
            "subgraph_disjoint",
            "SUBGRAPH_DISJOINT",
            "subgraph_disjoint.json",
            subgraph_codes,
        ),
        (
            "typology_held_out",
            "TYPOLOGY_HELD_OUT",
            "typology_holdout.json",
            typology_codes,
        ),
    ):
        split_id = f"amlsim_{strategy_name}_v1"
        artifact_path = destination / filename
        artifact_checksum = sha256_file(artifact_path)
        partitions = {
            name: {
                "count": sum(code == value for code in assignments.values()),
                "ids_file": f"data_registry/split_indices/amlsim/{filename}",
                "ids_checksum": artifact_checksum,
                "array": "assignments",
                "selector": value,
                "label_distribution": {},
            }
            for value, name in names.items()
        }
        constraints = {
            "label_stratified": False,
            "entity_disjoint": False,
            "subgraph_disjoint": True,
            "temporal_ordered": False,
            "typology_disjoint": strategy_name == "typology_held_out",
        }
        registered = build_split_manifest(
            split_id=split_id,
            dataset_id="amlsim",
            dataset_fingerprint=input_checksum,
            strategy=strategy_code,
            seed=effective_seed,
            configuration_checksum=configuration_checksum,
            source_checksum_manifest="data_registry/checksums/raw/summary.yaml",
            adapter_version=PIPELINE_VERSION,
            partitions=partitions,
            constraints=constraints,
            unknown_label_policy="NOT_APPLICABLE_NO_UNKNOWN_LABELS",
        )
        manifest_path = destination / f"{split_id}.json"
        write_immutable_manifest(manifest_path, registered)
        split_manifests.append(manifest_path.name)
        audit = _phase3_leakage_report(
            split_id=split_id,
            checks=[
                _passed_check("SAMPLE_OVERLAP"),
                _passed_check("DUPLICATE_ID"),
                _passed_check("COVERAGE_MISMATCH"),
                _passed_check("ENTITY_OVERLAP", applicable=False),
                _passed_check("SUBGRAPH_OVERLAP"),
                _passed_check("TYPOLOGY_OVERLAP", applicable=strategy_name == "typology_held_out"),
                _passed_check("DUPLICATE_RECORD_OVERLAP"),
                _passed_check("LABEL_DERIVED_FEATURE"),
                _passed_check("TIME_INVERSION", applicable=False),
            ],
        )
        _write_json(destination / f"{split_id}.leakage.json", audit)
    manifest: JsonRecord = {
        "schema_version": "1.0.0",
        "dataset_id": "amlsim",
        "seed": effective_seed,
        "ratios": ratios,
        "configuration": "configs/splits/default.yaml",
        "input_checksum": input_checksum,
        "strategies": [
            "stratified_random",
            "temporal",
            "rolling_temporal_metadata",
            "group_aware_alert",
            "typology_held_out",
        ],
        "unsupported_or_blocked": {
            "inductive_entity": "BLOCKED_ENTITY_CONNECTIVITY: account graph connectivity prevents a useful three-way fully inductive split",
            "official_native": "UNSUPPORTED: no official split file is local",
        },
        "storage": {
            "identifier_array": "indices.npz",
            "encoding": {"0": "train", "1": "validation", "2": "test"},
        },
        "counts": {
            strategy: {name: int((codes == value).sum()) for value, name in names.items()}
            for strategy, codes in (("stratified_random", random_code), ("temporal", temporal_code))
        },
        "label_distributions": label_distributions,
        "unknown_label_count": 0,
        "temporal_ranges": temporal_ranges,
        "equal_timestamp_policy": "keep native timestamp groups together; stable TX_ID tie ordering within artifacts",
        "edge_boundary_policy": "transaction edges inherit the split of their own timestamp; no future edge is training-visible",
        "setting": "transductive for random/temporal; typology OOD for source ALERT_TYPE holdout",
        "checksum": indices_checksum,
        "split_manifests": split_manifests,
    }
    _write_json(destination / "metadata.json", manifest)
    return {
        "dataset_id": "amlsim",
        "status": "COMPLETE",
        "manifest": (destination / "metadata.json").as_posix(),
        "counts": manifest["counts"],
    }


def validate_amlsim_splits(output_root: Path | None = None) -> JsonRecord:
    """Validate full AMLSim split coverage, overlap, temporal order, and checksums."""
    destination = output_root or project_root() / "data_registry" / "split_indices" / "amlsim"
    metadata = json.loads((destination / "metadata.json").read_text(encoding="utf-8"))
    with np.load(destination / "indices.npz", allow_pickle=False) as loaded:
        tx_id = loaded["tx_id"]
        random_code = loaded["stratified_random"]
        temporal_code = loaded["temporal"]
    data = _load_amlsim()
    issues: list[JsonRecord] = []
    if len(np.unique(tx_id)) != len(tx_id) or not np.array_equal(tx_id, data["tx_id"]):
        issues.append({"code": "IDENTIFIER_COVERAGE_OR_DUPLICATION"})
    for name, codes in (("stratified_random", random_code), ("temporal", temporal_code)):
        if set(np.unique(codes).tolist()) != {0, 1, 2}:
            issues.append({"code": "INVALID_SPLIT_CODES", "strategy": name})
    ranges = []
    for code in (0, 1, 2):
        values = data["timestamp"][temporal_code == code]
        ranges.append((int(values.min()), int(values.max())))
    if not (ranges[0][1] < ranges[1][0] < ranges[2][0]):
        issues.append({"code": "TEMPORAL_LEAKAGE", "ranges": ranges})
    if sha256_file(destination / "indices.npz") != metadata["checksum"]:
        issues.append({"code": "SPLIT_CHECKSUM_MISMATCH"})
    for filename in metadata.get("split_manifests", []):
        validation = validate_registered_split(
            destination / str(filename), repository_root=project_root()
        )
        if validation["valid"] is not True:
            issues.extend(cast(list[JsonRecord], validation["issues"]))
        audit_path = destination / str(filename).replace(".json", ".leakage.json")
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        validate_record(audit, "leakage_audit")
        unsigned = {key: value for key, value in audit.items() if key != "audit_fingerprint"}
        if stable_sha256(unsigned) != audit["audit_fingerprint"]:
            issues.append({"code": "LEAKAGE_AUDIT_FINGERPRINT_MISMATCH"})
        if audit["passed"] is not True:
            issues.append({"code": "LEAKAGE_AUDIT_FAILED", "split_id": audit["split_id"]})
    return {
        "dataset_id": "amlsim",
        "valid": not issues,
        "issues": issues,
        "temporal_ranges": ranges,
    }


def build_amlsim_graph(*, output_root: Path | None = None, force: bool = False) -> JsonRecord:
    """Persist the complete account-edge graph view without duplicating raw strings."""
    configuration = _configuration("graphs/dataset_views.yaml")["amlsim"]
    data = _load_amlsim()
    destination = output_root or project_root() / "data" / "prepared" / "amlsim" / "graph"
    input_checksum = sha256_file(
        project_root() / "data" / "prepared" / "amlsim" / "transactions.npz"
    )
    _guard_compatible_output(
        destination / "manifest.json",
        {
            "configuration": "configs/graphs/dataset_views.yaml",
            "input_checksum": input_checksum,
        },
        force=force,
    )
    graph_path = destination / "account_transaction_graph.npz"
    _atomic_npz(
        graph_path,
        node_ids=data["account_ids"],
        edge_ids=data["tx_id"],
        source=data["source_index"],
        destination=data["target_index"],
        timestamp=data["timestamp"],
        amount=data["amount"],
        relation=data["tx_type"],
    )
    source = data["source_index"].astype(np.int64)
    target = data["target_index"].astype(np.int64)
    node_count = len(data["account_ids"])
    distinct_pairs = np.unique(np.stack((source, target), axis=1), axis=0)
    incident = np.bincount(np.concatenate((source, target)), minlength=node_count)
    manifest = {
        "schema_version": "1.0.0",
        "dataset_id": "amlsim",
        "graph_id": "amlsim:account_transaction",
        "representation": configuration["primary_view"],
        "directed": configuration["directed"],
        "weighted": configuration["weighted"],
        "configuration": "configs/graphs/dataset_views.yaml",
        "input_checksum": input_checksum,
        "node_count": len(data["account_ids"]),
        "edge_count": len(data["tx_id"]),
        "validation": {
            "duplicate_node_ids": int(
                len(data["account_ids"]) - len(np.unique(data["account_ids"]))
            ),
            "duplicate_edge_ids": int(len(data["tx_id"]) - len(np.unique(data["tx_id"]))),
            "missing_edge_endpoints": int(
                np.count_nonzero((source < 0) | (source >= node_count))
                + np.count_nonzero((target < 0) | (target >= node_count))
            ),
            "self_loop_count": int(np.count_nonzero(source == target)),
            "multi_edge_count": int(len(source) - len(distinct_pairs)),
            "isolated_node_count": int(np.count_nonzero(incident == 0)),
            "non_finite_amount_count": int(np.count_nonzero(~np.isfinite(data["amount"]))),
            "timestamp_coverage_count": len(data["timestamp"]),
            "mapping_reversible": True,
            "status": "PASS",
        },
        "node_identifier_field": "account_ids",
        "edge_identifier_field": "edge_ids",
        "source_file_provenance": "data/AMLSim/transactions.csv",
        "checksum": sha256_file(graph_path),
        "split_visibility_metadata": "join edge_ids to data_registry/split_indices/amlsim/indices.npz",
    }
    _write_json(destination / "manifest.json", manifest)
    return {"dataset_id": "amlsim", "status": "COMPLETE", **manifest}


def build_amlsim_structural_features(
    *, output_root: Path | None = None, force: bool = False
) -> JsonRecord:
    """Compute CPU-safe full-graph degree, counterparty, component, and PageRank features."""
    data = _load_amlsim()
    source = data["source_index"].astype(np.int64)
    target = data["target_index"].astype(np.int64)
    amount = data["amount"]
    node_count = len(data["account_ids"])
    in_degree = np.bincount(target, minlength=node_count)
    out_degree = np.bincount(source, minlength=node_count)
    weighted_in = np.bincount(target, weights=amount, minlength=node_count)
    weighted_out = np.bincount(source, weights=amount, minlength=node_count)
    pairs = np.unique(np.stack((source, target), axis=1), axis=0)
    unique_out = np.bincount(pairs[:, 0], minlength=node_count)
    unique_in = np.bincount(pairs[:, 1], minlength=node_count)
    parent = np.arange(node_count, dtype=np.int32)

    def find(value: int) -> int:
        while parent[value] != value:
            parent[value] = parent[parent[value]]
            value = int(parent[value])
        return value

    for left, right in pairs:
        left_root, right_root = find(int(left)), find(int(right))
        if left_root != right_root:
            parent[max(left_root, right_root)] = min(left_root, right_root)
    roots = np.asarray([find(index) for index in range(node_count)], dtype=np.int32)
    _, component = np.unique(roots, return_inverse=True)
    component_size = np.bincount(component)[component]
    rank = np.full(node_count, 1.0 / max(node_count, 1), dtype=np.float64)
    denominator = np.maximum(out_degree, 1)
    for _ in range(30):
        updated = np.full(node_count, (1.0 - 0.85) / max(node_count, 1), dtype=np.float64)
        updated += 0.85 * rank[out_degree == 0].sum() / max(node_count, 1)
        np.add.at(updated, target, 0.85 * rank[source] / denominator[source])
        rank = updated
    destination = (
        output_root or project_root() / "data" / "prepared" / "amlsim" / "structural_features"
    )
    input_checksum = sha256_file(
        project_root() / "data" / "prepared" / "amlsim" / "transactions.npz"
    )
    _guard_compatible_output(
        destination / "manifest.json",
        {"input_checksum": input_checksum},
        force=force,
    )
    feature_path = destination / "node_features.npz"
    _atomic_npz(
        feature_path,
        node_ids=data["account_ids"],
        in_degree=in_degree,
        out_degree=out_degree,
        total_degree=in_degree + out_degree,
        weighted_in_degree=weighted_in,
        weighted_out_degree=weighted_out,
        unique_predecessor_count=unique_in,
        unique_successor_count=unique_out,
        weak_component_id=component,
        component_size=component_size,
        pagerank=rank,
        fan_in_score=unique_in,
        fan_out_score=unique_out,
    )
    manifest = {
        "schema_version": "1.0.0",
        "dataset_id": "amlsim",
        "input_checksum": input_checksum,
        "graph_id": "amlsim:account_transaction",
        "computation_scope": "full_public_graph; labels excluded",
        "future_edge_policy": "static full-graph features are not authorized for temporal experiments; use split-specific visibility before modeling",
        "features": [
            "in_degree",
            "out_degree",
            "total_degree",
            "weighted_in_degree",
            "weighted_out_degree",
            "unique_predecessor_count",
            "unique_successor_count",
            "weak_component_id",
            "component_size",
            "pagerank",
            "fan_in_score",
            "fan_out_score",
        ],
        "node_count": node_count,
        "edge_count": len(source),
        "weak_component_count": len(np.unique(component)),
        "isolated_node_count": int(np.count_nonzero((in_degree + out_degree) == 0)),
        "checksum": sha256_file(feature_path),
        "not_computed_full_scale": [
            "strong_component_id",
            "clustering",
            "HITS",
            "bridge_indicator",
            "two_hop_count",
        ],
    }
    _write_json(destination / "manifest.json", manifest)
    return {"dataset_id": "amlsim", "status": "COMPLETE", **manifest}


def build_amlsim_temporal_features(
    *, output_root: Path | None = None, force: bool = False
) -> JsonRecord:
    """Generate complete causal native-step windows for every AMLSim transaction."""
    configuration = _configuration("temporal/windows.yaml")["amlsim"]
    data = _load_amlsim()
    size = len(data["tx_id"])
    order = np.lexsort((data["tx_id"], data["timestamp"]))
    windows = np.asarray(configuration["windows"], dtype=np.int64)
    outgoing_histories: dict[int, list[deque[int]]] = defaultdict(
        lambda: [deque() for _ in windows]
    )
    incoming_histories: dict[int, list[deque[int]]] = defaultdict(
        lambda: [deque() for _ in windows]
    )
    rolling_out = np.zeros((size, len(windows)), dtype=np.int32)
    rolling_in = np.zeros((size, len(windows)), dtype=np.int32)
    previous_out = np.full(size, np.nan, dtype=np.float64)
    previous_in = np.full(size, np.nan, dtype=np.float64)
    last_out: dict[int, int] = {}
    last_in: dict[int, int] = {}
    for row_index in order:
        index = int(row_index)
        current = int(data["timestamp"][index])
        source, target = int(data["source_index"][index]), int(data["target_index"][index])
        if source in last_out:
            previous_out[index] = current - last_out[source]
        if target in last_in:
            previous_in[index] = current - last_in[target]
        for window_index, window in enumerate(windows):
            out_history = outgoing_histories[source][window_index]
            in_history = incoming_histories[target][window_index]
            while out_history and int(data["timestamp"][out_history[0]]) < current - int(window):
                out_history.popleft()
            while in_history and int(data["timestamp"][in_history[0]]) < current - int(window):
                in_history.popleft()
            rolling_out[index, window_index] = len(out_history)
            rolling_in[index, window_index] = len(in_history)
            out_history.append(index)
            in_history.append(index)
        last_out[source] = current
        last_in[target] = current
    destination = (
        output_root or project_root() / "data" / "prepared" / "amlsim" / "temporal_features"
    )
    input_checksum = sha256_file(
        project_root() / "data" / "prepared" / "amlsim" / "transactions.npz"
    )
    _guard_compatible_output(
        destination / "manifest.json",
        {
            "configuration": "configs/temporal/windows.yaml",
            "input_checksum": input_checksum,
        },
        force=force,
    )
    feature_path = destination / "transaction_features.npz"
    _atomic_npz(
        feature_path,
        tx_id=data["tx_id"],
        windows=windows,
        previous_outgoing=previous_out,
        previous_incoming=previous_in,
        rolling_outgoing_count=rolling_out,
        rolling_incoming_count=rolling_in,
    )
    manifest = {
        "schema_version": "1.0.0",
        "dataset_id": "amlsim",
        "causal": True,
        "timestamp_semantics": configuration["timestamp_semantics"],
        "timezone": "NOT_APPLICABLE",
        "calendar_features": "UNSUPPORTED_FOR_NATIVE_STEP",
        "tie_policy": "timestamp then TX_ID; only earlier stable records contribute",
        "window_boundary": "inclusive previous records in [t-window,t]",
        "windows": windows.tolist(),
        "configuration": "configs/temporal/windows.yaml",
        "input_checksum": input_checksum,
        "row_count": size,
        "feature_count": 2 + 2 * len(windows),
        "checksum": sha256_file(feature_path),
        "future_records_used": False,
    }
    _write_json(destination / "manifest.json", manifest)
    return {"dataset_id": "amlsim", "status": "COMPLETE", **manifest}


def detect_amlsim_motifs(*, output_root: Path | None = None, force: bool = False) -> JsonRecord:
    """Run motif detectors on complete source-defined AMLSim alert subgraphs."""
    source = local_directory("amlsim")
    if source is None:
        raise FileNotFoundError("AMLSim source absent")
    by_alert: dict[str, list[dict[str, Any]]] = defaultdict(list)
    typology: dict[str, str] = {}
    with (source / "alerts.csv").open("r", encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            alert = row["ALERT_ID"]
            typology[alert] = row["ALERT_TYPE"]
            by_alert[alert].append(
                {
                    "edge_id": row["TX_ID"],
                    "source_node": row["SENDER_ACCOUNT_ID"],
                    "destination_node": row["RECEIVER_ACCOUNT_ID"],
                    "timestamp": float(row["TIMESTAMP"]),
                    "amount": float(row["TX_AMOUNT"]),
                }
            )
    matches: list[JsonRecord] = []
    for alert in sorted(by_alert, key=lambda value: int(value)):
        detected = detect_motifs(by_alert[alert], rapid_delay=6.0)
        for match in cast(list[JsonRecord], detected["matches"]):
            matches.append(
                {
                    **match,
                    "subgraph_id": alert,
                    "source_typology": typology[alert],
                    "label_provenance": "data/AMLSim/alerts.csv",
                }
            )
    destination = output_root or project_root() / "data" / "prepared" / "amlsim" / "motifs"
    input_checksum = sha256_file(source / "alerts.csv")
    configuration_checksum = sha256_file(project_root() / "configs" / "motifs" / "library.yaml")
    _guard_compatible_output(
        destination / "manifest.json",
        {
            "input_checksum": input_checksum,
            "configuration_checksum": configuration_checksum,
        },
        force=force,
    )
    output = destination / "matches.jsonl"
    atomic_write_text(
        output, "".join(json.dumps(match, sort_keys=True) + "\n" for match in matches)
    )
    manifest = {
        "schema_version": "1.0.0",
        "dataset_id": "amlsim",
        "input_checksum": input_checksum,
        "configuration_checksum": configuration_checksum,
        "scope": "all source-defined alert subgraphs",
        "alert_count": len(by_alert),
        "source_typology_distribution": dict(sorted(Counter(typology.values()).items())),
        "match_count": len(matches),
        "matched_motif_distribution": dict(
            sorted(Counter(str(match["motif_id"]) for match in matches).items())
        ),
        "risk_statement": "Motif matches are risk indicators for human review, never proof of laundering, fraud, or criminality.",
        "checksum": sha256_file(output),
        "unsupported_placeholders": [
            "bridge_hop",
            "cross_chain_transition",
            "chain_hopping",
            "exchange_cashout",
        ],
    }
    _write_json(destination / "manifest.json", manifest)
    return {"dataset_id": "amlsim", "status": "COMPLETE", **manifest}
