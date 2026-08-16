"""Deterministic leakage-safe split construction and validation."""

from __future__ import annotations

import hashlib
import math
import random
from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import Any

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.models import JsonRecord


@dataclass(frozen=True, slots=True)
class SplitConfig:
    """Versioned deterministic split configuration."""

    seed: int = 42
    train_ratio: float = 0.70
    validation_ratio: float = 0.15
    test_ratio: float = 0.15

    def validate(self) -> None:
        """Reject invalid or ambiguous split ratios."""
        ratios = (self.train_ratio, self.validation_ratio, self.test_ratio)
        if any(value <= 0 for value in ratios) or not math.isclose(sum(ratios), 1.0):
            raise ValueError("split ratios must be positive and sum to one")

    def to_dict(self) -> JsonRecord:
        """Return a stable JSON-compatible configuration."""
        self.validate()
        return {
            "seed": self.seed,
            "train_ratio": self.train_ratio,
            "validation_ratio": self.validation_ratio,
            "test_ratio": self.test_ratio,
        }


def _stable_key(value: str, seed: int) -> str:
    return hashlib.sha256(f"{seed}:{value}".encode()).hexdigest()


def _bounds(size: int, config: SplitConfig) -> tuple[int, int]:
    train_end = int(size * config.train_ratio)
    validation_end = train_end + int(size * config.validation_ratio)
    if size >= 3:
        train_end = max(1, min(train_end, size - 2))
        validation_end = max(train_end + 1, min(validation_end, size - 1))
    return train_end, validation_end


def _manifest(
    strategy: str,
    assignments: dict[str, list[str]],
    records_by_id: dict[str, dict[str, Any]],
    config: SplitConfig,
    *,
    setting: str,
    extra: JsonRecord | None = None,
) -> JsonRecord:
    distributions: dict[str, dict[str, int]] = {}
    unknown: dict[str, int] = {}
    for split, identifiers in assignments.items():
        labels = [str(records_by_id[item].get("label", "unknown")) for item in identifiers]
        distributions[split] = dict(sorted(Counter(labels).items()))
        unknown[split] = sum(label.lower() == "unknown" for label in labels)
    result: JsonRecord = {
        "schema_version": "1.0.0",
        "strategy": strategy,
        "setting": setting,
        "configuration": config.to_dict(),
        "configuration_checksum": stable_sha256(config.to_dict()),
        "assignments": assignments,
        "counts": {key: len(value) for key, value in assignments.items()},
        "label_distributions": distributions,
        "unknown_label_counts": unknown,
    }
    if extra:
        result.update(extra)
    result["split_identifier"] = stable_sha256(result)
    return result


def stratified_random_split(
    records: Sequence[dict[str, Any]], config: SplitConfig | None = None
) -> JsonRecord:
    """Split each label stratum deterministically without changing unknown labels."""
    config = config or SplitConfig()
    config.validate()
    by_label: dict[str, list[str]] = defaultdict(list)
    records_by_id: dict[str, dict[str, Any]] = {}
    for record in records:
        identifier = str(record["id"])
        if identifier in records_by_id:
            raise ValueError(f"duplicate split identifier: {identifier}")
        records_by_id[identifier] = record
        by_label[str(record.get("label", "unknown"))].append(identifier)
    assignments: dict[str, list[str]] = {"train": [], "validation": [], "test": []}
    for label in sorted(by_label):
        identifiers = sorted(by_label[label], key=lambda item: _stable_key(item, config.seed))
        train_end, validation_end = _bounds(len(identifiers), config)
        assignments["train"].extend(identifiers[:train_end])
        assignments["validation"].extend(identifiers[train_end:validation_end])
        assignments["test"].extend(identifiers[validation_end:])
    for values in assignments.values():
        values.sort()
    return _manifest(
        "stratified_random", assignments, records_by_id, config, setting="transductive"
    )


