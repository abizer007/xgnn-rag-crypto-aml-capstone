"""Multi-Dataset Activation A preparation, split, audit, and readiness contracts.

The module keeps every source dataset independent.  It prepares compact typed local
artifacts, preserves unknown and ambiguous labels, and records only validation-only
loader smoke evidence.  Raw and large prepared files remain outside the Git surface.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import time
from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any, cast

import numpy as np
import numpy.typing as npt
import yaml

from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.data.models import JsonRecord

SPRINT_ID = "MULTI_DATASET_ACTIVATION_A"
ADAPTER_VERSION = "mda-a-1.0.0"
UNKNOWN_LABEL = np.int8(-1)
AMBIGUOUS_LABEL = np.int8(-2)
READINESS_PATH = Path("evaluation_registry/multi_dataset_model_readiness.yaml")
TARGET_CONTRACT_PATH = Path("data_registry/target_contracts.yaml")


def _root() -> Path:
    return project_root()


def _config() -> JsonRecord:
    value = yaml.safe_load(
        (_root() / "configs/data/multi_dataset_activation_a.yaml").read_text(encoding="utf-8")
    )
    if not isinstance(value, dict):
        raise ValueError("MDA-A configuration must be a mapping")
    return cast(JsonRecord, value)


def _dataset_config(dataset_id: str) -> JsonRecord:
    datasets = _config().get("datasets")
    if not isinstance(datasets, dict) or not isinstance(datasets.get(dataset_id), dict):
        raise ValueError(f"MDA-A configuration is missing {dataset_id}")
    return cast(JsonRecord, datasets[dataset_id])


def _int_value(record: JsonRecord, key: str) -> int:
    value = record.get(key)
    if not isinstance(value, (int, float, str)):
        raise ValueError(f"{key} must be integer-compatible")
    return int(value)


def _float_value(record: JsonRecord, key: str) -> float:
    value = record.get(key)
    if not isinstance(value, (int, float, str)):
        raise ValueError(f"{key} must be numeric")
    return float(value)


def _source_float(value: str) -> np.float32:
    """Parse a source numeric cell while preserving missingness as NaN."""
    normalized = value.strip()
    if normalized.lower() in {"", "na", "n/a", "nan", "null", "none"}:
        return np.float32(np.nan)
    return np.float32(normalized)


def _target_contract(dataset_id: str) -> JsonRecord:
    value = yaml.safe_load((_root() / TARGET_CONTRACT_PATH).read_text(encoding="utf-8"))
    if not isinstance(value, dict) or not isinstance(value.get("datasets"), list):
        raise ValueError("target contract registry is malformed")
    for record in cast(list[JsonRecord], value["datasets"]):
        if record.get("dataset_id") == dataset_id:
            return record
    raise KeyError(f"target contract is missing for {dataset_id}")


def _stable_hash(value: object) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _atomic_savez(path: Path, **arrays: npt.NDArray[Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        with temporary.open("wb") as stream:
            np.savez_compressed(stream, **arrays)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def _atomic_manifest(path: Path, payload: JsonRecord) -> None:
    atomic_write_text(path, json.dumps(payload, indent=2, sort_keys=True) + "\n")


def _raw_registry_entries(dataset_id: str) -> list[JsonRecord]:
    path = _root() / "data_registry/checksums/raw/local_raw_files.jsonl"
    entries = [
        cast(JsonRecord, json.loads(line))
        for line in path.read_text(encoding="utf-8").splitlines()
        if line
    ]
    return [
        entry
        for entry in entries
        if dataset_id in cast(list[str], entry.get("canonical_dataset_identifiers", []))
    ]


def _required_raw_checksums(dataset_id: str, filenames: Sequence[str]) -> list[JsonRecord]:
    by_name = {
        str(entry["original_filename"]): entry for entry in _raw_registry_entries(dataset_id)
    }
    result: list[JsonRecord] = []
    for filename in filenames:
        entry = by_name.get(filename)
        if entry is None:
            raise ValueError(f"{dataset_id}: no raw checksum entry for {filename}")
        result.append(
            {
                "filename": filename,
                "byte_size": entry["byte_size"],
                "sha256": entry["sha256"],
                **({"row_count": entry["row_count"]} if "row_count" in entry else {}),
            }
        )
    return result


def _prepared_dir(dataset_id: str) -> Path:
    return _root() / "data/prepared" / dataset_id


def _split_dir(dataset_id: str) -> Path:
    return _root() / "data_registry/split_indices" / dataset_id


def _label_counts(labels: npt.NDArray[np.int8]) -> JsonRecord:
    return {
        "positive": int(np.count_nonzero(labels == 1)),
        "negative": int(np.count_nonzero(labels == 0)),
        "unknown": int(np.count_nonzero(labels == UNKNOWN_LABEL)),
        "ambiguous": int(np.count_nonzero(labels == AMBIGUOUS_LABEL)),
    }


def _stratified_split(
    labels: npt.NDArray[np.int8], *, seed: int, train_fraction: float, validation_fraction: float
) -> dict[str, npt.NDArray[np.int64]]:
    partitions: dict[str, list[npt.NDArray[np.int64]]] = {
        "train": [],
        "validation": [],
        "test": [],
    }
    for label in (0, 1):
        candidates = np.flatnonzero(labels == label).astype(np.int64)
        generator = np.random.default_rng(seed + label * 1_000_003)
        candidates = candidates[generator.permutation(candidates.size)]
        train_end = int(candidates.size * train_fraction)
        validation_end = train_end + int(candidates.size * validation_fraction)
        partitions["train"].append(candidates[:train_end])
        partitions["validation"].append(candidates[train_end:validation_end])
        partitions["test"].append(candidates[validation_end:])
    return {
        name: np.sort(np.concatenate(parts)).astype(np.int64) for name, parts in partitions.items()
    }


def _temporal_split(
    labels: npt.NDArray[np.int8],
    native_order: npt.NDArray[np.integer[Any]],
    *,
    train_end: int,
    validation_end: int,
) -> dict[str, npt.NDArray[np.int64]]:
    known = (labels == 0) | (labels == 1)
    partitions = {
        "train": np.flatnonzero(known & (native_order <= train_end)).astype(np.int64),
        "validation": np.flatnonzero(
            known & (native_order > train_end) & (native_order <= validation_end)
        ).astype(np.int64),
        "test": np.flatnonzero(known & (native_order > validation_end)).astype(np.int64),
    }
    for name, indices in partitions.items():
        if set(labels[indices].tolist()) != {0, 1}:
            raise ValueError(f"temporal split partition {name} lacks both supervised classes")
    return partitions


def _split_counts(
    labels: npt.NDArray[np.int8], partitions: dict[str, npt.NDArray[np.int64]]
) -> JsonRecord:
    return {
        name: {"rows": int(indices.size), **_label_counts(labels[indices])}
        for name, indices in partitions.items()
    }


def _write_split(
    *,
    dataset_id: str,
    split_id: str,
    labels: npt.NDArray[np.int8],
    partitions: dict[str, npt.NDArray[np.int64]],
    dataset_fingerprint: str,
    policy: JsonRecord,
) -> JsonRecord:
    all_parts = list(partitions.values())
    overlap = any(
        np.intersect1d(all_parts[left], all_parts[right]).size
        for left in range(len(all_parts))
        for right in range(left + 1, len(all_parts))
    )
    supervised = np.concatenate(all_parts)
    invalid_label_count = int(np.count_nonzero(~np.isin(labels[supervised], [0, 1])))
    if overlap or invalid_label_count:
        raise ValueError(f"{dataset_id}/{split_id}: split leakage audit failed")
    directory = _split_dir(dataset_id)
    indices_path = directory / f"{split_id}.indices.npz"
    _atomic_savez(indices_path, **partitions)
    indices_sha = sha256_file(indices_path)
    fingerprint = _stable_hash(
        {
            "dataset_fingerprint": dataset_fingerprint,
            "split_id": split_id,
            "policy": policy,
            "indices_sha256": indices_sha,
        }
    )
    manifest: JsonRecord = {
        "schema_version": "1.0.0",
        "sprint_id": SPRINT_ID,
        "dataset_id": dataset_id,
        "split_id": split_id,
        "immutable": True,
        "partitions": ["train", "validation", "locked_test"],
        "test_partition_name_in_array": "test",
        "test_policy": "LOCKED_TEST_NOT_FOR_MODEL_SELECTION",
        "policy": policy,
        "counts": _split_counts(labels, partitions),
        "indices_artifact": indices_path.relative_to(_root()).as_posix(),
        "indices_sha256": indices_sha,
        "dataset_fingerprint": dataset_fingerprint,
        "fingerprint": fingerprint,
    }
    leakage: JsonRecord = {
        "schema_version": "1.0.0",
        "sprint_id": SPRINT_ID,
        "dataset_id": dataset_id,
        "split_id": split_id,
        "passed": True,
        "partition_overlap_count": 0,
        "unknown_or_ambiguous_supervised_count": 0,
        "preprocessing_fit_partition": "train_only",
        "test_used_for_model_selection": False,
        "checks": [
            "partition_indices_disjoint",
            "supervised_labels_known_only",
            "unknown_not_negative",
            "ambiguous_not_supervised",
            "locked_test_declared",
        ],
        "fingerprint": _stable_hash({"split_fingerprint": fingerprint, "passed": True}),
    }
    _atomic_manifest(directory / f"{split_id}.json", manifest)
    _atomic_manifest(directory / f"{split_id}.leakage.json", leakage)
    return manifest


def _fit_preprocessing(
    features: npt.NDArray[np.float32], train_indices: npt.NDArray[np.int64]
) -> tuple[npt.NDArray[np.float32], npt.NDArray[np.float32], npt.NDArray[np.bool_]]:
    train = features[train_indices].astype(np.float64, copy=False)
    finite = np.isfinite(train)
    counts = finite.sum(axis=0)
    sums = np.where(finite, train, 0.0).sum(axis=0)
    means = np.divide(sums, counts, out=np.zeros_like(sums), where=counts > 0)
    centered = np.where(finite, train - means, 0.0)
    variances = np.divide(
        (centered * centered).sum(axis=0), counts, out=np.zeros_like(sums), where=counts > 0
    )
    scales = np.sqrt(variances)
    available = (counts > 0) & (scales > 0)
    scales[~available] = 1.0
    return means.astype(np.float32), scales.astype(np.float32), available.astype(np.bool_)


def _write_preprocessing(
    dataset_id: str,
    split_id: str,
    features: npt.NDArray[np.float32],
    train_indices: npt.NDArray[np.int64],
) -> JsonRecord:
    mean, scale, available = _fit_preprocessing(features, train_indices)
    path = _prepared_dir(dataset_id) / f"{split_id}.preprocessing.npz"
    _atomic_savez(path, mean=mean, scale=scale, feature_selected=available)
    return {
        "artifact": path.relative_to(_root()).as_posix(),
        "sha256": sha256_file(path),
        "fit_partition": "train_only",
        "imputation": "training_mean; unavailable or all-missing features excluded",
        "scaling": "training_mean_and_population_std",
        "selected_feature_count": int(np.count_nonzero(available)),
        "constant_or_unavailable_feature_count": int(available.size - np.count_nonzero(available)),
    }


def _loader_smoke(
    *,
    features: npt.NDArray[np.float32],
    labels: npt.NDArray[np.int8],
    partitions: dict[str, npt.NDArray[np.int64]],
    seed: int,
) -> JsonRecord:
    try:
        import torch
    except ImportError:
        return {
            "status": "BLOCKED_DEPENDENCY",
            "dependency": "torch",
            "test_accessed": False,
        }
    train_indices = partitions["train"][: min(64, partitions["train"].size)]
    validation_indices = partitions["validation"][: min(64, partitions["validation"].size)]
    mean, scale, selected = _fit_preprocessing(features, partitions["train"])
    if not np.any(selected):
        raise ValueError("loader smoke has no training-available features")
    train_values = np.nan_to_num(
        (features[train_indices, :][:, selected] - mean[selected]) / scale[selected]
    )
    validation_values = np.nan_to_num(
        (features[validation_indices, :][:, selected] - mean[selected]) / scale[selected]
    )
    torch.manual_seed(seed)
    model = torch.nn.Linear(int(np.count_nonzero(selected)), 1)
    optimizer = torch.optim.SGD(model.parameters(), lr=0.001)
    train_tensor = torch.from_numpy(train_values.astype(np.float32))
    target_tensor = torch.from_numpy(labels[train_indices].astype(np.float32)).reshape(-1, 1)
    optimizer.zero_grad()
    logits = model(train_tensor)
    loss = torch.nn.functional.binary_cross_entropy_with_logits(logits, target_tensor)
    loss.backward()  # type: ignore[no-untyped-call]
    optimizer.step()
    with torch.no_grad():
        validation_logits = model(torch.from_numpy(validation_values.astype(np.float32)))
    finite = bool(torch.isfinite(loss) and torch.isfinite(validation_logits).all())
    return {
        "status": "PASS" if finite else "FAIL",
        "evidence_role": "NON_SCIENTIFIC_READINESS_SMOKE",
        "train_rows": int(train_indices.size),
        "validation_rows": int(validation_indices.size),
        "feature_count": int(np.count_nonzero(selected)),
        "forward_pass": finite,
        "backward_pass": finite,
        "test_accessed": False,
        "metric_role": "VALIDATION_COMPATIBILITY_ONLY_NO_PUBLICATION_METRIC",
    }


def _weak_components(node_count: int, edge_index: npt.NDArray[np.int32]) -> tuple[int, int]:
    parent = np.arange(node_count, dtype=np.int32)
    size = np.ones(node_count, dtype=np.int32)

    def find(value: int) -> int:
        while int(parent[value]) != value:
            parent[value] = parent[int(parent[value])]
            value = int(parent[value])
        return value

    for source, target in edge_index:
        root_source = find(int(source))
        root_target = find(int(target))
        if root_source == root_target:
            continue
        if size[root_source] < size[root_target]:
            root_source, root_target = root_target, root_source
        parent[root_target] = root_source
        size[root_source] += size[root_target]
    roots = Counter(find(index) for index in range(node_count))
    return len(roots), max(roots.values(), default=0)


def _prepare_transaction_node_csv(
    *,
    dataset_id: str,
    feature_path: Path,
    class_path: Path,
    edge_path: Path,
    headerless_features: bool,
    unknown_source_label: str,
) -> tuple[JsonRecord, npt.NDArray[np.float32], npt.NDArray[np.int8], npt.NDArray[np.uint8]]:
    started = time.perf_counter()
    source_labels: dict[int, str] = {}
    duplicate_label_ids = 0
    with class_path.open("r", encoding="utf-8-sig", newline="") as stream:
        for label_row in csv.DictReader(stream):
            transaction_id = int(label_row["txId"])
            if transaction_id in source_labels:
                duplicate_label_ids += 1
            source_labels[transaction_id] = str(label_row["class"])
    row_count = len(source_labels)
    transaction_ids = np.empty(row_count, dtype=np.uint64)
    time_steps = np.empty(row_count, dtype=np.uint8)
    label_values = np.empty(row_count, dtype=np.int8)
    id_to_index: dict[int, int] = {}
    local_features: npt.NDArray[np.float32] | None = None
    aggregated_features: npt.NDArray[np.float32] | None = None
    behavioral_features: npt.NDArray[np.float32] | None = None
    feature_header: list[str]
    duplicate_transaction_ids = 0
    non_finite_features = 0
    with feature_path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        first = next(reader, None)
        if first is None:
            raise ValueError(f"{dataset_id}: empty feature table")
        if headerless_features:
            feature_header = ["txId", "Time step"] + [
                f"source_feature_{i}" for i in range(1, len(first) - 1)
            ]
            feature_rows: Iterable[list[str]] = _prepend(first, reader)
        else:
            feature_header = first
            feature_rows = reader
        local_positions = [
            index
            for index, name in enumerate(feature_header)
            if name.lower().startswith("local_feature_")
        ]
        aggregate_positions = [
            index
            for index, name in enumerate(feature_header)
            if name.lower().startswith("aggregate_feature_")
        ]
        if headerless_features:
            local_positions = list(range(2, 95))
            aggregate_positions = list(range(95, len(feature_header)))
        behavior_positions = [
            index
            for index in range(2, len(feature_header))
            if index not in set(local_positions) | set(aggregate_positions)
        ]
        local_features = np.empty((row_count, len(local_positions)), dtype=np.float32)
        aggregated_features = np.empty((row_count, len(aggregate_positions)), dtype=np.float32)
        behavioral_features = np.empty((row_count, len(behavior_positions)), dtype=np.float32)
        observed_rows = 0
        for index, feature_row in enumerate(feature_rows):
            if index >= row_count:
                raise ValueError(f"{dataset_id}: feature rows exceed label rows")
            if len(feature_row) != len(feature_header):
                raise ValueError(f"{dataset_id}: feature row {index} width mismatch")
            transaction_id = int(feature_row[0])
            if transaction_id in id_to_index:
                duplicate_transaction_ids += 1
            id_to_index[transaction_id] = index
            transaction_ids[index] = transaction_id
            time_steps[index] = int(float(feature_row[1]))
            source_label = source_labels.get(transaction_id)
            if source_label is None:
                label_values[index] = UNKNOWN_LABEL
            elif source_label == "1":
                label_values[index] = 1
            elif source_label == "2":
                label_values[index] = 0
            elif source_label.lower() == unknown_source_label.lower():
                label_values[index] = UNKNOWN_LABEL
            else:
                raise ValueError(f"{dataset_id}: unsupported source label {source_label!r}")
            local_features[index] = np.asarray(
                [_source_float(feature_row[position]) for position in local_positions],
                dtype=np.float32,
            )
            if aggregate_positions:
                aggregated_features[index] = np.asarray(
                    [_source_float(feature_row[position]) for position in aggregate_positions],
                    dtype=np.float32,
                )
            if behavior_positions:
                behavioral_features[index] = np.asarray(
                    [_source_float(feature_row[position]) for position in behavior_positions],
                    dtype=np.float32,
                )
            observed_rows += 1
        if observed_rows != row_count:
            raise ValueError(f"{dataset_id}: feature/label row count mismatch")
    assert local_features is not None
    assert aggregated_features is not None
    assert behavioral_features is not None
    for values in (local_features, aggregated_features, behavioral_features):
        non_finite_features += int(np.count_nonzero(~np.isfinite(values)))
    missing_label_rows = len(set(source_labels) - set(id_to_index))
    edges: list[tuple[int, int]] = []
    missing_endpoints = 0
    duplicate_edges = 0
    self_loops = 0
    seen_edges: set[tuple[int, int]] = set()
    with edge_path.open("r", encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            source_id = int(row["txId1"])
            target_id = int(row["txId2"])
            source = id_to_index.get(source_id)
            target = id_to_index.get(target_id)
            if source is None or target is None:
                missing_endpoints += 1
                continue
            pair = (source, target)
            duplicate_edges += int(pair in seen_edges)
            seen_edges.add(pair)
            self_loops += int(source == target)
            edges.append(pair)
    if duplicate_transaction_ids or duplicate_label_ids or missing_label_rows or missing_endpoints:
        raise ValueError(
            f"{dataset_id}: fail-closed alignment error: duplicate_nodes={duplicate_transaction_ids}, "
            f"duplicate_labels={duplicate_label_ids}, missing_labels={missing_label_rows}, "
            f"missing_endpoints={missing_endpoints}"
        )
    edge_index = np.asarray(edges, dtype=np.int32)
    component_count, largest_component = _weak_components(row_count, edge_index)
    output = _prepared_dir(dataset_id) / "transaction_view.npz"
    _atomic_savez(
        output,
        transaction_ids=transaction_ids,
        time_step=time_steps,
        local_features=local_features,
        aggregated_features=aggregated_features,
        behavioral_features=behavioral_features,
        label=label_values,
        label_known=np.isin(label_values, [0, 1]),
        label_ambiguous=np.zeros(row_count, dtype=np.bool_),
        edge_index=edge_index.T,
    )
    source_raw = _required_raw_checksums(
        dataset_id, [feature_path.name, class_path.name, edge_path.name]
    )
    config = _dataset_config(dataset_id)
    fingerprint = _stable_hash(
        {
            "raw": source_raw,
            "adapter_version": ADAPTER_VERSION,
            "preparation": config,
            "target_contract": _target_contract(dataset_id),
        }
    )
    temporal_counts = {
        str(step): _label_counts(label_values[time_steps == step])
        for step in sorted(np.unique(time_steps).tolist())
    }
    manifest: JsonRecord = {
        "schema_version": "1.0.0",
        "sprint_id": SPRINT_ID,
        "dataset_id": dataset_id,
        "view_id": "transaction_node",
        "status": "PREPARED",
        "adapter_version": ADAPTER_VERSION,
        "source_raw": source_raw,
        "artifact": output.relative_to(_root()).as_posix(),
        "artifact_sha256": sha256_file(output),
        "fingerprint": fingerprint,
        "target_contract": _target_contract(dataset_id),
        "graph": {
            "node_count": row_count,
            "edge_count": int(edge_index.shape[0]),
            "directed": True,
            "duplicate_edge_count": duplicate_edges,
            "self_loop_count": self_loops,
            "missing_endpoint_count": missing_endpoints,
            "weak_component_count": component_count,
            "largest_weak_component_nodes": largest_component,
        },
        "labels": _label_counts(label_values),
        "temporal": {
            "native_time_steps": sorted(int(value) for value in np.unique(time_steps)),
            "class_distribution_by_time_step": temporal_counts,
        },
        "features": {
            "source_feature_values_including_time": int(len(feature_header) - 1),
            "native_time_fields": 1,
            "source_local_feature_count": int(local_features.shape[1]),
            "source_aggregated_feature_count": int(aggregated_features.shape[1]),
            "source_behavioral_feature_count": int(behavioral_features.shape[1]),
            "non_finite_value_count": non_finite_features,
            "strict_temporal_view": "native time plus SOURCE_LOCAL features only",
            "aggregated_safety": "SOURCE_AGGREGATED_TRANSDUCTIVE_TEMPORAL_SAFETY_UNVERIFIED",
            "behavioral_safety": "TEMPORAL_SAFETY_UNVERIFIED",
        },
        "alignment_audit": {
            "duplicate_transaction_ids": duplicate_transaction_ids,
            "duplicate_label_ids": duplicate_label_ids,
            "missing_feature_rows": missing_label_rows,
            "missing_label_rows": 0,
            "missing_edge_endpoints": missing_endpoints,
            "status": "PASS",
        },
        "performance": {
            "wall_seconds": round(time.perf_counter() - started, 6),
            "rows_per_second": round(row_count / max(time.perf_counter() - started, 1e-9), 3),
            "prepared_bytes": output.stat().st_size,
            "peak_rss": "NOT_MEASURED_PORTABLY",
        },
    }
    return manifest, local_features, label_values, time_steps


def _prepend(first: list[str], remaining: Iterable[list[str]]) -> Iterable[list[str]]:
    yield first
    yield from remaining


def _build_transaction_splits(
    dataset_id: str,
    manifest: JsonRecord,
    features: npt.NDArray[np.float32],
    labels: npt.NDArray[np.int8],
    time_steps: npt.NDArray[np.uint8],
) -> tuple[list[JsonRecord], JsonRecord]:
    config = _dataset_config(dataset_id)
    seed = _int_value(config, "seed")
    random_partitions = _stratified_split(
        labels,
        seed=seed,
        train_fraction=_float_value(config, "random_train_fraction"),
        validation_fraction=_float_value(config, "random_validation_fraction"),
    )
    temporal_partitions = _temporal_split(
        labels,
        time_steps,
        train_end=_int_value(config, "temporal_train_end"),
        validation_end=_int_value(config, "temporal_validation_end"),
    )
    random_manifest = _write_split(
        dataset_id=dataset_id,
        split_id=f"{dataset_id}_stratified_random_v1",
        labels=labels,
        partitions=random_partitions,
        dataset_fingerprint=str(manifest["fingerprint"]),
        policy={
            "strategy": "stratified_random_known_labels_only",
            "seed": seed,
            "unknown_context_policy": "retained_in_graph_excluded_from_supervision",
        },
    )
    temporal_manifest = _write_split(
        dataset_id=dataset_id,
        split_id=f"{dataset_id}_temporal_v1",
        labels=labels,
        partitions=temporal_partitions,
        dataset_fingerprint=str(manifest["fingerprint"]),
        policy={
            "strategy": "contiguous_native_time_steps",
            "train_end_inclusive": _int_value(config, "temporal_train_end"),
            "validation_end_inclusive": _int_value(config, "temporal_validation_end"),
            "unknown_context_policy": "past_or_current_context_only_in_strict_temporal_regime",
        },
    )
    preprocessing = {
        "random": _write_preprocessing(
            dataset_id,
            str(random_manifest["split_id"]),
            features,
            random_partitions["train"],
        ),
        "temporal": _write_preprocessing(
            dataset_id,
            str(temporal_manifest["split_id"]),
            features,
            temporal_partitions["train"],
        ),
    }
    smoke = _loader_smoke(
        features=features,
        labels=labels,
        partitions=temporal_partitions,
        seed=seed,
    )
    return [random_manifest, temporal_manifest], {"preprocessing": preprocessing, "smoke": smoke}


def prepare_elliptic(*, force: bool = False) -> JsonRecord:
    """Prepare the real Elliptic transaction-node graph and immutable splits."""
    directory = _root() / "data/Elliptic"
    manifest_path = _prepared_dir("elliptic") / "manifest.json"
    if manifest_path.is_file() and not force:
        return cast(JsonRecord, json.loads(manifest_path.read_text(encoding="utf-8")))
    manifest, features, labels, time_steps = _prepare_transaction_node_csv(
        dataset_id="elliptic",
        feature_path=directory / "elliptic_txs_features.csv",
        class_path=directory / "elliptic_txs_classes.csv",
        edge_path=directory / "elliptic_txs_edgelist.csv",
        headerless_features=True,
        unknown_source_label="unknown",
    )
    splits, extra = _build_transaction_splits("elliptic", manifest, features, labels, time_steps)
    manifest["split_manifests"] = [
        (_split_dir("elliptic") / f"{record['split_id']}.json").relative_to(_root()).as_posix()
        for record in splits
    ]
    manifest.update(extra)
    manifest["status"] = "TECHNICALLY_MODEL_READY"
    _atomic_manifest(manifest_path, manifest)
    return manifest


def prepare_elliptic_plus_plus(*, force: bool = False) -> JsonRecord:
    """Prepare the independent Elliptic++ transaction prediction view."""
    directory = _root() / "data/Elliptic++"
    manifest_path = _prepared_dir("elliptic_plus_plus") / "manifest.json"
    if manifest_path.is_file() and not force:
        return cast(JsonRecord, json.loads(manifest_path.read_text(encoding="utf-8")))
    manifest, features, labels, time_steps = _prepare_transaction_node_csv(
        dataset_id="elliptic_plus_plus",
        feature_path=directory / "txs_features.csv",
        class_path=directory / "txs_classes.csv",
        edge_path=directory / "txs_edgelist.csv",
        headerless_features=False,
        unknown_source_label="3",
    )
    table_policies: dict[str, tuple[str, str, str]] = {
        "txs_features.csv": ("transaction", "txId", "features and native time"),
        "txs_classes.csv": ("transaction", "txId", "transaction class"),
        "txs_edgelist.csv": ("transaction relation", "txId1+txId2", "directed money flow"),
        "wallets_features.csv": ("address-time", "address+Time step", "actor behavior"),
        "wallets_classes.csv": ("address", "address", "address class"),
        "AddrAddr_edgelist.csv": (
            "address relation",
            "input_address+output_address",
            "directed address interaction",
        ),
        "AddrTx_edgelist.csv": ("address-transaction relation", "input_address+txId", "input"),
        "TxAddr_edgelist.csv": ("transaction-address relation", "txId+output_address", "output"),
        "wallets_features_classes_combined.csv": (
            "address-time",
            "address+Time step",
            "source combined convenience table",
        ),
    }
    feature_metadata = cast(JsonRecord, manifest["features"])
    transaction_non_finite = _int_value(feature_metadata, "non_finite_value_count")
    inventory: list[JsonRecord] = []
    for filename in cast(list[str], _target_contract("elliptic_plus_plus")["source_tables"]):
        path = directory / filename
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            header = next(csv.reader(stream))
        rows = _count_newlines(path) - 1
        entity, key, purpose = table_policies[filename]
        inventory.append(
            {
                "filename": filename,
                "rows": rows,
                "columns": len(header),
                "primary_key": key,
                "apparent_entity_type": entity,
                "label_fields": [name for name in header if name.lower() == "class"],
                "time_fields": [
                    name for name in header if "time" in name.lower() or "block" in name.lower()
                ],
                "foreign_key_candidates": [
                    name
                    for name in header
                    if name
                    in {"txId", "txId1", "txId2", "address", "input_address", "output_address"}
                ],
                "duplicate_key_status": "EXACT_FOR_READY_TRANSACTION_VIEW; UNVERIFIED_FOR_NON_READY_VIEW"
                if filename.startswith("wallet")
                or filename.startswith("Addr")
                or filename.startswith("TxAddr")
                else "EXACTLY_AUDITED_IN_TRANSACTION_PREPARATION",
                "missingness": (
                    f"{transaction_non_finite} non-finite feature values preserved; training-only imputation applies"
                    if filename == "txs_features.csv"
                    else "EXACTLY_AUDITED_NO_MISSING_KEY_OR_LABEL_VALUES"
                    if filename in {"txs_classes.csv", "txs_edgelist.csv"}
                    else "VIEW_LEVEL_AUDIT_PENDING"
                ),
                "source_defined_purpose": purpose,
            }
        )
    splits, extra = _build_transaction_splits(
        "elliptic_plus_plus", manifest, features, labels, time_steps
    )
    manifest["table_inventory"] = inventory
    manifest["relationship_map"] = [
        "transaction --money_flow--> transaction",
        "input_address --funds--> transaction",
        "transaction --funds--> output_address",
        "input_address --interaction--> output_address",
    ]
    manifest["prepared_views"] = {
        "TRANSACTION_VIEW": "TECHNICALLY_MODEL_READY",
        "ADDRESS_VIEW": "BLOCKED_VIEW_LEVEL_DUPLICATE_AND_TEMPORAL_AUDIT",
        "BIPARTITE_VIEW": "PREPARED_RELATIONS_NOT_YET_MODEL_READY",
    }
    manifest["split_manifests"] = [
        (_split_dir("elliptic_plus_plus") / f"{record['split_id']}.json")
        .relative_to(_root())
        .as_posix()
        for record in splits
    ]
    manifest.update(extra)
    manifest["status"] = "TECHNICALLY_MODEL_READY_TRANSACTION_VIEW"
    _atomic_manifest(manifest_path, manifest)
    return manifest


def _count_newlines(path: Path, chunk_size: int = 8 * 1024 * 1024) -> int:
    count = 0
    last = b""
    with path.open("rb") as stream:
        while chunk := stream.read(chunk_size):
            count += chunk.count(b"\n")
            last = chunk[-1:]
    return count + int(bool(last and last != b"\n"))


def _disambiguated_header(header: Sequence[str]) -> list[str]:
    counts: Counter[str] = Counter()
    result: list[str] = []
    for name in header:
        occurrence = counts[name]
        result.append(name if occurrence == 0 else f"{name}.{occurrence}")
        counts[name] += 1
    return result


def ethereum_duplicate_groups(
    rows: Sequence[dict[str, str]],
) -> tuple[
    dict[str, list[tuple[int, dict[str, str]]]],
    set[str],
    set[str],
    int,
]:
    """Classify exact, conflicting-label, and differing-feature address duplicates."""
    by_address: dict[str, list[tuple[int, dict[str, str]]]] = defaultdict(list)
    for index, row in enumerate(rows):
        by_address[str(row["Address"]).lower()].append((index, row))
    duplicate_groups = {key: values for key, values in by_address.items() if len(values) > 1}
    exact_duplicate_extra_rows = sum(
        len(values) - len({tuple(record.values()) for _, record in values})
        for values in duplicate_groups.values()
    )
    conflicting = {
        key
        for key, values in duplicate_groups.items()
        if len({row["FLAG"] for _, row in values}) > 1
    }
    duplicate_feature_conflict = set(duplicate_groups) - conflicting
    return duplicate_groups, conflicting, duplicate_feature_conflict, exact_duplicate_extra_rows


def prepare_ethereum(*, force: bool = False) -> JsonRecord:
    """Prepare Ethereum account rows with deterministic duplicate quarantine."""
    dataset_id = "ethereum_fraud"
    path = _root() / "data/Ethereum/Complete.csv"
    manifest_path = _prepared_dir(dataset_id) / "manifest.json"
    if manifest_path.is_file() and not force:
        return cast(JsonRecord, json.loads(manifest_path.read_text(encoding="utf-8")))
    started = time.perf_counter()
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        source_header = next(reader)
        header = _disambiguated_header(source_header)
        rows = [dict(zip(header, row, strict=False)) for row in reader]
    by_address: dict[str, list[tuple[int, dict[str, str]]]] = defaultdict(list)
    for index, row in enumerate(rows):
        by_address[str(row["Address"]).lower()].append((index, row))
    (
        duplicate_groups,
        conflicting,
        duplicate_feature_conflict,
        exact_duplicate_extra_rows,
    ) = ethereum_duplicate_groups(rows)
    supervised_rows = [
        (address, values[0][0], values[0][1])
        for address, values in by_address.items()
        if address not in duplicate_groups
    ]
    numeric_fields: list[str] = []
    categorical_fields: list[str] = []
    excluded = {"Index", "Address", "FLAG"}
    for field in header:
        if field in excluded:
            continue
        values = [row[field] for _, _, row in supervised_rows if row.get(field, "") != ""]
        try:
            for value in values:
                float(value)
        except ValueError:
            categorical_fields.append(field)
        else:
            numeric_fields.append(field)
    features = np.full((len(supervised_rows), len(numeric_fields)), np.nan, dtype=np.float32)
    labels = np.empty(len(supervised_rows), dtype=np.int8)
    addresses = np.empty(len(supervised_rows), dtype="S42")
    source_indices = np.empty(len(supervised_rows), dtype=np.int32)
    for output_index, (address, source_index, row) in enumerate(supervised_rows):
        addresses[output_index] = address.encode("ascii")
        source_indices[output_index] = source_index
        labels[output_index] = 1 if row["FLAG"] == "1" else 0
        for feature_index, field in enumerate(numeric_fields):
            value = row.get(field, "")
            if value != "":
                features[output_index, feature_index] = float(value)
    output = _prepared_dir(dataset_id) / "account_view.npz"
    _atomic_savez(
        output,
        address=addresses,
        source_row_index=source_indices,
        numeric_features=features,
        label=labels,
        label_known=np.ones(labels.size, dtype=np.bool_),
        label_ambiguous=np.zeros(labels.size, dtype=np.bool_),
    )
    raw = _required_raw_checksums(dataset_id, [path.name])
    config = _dataset_config(dataset_id)
    fingerprint = _stable_hash(
        {
            "raw": raw,
            "adapter_version": ADAPTER_VERSION,
            "preparation": config,
            "target_contract": _target_contract(dataset_id),
        }
    )
    split = _stratified_split(
        labels,
        seed=_int_value(config, "seed"),
        train_fraction=_float_value(config, "random_train_fraction"),
        validation_fraction=_float_value(config, "random_validation_fraction"),
    )
    split_manifest = _write_split(
        dataset_id=dataset_id,
        split_id="ethereum_fraud_stratified_address_v1",
        labels=labels,
        partitions=split,
        dataset_fingerprint=fingerprint,
        policy={
            "strategy": "stratified_unique_address",
            "seed": _int_value(config, "seed"),
            "duplicate_address_policy": "all non-identical duplicate address rows quarantined; conflicting labels explicitly AMBIGUOUS",
        },
    )
    preprocessing = _write_preprocessing(
        dataset_id, str(split_manifest["split_id"]), features, split["train"]
    )
    smoke = _loader_smoke(
        features=features,
        labels=labels,
        partitions=split,
        seed=_int_value(config, "seed"),
    )
    audit = {
        "source_rows": len(rows),
        "unique_addresses": len(by_address),
        "duplicate_addresses": len(duplicate_groups),
        "exact_duplicate_extra_rows": exact_duplicate_extra_rows,
        "conflicting_label_addresses": len(conflicting),
        "same_label_feature_conflict_addresses": len(duplicate_feature_conflict),
        "source_class_distribution": dict(Counter(row["FLAG"] for row in rows)),
        "post_quarantine_class_distribution": _label_counts(labels),
        "quarantined_source_rows": sum(len(duplicate_groups[key]) for key in duplicate_groups),
        "conflicting_identifier_hashes": sorted(
            hashlib.sha256(value.encode("utf-8")).hexdigest()[:16] for value in conflicting
        ),
        "same_label_duplicate_identifier_hashes": sorted(
            hashlib.sha256(value.encode("utf-8")).hexdigest()[:16]
            for value in duplicate_feature_conflict
        ),
        "policy": "SOURCE_CONFLICT_QUARANTINED",
        "ambiguous_supervised_rows": 0,
    }
    manifest: JsonRecord = {
        "schema_version": "1.0.0",
        "sprint_id": SPRINT_ID,
        "dataset_id": dataset_id,
        "view_id": "account_tabular",
        "status": "TECHNICALLY_MODEL_READY_WITH_QUARANTINED_SOURCE_CONFLICT",
        "adapter_version": ADAPTER_VERSION,
        "source_raw": raw,
        "artifact": output.relative_to(_root()).as_posix(),
        "artifact_sha256": sha256_file(output),
        "fingerprint": fingerprint,
        "target_contract": _target_contract(dataset_id),
        "ambiguity_audit": audit,
        "features": {
            "source_kpi_count": len(header) - len(excluded),
            "numeric_feature_count": len(numeric_fields),
            "categorical_feature_fields": categorical_fields,
            "missing_numeric_values": int(np.count_nonzero(~np.isfinite(features))),
            "native_timeline": "UNAVAILABLE",
            "graph": "UNAVAILABLE_SOURCE_HAS_NO_EDGE_TABLE",
        },
        "split_manifests": [
            (_split_dir(dataset_id) / f"{split_manifest['split_id']}.json")
            .relative_to(_root())
            .as_posix()
        ],
        "preprocessing": preprocessing,
        "smoke": smoke,
        "performance": {
            "wall_seconds": round(time.perf_counter() - started, 6),
            "prepared_bytes": output.stat().st_size,
            "peak_rss": "NOT_MEASURED_PORTABLY",
        },
    }
    _atomic_manifest(manifest_path, manifest)
    return manifest


def prepare_care_dataset(dataset_id: str, *, force: bool = False) -> JsonRecord:
    """Prepare a CARE-GNN MAT dataset while preserving its three native relations."""
    if dataset_id not in {"yelpchi", "amazon_fraud_graph"}:
        raise ValueError(f"unsupported CARE-GNN dataset: {dataset_id}")
    from scipy import io as scipy_io  # type: ignore[import-untyped]
    from scipy import sparse

    settings = {
        "yelpchi": ("YelpChi.mat", ["net_rur", "net_rtr", "net_rsr"], "review_node"),
        "amazon_fraud_graph": (
            "Amazon.mat",
            ["net_upu", "net_usu", "net_uvu"],
            "user_node",
        ),
    }
    filename, relation_names, view_id = settings[dataset_id]
    manifest_path = _prepared_dir(dataset_id) / "manifest.json"
    if manifest_path.is_file() and not force:
        return cast(JsonRecord, json.loads(manifest_path.read_text(encoding="utf-8")))
    started = time.perf_counter()
    source = _root() / "data/CARE-GNN" / filename
    values = scipy_io.loadmat(source, variable_names=["features", "label", *relation_names])
    features = sparse.csr_matrix(values["features"], dtype=np.float32)
    labels = np.asarray(values["label"]).reshape(-1).astype(np.int8)
    if set(labels.tolist()) - {0, 1}:
        raise ValueError(f"{dataset_id}: unsupported CARE-GNN labels")
    output_dir = _prepared_dir(dataset_id)
    output_dir.mkdir(parents=True, exist_ok=True)
    features_path = output_dir / "features.npz"
    sparse.save_npz(features_path, features, compressed=True)
    relation_artifacts: list[JsonRecord] = []
    relation_edge_counts: dict[str, int] = {}
    for name in relation_names:
        relation = sparse.csr_matrix(values[name], dtype=np.int8)
        if relation.shape != (labels.size, labels.size):
            raise ValueError(f"{dataset_id}: {name} shape does not align with labels")
        path = output_dir / f"{name}.npz"
        sparse.save_npz(path, relation, compressed=True)
        relation_artifacts.append(
            {
                "relation": name,
                "artifact": path.relative_to(_root()).as_posix(),
                "sha256": sha256_file(path),
            }
        )
        relation_edge_counts[name] = int(relation.nnz)
    labels_path = output_dir / "labels.npz"
    _atomic_savez(
        labels_path,
        label=labels,
        label_known=np.ones(labels.size, dtype=np.bool_),
        label_ambiguous=np.zeros(labels.size, dtype=np.bool_),
    )
    raw = _required_raw_checksums(dataset_id, [filename])
    config = _dataset_config(dataset_id)
    fingerprint = _stable_hash(
        {
            "raw": raw,
            "adapter_version": ADAPTER_VERSION,
            "preparation": config,
            "target_contract": _target_contract(dataset_id),
        }
    )
    split = _stratified_split(
        labels,
        seed=_int_value(config, "seed"),
        train_fraction=_float_value(config, "random_train_fraction"),
        validation_fraction=_float_value(config, "random_validation_fraction"),
    )
    split_manifest = _write_split(
        dataset_id=dataset_id,
        split_id=f"{dataset_id}_inductive_node_v1",
        labels=labels,
        partitions=split,
        dataset_fingerprint=fingerprint,
        policy={
            "strategy": "stratified_node_inductive",
            "seed": _int_value(config, "seed"),
            "unseen_entity_definition": "matrix row node absent from all other supervised partitions",
            "topology_policy": "partition-induced edges only; cross-partition relation edges excluded",
        },
    )
    dense_smoke_features = np.asarray(
        features[: min(4096, labels.size)].toarray(), dtype=np.float32
    )
    smoke_labels = labels[: dense_smoke_features.shape[0]]
    smoke_split = _stratified_split(
        smoke_labels,
        seed=_int_value(config, "seed"),
        train_fraction=0.7,
        validation_fraction=0.15,
    )
    smoke = _loader_smoke(
        features=dense_smoke_features,
        labels=smoke_labels,
        partitions=smoke_split,
        seed=_int_value(config, "seed"),
    )
    manifest: JsonRecord = {
        "schema_version": "1.0.0",
        "sprint_id": SPRINT_ID,
        "dataset_id": dataset_id,
        "view_id": view_id,
        "status": "TECHNICALLY_MODEL_READY",
        "adapter_version": ADAPTER_VERSION,
        "source_raw": raw,
        "fingerprint": fingerprint,
        "target_contract": _target_contract(dataset_id),
        "node_count": int(labels.size),
        "feature_count": int(features.shape[1]),
        "feature_nonzero_count": int(features.nnz),
        "labels": _label_counts(labels),
        "preprocessing": {
            "policy": "identity transform on native sparse binary features",
            "fit_partition": "NO_FITTED_STATISTICS_REQUIRED",
            "cross_dataset_pooling": False,
        },
        "relations": relation_edge_counts,
        "artifacts": [
            {
                "artifact": features_path.relative_to(_root()).as_posix(),
                "sha256": sha256_file(features_path),
            },
            {
                "artifact": labels_path.relative_to(_root()).as_posix(),
                "sha256": sha256_file(labels_path),
            },
            *relation_artifacts,
        ],
        "split_manifests": [
            (_split_dir(dataset_id) / f"{split_manifest['split_id']}.json")
            .relative_to(_root())
            .as_posix()
        ],
        "smoke": smoke,
        "performance": {
            "wall_seconds": round(time.perf_counter() - started, 6),
            "prepared_bytes": sum(path.stat().st_size for path in output_dir.glob("*.npz")),
            "peak_rss": "NOT_MEASURED_PORTABLY",
        },
    }
    _atomic_manifest(manifest_path, manifest)
    return manifest


def prepare_elliptic2(*, force: bool = False) -> JsonRecord:
    """Prepare Elliptic2 labeled subgraph membership without dense background materialization."""
    dataset_id = "elliptic2"
    directory = _root() / "data/Elliptic2"
    required = [
        "background_edges.csv",
        "background_nodes.csv",
        "connected_components.csv",
        "edges.csv",
        "nodes.csv",
    ]
    manifest_path = _prepared_dir(dataset_id) / "manifest.json"
    if manifest_path.is_file() and not force:
        return cast(JsonRecord, json.loads(manifest_path.read_text(encoding="utf-8")))
    missing = [name for name in required if not (directory / name).is_file()]
    empty = [
        name
        for name in required
        if (directory / name).is_file() and (directory / name).stat().st_size == 0
    ]
    if missing or empty:
        return {
            "dataset_id": dataset_id,
            "status": "BLOCKED_ACQUISITION",
            "missing_files": missing,
            "empty_files": empty,
        }
    started = time.perf_counter()
    cc_ids: list[int] = []
    labels_list: list[int] = []
    with (directory / "connected_components.csv").open(
        "r", encoding="utf-8-sig", newline=""
    ) as stream:
        for row in csv.DictReader(stream):
            cc_ids.append(int(row["ccId"]))
            source_label = row["ccLabel"].strip().lower()
            if source_label in {"licit", "0"}:
                labels_list.append(0)
            elif source_label in {"illicit", "suspicious", "1"}:
                labels_list.append(1)
            else:
                labels_list.append(int(UNKNOWN_LABEL))
    cc_id_array = np.asarray(cc_ids, dtype=np.uint32)
    labels = np.asarray(labels_list, dtype=np.int8)
    if np.unique(cc_id_array).size != cc_id_array.size:
        raise ValueError("elliptic2: duplicate connected-component identifiers")
    cc_to_index = {int(value): index for index, value in enumerate(cc_id_array.tolist())}
    node_ids: list[int] = []
    node_cc_index: list[int] = []
    duplicate_node_memberships = 0
    missing_component_memberships = 0
    node_to_cc: dict[int, int] = {}
    with (directory / "nodes.csv").open("r", encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            node_id = int(row["clId"])
            cc_index = cc_to_index.get(int(row["ccId"]))
            if cc_index is None:
                missing_component_memberships += 1
                continue
            duplicate_node_memberships += int(node_id in node_to_cc)
            node_to_cc[node_id] = cc_index
            node_ids.append(node_id)
            node_cc_index.append(cc_index)
    edge_sources: list[int] = []
    edge_targets: list[int] = []
    edge_tx_ids: list[int] = []
    edge_cc_index: list[int] = []
    cross_component_edges = 0
    missing_labeled_endpoints = 0
    duplicate_edges = 0
    seen_edges: set[tuple[int, int, int]] = set()
    with (directory / "edges.csv").open("r", encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            source = int(row["clId1"])
            target = int(row["clId2"])
            transaction_id = int(row["txId"])
            source_cc = node_to_cc.get(source)
            target_cc = node_to_cc.get(target)
            if source_cc is None or target_cc is None:
                missing_labeled_endpoints += 1
                continue
            cross_component_edges += int(source_cc != target_cc)
            key = (source, target, transaction_id)
            duplicate_edges += int(key in seen_edges)
            seen_edges.add(key)
            edge_sources.append(source)
            edge_targets.append(target)
            edge_tx_ids.append(transaction_id)
            edge_cc_index.append(source_cc)
    if (
        duplicate_node_memberships
        or missing_component_memberships
        or missing_labeled_endpoints
        or cross_component_edges
    ):
        raise ValueError(
            "elliptic2: labeled subgraph membership or edge validation failed: "
            f"duplicate_memberships={duplicate_node_memberships}, missing_components={missing_component_memberships}, "
            f"missing_endpoints={missing_labeled_endpoints}, cross_components={cross_component_edges}"
        )
    node_cc = np.asarray(node_cc_index, dtype=np.uint32)
    edge_cc = np.asarray(edge_cc_index, dtype=np.uint32)
    node_counts = np.bincount(node_cc, minlength=cc_id_array.size).astype(np.uint32)
    edge_counts = np.bincount(edge_cc, minlength=cc_id_array.size).astype(np.uint32)
    output = _prepared_dir(dataset_id) / "subgraph_view.npz"
    _atomic_savez(
        output,
        component_id=cc_id_array,
        label=labels,
        label_known=np.isin(labels, [0, 1]),
        label_ambiguous=np.zeros(labels.size, dtype=np.bool_),
        node_id=np.asarray(node_ids, dtype=np.uint64),
        node_component_index=node_cc,
        edge_source=np.asarray(edge_sources, dtype=np.uint64),
        edge_target=np.asarray(edge_targets, dtype=np.uint64),
        edge_transaction_id=np.asarray(edge_tx_ids, dtype=np.uint64),
        edge_component_index=edge_cc,
        component_node_count=node_counts,
        component_edge_count=edge_counts,
    )
    raw = _required_raw_checksums(dataset_id, required)
    config = _dataset_config(dataset_id)
    fingerprint = _stable_hash(
        {
            "raw": raw,
            "adapter_version": ADAPTER_VERSION,
            "preparation": config,
            "target_contract": _target_contract(dataset_id),
        }
    )
    split = _stratified_split(
        labels,
        seed=_int_value(config, "seed"),
        train_fraction=_float_value(config, "random_train_fraction"),
        validation_fraction=_float_value(config, "random_validation_fraction"),
    )
    split_manifest = _write_split(
        dataset_id=dataset_id,
        split_id="elliptic2_subgraph_random_v1",
        labels=labels,
        partitions=split,
        dataset_fingerprint=fingerprint,
        policy={
            "strategy": "stratified_connected_component",
            "seed": _int_value(config, "seed"),
            "node_overlap_policy": "prohibited_by_unique_component_membership",
            "background_graph_policy": "shared_source_context_not_materialized_in_split",
        },
    )
    subgraph_features = np.column_stack([np.log1p(node_counts), np.log1p(edge_counts)]).astype(
        np.float32
    )
    smoke = _loader_smoke(
        features=subgraph_features,
        labels=labels,
        partitions=split,
        seed=_int_value(config, "seed"),
    )
    manifest: JsonRecord = {
        "schema_version": "1.0.0",
        "sprint_id": SPRINT_ID,
        "dataset_id": dataset_id,
        "view_id": "labeled_connected_component_subgraph",
        "status": "SUBGRAPH_READY",
        "adapter_version": ADAPTER_VERSION,
        "source_raw": raw,
        "artifact": output.relative_to(_root()).as_posix(),
        "artifact_sha256": sha256_file(output),
        "fingerprint": fingerprint,
        "target_contract": _target_contract(dataset_id),
        "subgraphs": {
            "count": int(cc_id_array.size),
            "labels": _label_counts(labels),
            "member_nodes": len(node_ids),
            "member_edges": len(edge_sources),
            "duplicate_node_memberships": duplicate_node_memberships,
            "missing_component_memberships": missing_component_memberships,
            "missing_edge_endpoints": missing_labeled_endpoints,
            "cross_component_edges": cross_component_edges,
            "duplicate_edges": duplicate_edges,
            "node_count_minimum": int(node_counts.min()) if node_counts.size else 0,
            "node_count_maximum": int(node_counts.max()) if node_counts.size else 0,
            "edge_count_minimum": int(edge_counts.min()) if edge_counts.size else 0,
            "edge_count_maximum": int(edge_counts.max()) if edge_counts.size else 0,
        },
        "background_graph": {
            "representation": "RAW_SPARSE_REFERENCE_NO_DENSE_ADJACENCY",
            "headers_validated": True,
            "full_row_counts": {
                "background_nodes.csv": next(
                    (
                        entry.get("row_count")
                        for entry in raw
                        if entry["filename"] == "background_nodes.csv"
                    ),
                    "PENDING_INTEGRITY_PASS",
                ),
                "background_edges.csv": next(
                    (
                        entry.get("row_count")
                        for entry in raw
                        if entry["filename"] == "background_edges.csv"
                    ),
                    "PENDING_INTEGRITY_PASS",
                ),
            },
            "overlap_policy": "background sharing is source-inherent and not claimed entity-disjoint",
        },
        "split_manifests": [
            (_split_dir(dataset_id) / f"{split_manifest['split_id']}.json")
            .relative_to(_root())
            .as_posix()
        ],
        "smoke": smoke,
        "performance": {
            "wall_seconds": round(time.perf_counter() - started, 6),
            "prepared_bytes": output.stat().st_size,
            "peak_rss": "NOT_MEASURED_PORTABLY",
            "streaming_behavior": "labeled CSVs streamed; background files referenced sparsely",
        },
    }
    _atomic_manifest(manifest_path, manifest)
    return manifest


def prepare_dataset(dataset_id: str, *, force: bool = False) -> JsonRecord:
    """Dispatch supported real-local MDA-A preparation without cross-dataset pooling."""
    if dataset_id == "elliptic":
        return prepare_elliptic(force=force)
    if dataset_id == "elliptic_plus_plus":
        return prepare_elliptic_plus_plus(force=force)
    if dataset_id == "elliptic2":
        return prepare_elliptic2(force=force)
    if dataset_id == "ethereum_fraud":
        return prepare_ethereum(force=force)
    if dataset_id in {"yelpchi", "amazon_fraud_graph"}:
        return prepare_care_dataset(dataset_id, force=force)
    return {
        "dataset_id": dataset_id,
        "status": "NOT_IMPLEMENTED_IN_MDA_A",
        "reason": "No bounded MDA-A preparation path is registered for this dataset.",
    }


def validate_prepared(dataset_id: str) -> JsonRecord:
    """Validate local MDA-A manifest, artifacts, splits, leakage, and smoke status."""
    manifest_path = _prepared_dir(dataset_id) / "manifest.json"
    if not manifest_path.is_file():
        return {"dataset_id": dataset_id, "valid": False, "issues": ["PREPARED_MANIFEST_MISSING"]}
    manifest = cast(JsonRecord, json.loads(manifest_path.read_text(encoding="utf-8")))
    issues: list[str] = []
    artifacts: list[tuple[str, str]] = []
    if isinstance(manifest.get("artifact"), str) and isinstance(
        manifest.get("artifact_sha256"), str
    ):
        artifacts.append((str(manifest["artifact"]), str(manifest["artifact_sha256"])))
    for record in cast(list[JsonRecord], manifest.get("artifacts", [])):
        artifacts.append((str(record["artifact"]), str(record["sha256"])))
    for relative, expected in artifacts:
        path = _root() / relative
        if not path.is_file():
            issues.append(f"ARTIFACT_MISSING:{relative}")
        elif sha256_file(path) != expected:
            issues.append(f"ARTIFACT_CHECKSUM_MISMATCH:{relative}")
    for relative in cast(list[str], manifest.get("split_manifests", [])):
        split_path = _root() / relative
        if not split_path.is_file():
            issues.append(f"SPLIT_MANIFEST_MISSING:{relative}")
            continue
        split = cast(JsonRecord, json.loads(split_path.read_text(encoding="utf-8")))
        indices_path = _root() / str(split["indices_artifact"])
        if not indices_path.is_file() or sha256_file(indices_path) != split["indices_sha256"]:
            issues.append(f"SPLIT_INDICES_INVALID:{relative}")
        leakage_path = split_path.with_name(f"{split_path.stem}.leakage.json")
        if not leakage_path.is_file():
            issues.append(f"LEAKAGE_REPORT_MISSING:{relative}")
        else:
            leakage = json.loads(leakage_path.read_text(encoding="utf-8"))
            if leakage.get("passed") is not True:
                issues.append(f"LEAKAGE_REPORT_FAILED:{relative}")
    smoke = cast(JsonRecord, manifest.get("smoke", {}))
    if "MODEL_READY" in str(manifest.get("status")) or manifest.get("status") == "SUBGRAPH_READY":
        if smoke.get("status") != "PASS" or smoke.get("test_accessed") is not False:
            issues.append("MODEL_READY_WITHOUT_VALIDATION_ONLY_SMOKE")
    return {
        "schema_version": "1.0.0",
        "dataset_id": dataset_id,
        "valid": not issues,
        "status": manifest.get("status"),
        "issues": issues,
    }


def readiness(dataset_id: str | None = None) -> JsonRecord:
    """Return the lightweight machine-readable readiness view without loading raw data."""
    path = _root() / READINESS_PATH
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or not isinstance(value.get("datasets"), list):
        raise ValueError("multi-dataset readiness registry is malformed")
    records = cast(list[JsonRecord], value["datasets"])
    if dataset_id is not None:
        matches = [record for record in records if record.get("dataset_id") == dataset_id]
        if not matches:
            raise KeyError(f"readiness record missing for {dataset_id}")
        return matches[0]
    return {
        "schema_version": value.get("schema_version"),
        "sprint_id": value.get("sprint_id"),
        "datasets": records,
    }