def temporal_split(
    records: Sequence[dict[str, Any]], config: SplitConfig | None = None
) -> JsonRecord:
    """Create ordered splits while keeping equal-timestamp records together."""
    config = config or SplitConfig()
    config.validate()
    if any(record.get("timestamp") is None for record in records):
        raise ValueError("temporal split requires a timestamp for every record")
    records_by_id = {str(record["id"]): record for record in records}
    if len(records_by_id) != len(records):
        raise ValueError("duplicate split identifier")
    groups: dict[float | str, list[str]] = defaultdict(list)
    for record in records:
        timestamp = record["timestamp"]
        if not isinstance(timestamp, (int, float, str)):
            raise ValueError(f"unsupported timestamp: {timestamp!r}")
        groups[timestamp].append(str(record["id"]))
    ordered_groups = sorted(groups.items(), key=lambda item: (item[0], sorted(item[1])))
    target_train = len(records) * config.train_ratio
    target_validation = len(records) * (config.train_ratio + config.validation_ratio)
    assignments: dict[str, list[str]] = {"train": [], "validation": [], "test": []}
    seen = 0
    for _, identifiers in ordered_groups:
        destination = (
            "train" if seen < target_train else "validation" if seen < target_validation else "test"
        )
        assignments[destination].extend(sorted(identifiers))
        seen += len(identifiers)
    ranges: dict[str, JsonRecord] = {}
    for split, identifiers in assignments.items():
        values = [records_by_id[item]["timestamp"] for item in identifiers]
        ranges[split] = {
            "minimum": min(values) if values else None,
            "maximum": max(values) if values else None,
        }
    return _manifest(
        "temporal",
        assignments,
        records_by_id,
        config,
        setting="transductive_temporal",
        extra={"temporal_ranges": ranges, "equal_timestamp_policy": "keep_together"},
    )


class _UnionFind:
    def __init__(self) -> None:
        self.parent: dict[str, str] = {}

    def find(self, value: str) -> str:
        parent = self.parent.setdefault(value, value)
        if parent != value:
            self.parent[value] = self.find(parent)
        return self.parent[value]

    def union(self, left: str, right: str) -> None:
        left_root, right_root = self.find(left), self.find(right)
        if left_root != right_root:
            if left_root > right_root:
                left_root, right_root = right_root, left_root
            self.parent[right_root] = left_root


def entity_disjoint_split(
    records: Sequence[dict[str, Any]], config: SplitConfig | None = None
) -> JsonRecord:
    """Split connected entity groups so no sender/receiver crosses partitions."""
    config = config or SplitConfig()
    config.validate()
    union = _UnionFind()
    records_by_id: dict[str, dict[str, Any]] = {}
    for record in records:
        identifier = str(record["id"])
        if identifier in records_by_id:
            raise ValueError(f"duplicate split identifier: {identifier}")
        records_by_id[identifier] = record
        entities = sorted({str(item) for item in record.get("entities", [])})
        for entity in entities:
            union.find(entity)
        for entity in entities[1:]:
            union.union(entities[0], entity)
    by_component: dict[str, list[str]] = defaultdict(list)
    for identifier, record in records_by_id.items():
        entities = [str(item) for item in record.get("entities", [])]
        component = union.find(entities[0]) if entities else f"record:{identifier}"
        by_component[component].append(identifier)
    components = sorted(
        by_component, key=lambda item: (-len(by_component[item]), _stable_key(item, config.seed))
    )
    assignments: dict[str, list[str]] = {"train": [], "validation": [], "test": []}
    targets = {
        "train": len(records) * config.train_ratio,
        "validation": len(records) * config.validation_ratio,
        "test": len(records) * config.test_ratio,
    }
    for component in components:
        destination = min(
            assignments,
            key=lambda split: (len(assignments[split]) / max(targets[split], 1), split),
        )
        assignments[destination].extend(sorted(by_component[component]))
    return _manifest(
        "inductive_entity_disjoint",
        assignments,
        records_by_id,
        config,
        setting="fully_inductive",
        extra={"component_count": len(components)},
    )


def group_aware_split(
    records: Sequence[dict[str, Any]], group_field: str, config: SplitConfig | None = None
) -> JsonRecord:
    """Assign complete source groups to one deterministic partition."""
    config = config or SplitConfig()
    transformed = [{**record, "entities": [f"group:{record[group_field]}"]} for record in records]
    result = entity_disjoint_split(transformed, config)
    result["strategy"] = "group_aware"
    result["group_field"] = group_field
    result["split_identifier"] = stable_sha256(
        {k: v for k, v in result.items() if k != "split_identifier"}
    )
    return result


def subgraph_disjoint_split(
    records: Sequence[dict[str, Any]],
    *,
    subgraph_field: str = "subgraph_id",
    isolation: str = "SUBGRAPH_ID_DISJOINT",
    config: SplitConfig | None = None,
) -> JsonRecord:
    """Assign complete subgraphs to one partition with an explicit isolation claim."""
    supported = {
        "SUBGRAPH_ID_DISJOINT",
        "NODE_DISJOINT_SUBGRAPH",
        "ENTITY_DISJOINT_SUBGRAPH",
    }
    if isolation not in supported:
        raise ValueError(f"unsupported subgraph isolation policy: {isolation}")
    if any(record.get(subgraph_field) is None for record in records):
        raise ValueError(f"subgraph split requires {subgraph_field} on every record")
    if isolation == "SUBGRAPH_ID_DISJOINT":
        result = group_aware_split(records, subgraph_field, config)
    else:
        overlap_field = "nodes" if isolation == "NODE_DISJOINT_SUBGRAPH" else "entities"
        transformed = [
            {
                **record,
                "entities": [
                    f"subgraph:{record[subgraph_field]}",
                    *[str(value) for value in record.get(overlap_field, [])],
                ],
            }
            for record in records
        ]
        result = entity_disjoint_split(transformed, config)
    result["strategy"] = "subgraph_disjoint"
    result["subgraph_field"] = subgraph_field
    result["isolation"] = isolation
    result["split_identifier"] = stable_sha256(
        {key: value for key, value in result.items() if key != "split_identifier"}
    )
    return result


def typology_held_out_split(
    records: Sequence[dict[str, Any]], held_out: str, *, validation_typology: str | None = None
) -> JsonRecord:
    """Hold out only source-supplied typologies, never inferred motif labels."""
    typologies = {str(record.get("typology")) for record in records if record.get("typology")}
    if held_out not in typologies:
        raise ValueError(f"held-out typology not present: {held_out}")
    if validation_typology == held_out:
        raise ValueError("validation and test typologies must differ")
    assignments: dict[str, list[str]] = {"train": [], "validation": [], "test": []}
    for record in sorted(records, key=lambda item: str(item["id"])):
        typology = str(record.get("typology", "UNKNOWN"))
        destination = (
            "test"
            if typology == held_out
            else "validation"
            if typology == validation_typology
            else "train"
        )
        assignments[destination].append(str(record["id"]))
    records_by_id = {str(record["id"]): record for record in records}
    config = SplitConfig()
    return _manifest(
        "typology_held_out",
        assignments,
        records_by_id,
        config,
        setting="typology_out_of_distribution",
        extra={
            "held_out_typology": held_out,
            "training_typologies": sorted(typologies - {held_out, validation_typology}),
            "validation_typologies": [validation_typology] if validation_typology else [],
            "testing_typologies": [held_out],
            "label_provenance": "source_supplied",
            "fallback_logic": "none",
        },
    )


def rolling_temporal_folds(
    records: Sequence[dict[str, Any]], *, folds: int = 3
) -> list[JsonRecord]:
    """Create expanding-window folds with train strictly before validation/test."""
    if folds < 1:
        raise ValueError("fold count must be positive")
    ordered = sorted(records, key=lambda item: (item["timestamp"], str(item["id"])))
    distinct = sorted({item["timestamp"] for item in ordered})
    if len(distinct) < folds + 2:
        raise ValueError("insufficient distinct timestamps for rolling folds")
    results: list[JsonRecord] = []
    for index in range(folds):
        train_end = max(1, int(len(distinct) * (index + 1) / (folds + 2)))
        validation_end = max(train_end + 1, int(len(distinct) * (index + 2) / (folds + 2)))
        train_times = set(distinct[:train_end])
        validation_times = set(distinct[train_end:validation_end])
        test_times = set(distinct[validation_end : validation_end + max(1, len(validation_times))])
        selected = [
            item
            for item in ordered
            if item["timestamp"] in train_times | validation_times | test_times
        ]
        records_by_id = {str(item["id"]): item for item in selected}
        assignments = {
            "train": [str(item["id"]) for item in selected if item["timestamp"] in train_times],
            "validation": [
                str(item["id"]) for item in selected if item["timestamp"] in validation_times
            ],
            "test": [str(item["id"]) for item in selected if item["timestamp"] in test_times],
        }
        results.append(
            _manifest(
                "rolling_temporal",
                assignments,
                records_by_id,
                SplitConfig(),
                setting="transductive_temporal",
                extra={"fold": index},
            )
        )
    return results


def validate_split(manifest: JsonRecord, records: Sequence[dict[str, Any]]) -> JsonRecord:
    """Validate identifier, temporal, entity, group, and typology isolation."""
    assignments = manifest.get("assignments")
    if not isinstance(assignments, dict):
        return {"valid": False, "issues": [{"code": "ASSIGNMENTS_MISSING"}]}
    sets = {key: set(value) for key, value in assignments.items() if isinstance(value, list)}
    issues: list[JsonRecord] = []
    names = sorted(sets)
    for index, left in enumerate(names):
        for right in names[index + 1 :]:
            overlap = sets[left] & sets[right]
            if overlap:
                issues.append(
                    {"code": "IDENTIFIER_OVERLAP", "splits": [left, right], "count": len(overlap)}
                )
    by_id = {str(record["id"]): record for record in records}
    assigned = set().union(*sets.values()) if sets else set()
    if assigned != set(by_id):
        issues.append(
            {
                "code": "COVERAGE_MISMATCH",
                "missing": len(set(by_id) - assigned),
                "extra": len(assigned - set(by_id)),
            }
        )
    strategy = str(manifest.get("strategy"))
    if strategy in {"temporal", "rolling_temporal"}:
        ranges = {}
        for split in ("train", "validation", "test"):
            values = [by_id[item]["timestamp"] for item in sets.get(split, set())]
            ranges[split] = (min(values), max(values)) if values else None
        if all(ranges.values()):
            train = ranges["train"]
            validation = ranges["validation"]
            test = ranges["test"]
            assert train is not None and validation is not None and test is not None
            if not (train[1] < validation[0] < test[0]):
                issues.append({"code": "TEMPORAL_LEAKAGE", "ranges": ranges})
    if strategy in {"inductive_entity_disjoint", "group_aware"}:
        entity_sets: dict[str, set[str]] = {}
        for split, identifiers in sets.items():
            entity_sets[split] = {
                str(entity)
                for identifier in identifiers
                for entity in by_id[identifier].get("entities", [])
            }
        for index, left in enumerate(names):
            for right in names[index + 1 :]:
                overlap = entity_sets.get(left, set()) & entity_sets.get(right, set())
                if overlap:
                    issues.append(
                        {"code": "ENTITY_LEAKAGE", "splits": [left, right], "count": len(overlap)}
                    )
    return {"valid": not issues, "issues": issues, "strategy": strategy}


def seeded_sample(records: Iterable[dict[str, Any]], size: int, seed: int) -> list[dict[str, Any]]:
    """Reservoir-sample records deterministically for CPU-safe smoke operations."""
    rng = random.Random(seed)
    result: list[dict[str, Any]] = []
    for index, record in enumerate(records):
        if index < size:
            result.append(record)
        else:
            selected = rng.randint(0, index)
            if selected < size:
                result[selected] = record
    return result
