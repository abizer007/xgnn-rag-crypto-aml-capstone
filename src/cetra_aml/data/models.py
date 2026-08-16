"""Typed, versioned dataset lifecycle and canonical representation models."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import StrEnum
from typing import TypeAlias

JsonValue: TypeAlias = object
JsonRecord: TypeAlias = dict[str, object]


class DatasetLifecycle(StrEnum):
    """Allowed states in the evidence-preserving dataset lifecycle."""

    REFERENCED_NOT_ACQUIRED = "REFERENCED_NOT_ACQUIRED"
    SOURCE_VERIFIED = "SOURCE_VERIFIED"
    LICENCE_VERIFIED = "LICENCE_VERIFIED"
    DOWNLOAD_AVAILABLE = "DOWNLOAD_AVAILABLE"
    MANUAL_DOWNLOAD_REQUIRED = "MANUAL_DOWNLOAD_REQUIRED"
    CREDENTIALS_REQUIRED = "CREDENTIALS_REQUIRED"
    ACQUIRED = "ACQUIRED"
    CHECKSUM_VERIFIED = "CHECKSUM_VERIFIED"
    EXTRACTED = "EXTRACTED"
    RAW_VALIDATED = "RAW_VALIDATED"
    PREPARED = "PREPARED"
    READY_FOR_SPLITTING = "READY_FOR_SPLITTING"
    BLOCKED_SOURCE = "BLOCKED_SOURCE"
    BLOCKED_LICENCE = "BLOCKED_LICENCE"
    BLOCKED_ACCESS = "BLOCKED_ACCESS"
    BLOCKED_STORAGE = "BLOCKED_STORAGE"
    BLOCKED_SCHEMA = "BLOCKED_SCHEMA"
    BLOCKED_VALIDATION = "BLOCKED_VALIDATION"


class DatasetDiscoveryState(StrEnum):
    """Filesystem-only discovery states that do not imply scientific readiness."""

    ABSENT = "ABSENT"
    PARTIAL = "PARTIAL"
    PRESENT = "PRESENT"
    INVALID = "INVALID"


_TRANSITIONS: dict[DatasetLifecycle, frozenset[DatasetLifecycle]] = {
    DatasetLifecycle.REFERENCED_NOT_ACQUIRED: frozenset(
        {
            DatasetLifecycle.SOURCE_VERIFIED,
            DatasetLifecycle.BLOCKED_SOURCE,
            DatasetLifecycle.BLOCKED_ACCESS,
            DatasetLifecycle.BLOCKED_LICENCE,
        }
    ),
    DatasetLifecycle.SOURCE_VERIFIED: frozenset(
        {
            DatasetLifecycle.LICENCE_VERIFIED,
            DatasetLifecycle.BLOCKED_LICENCE,
            DatasetLifecycle.BLOCKED_ACCESS,
        }
    ),
    DatasetLifecycle.LICENCE_VERIFIED: frozenset(
        {
            DatasetLifecycle.DOWNLOAD_AVAILABLE,
            DatasetLifecycle.MANUAL_DOWNLOAD_REQUIRED,
            DatasetLifecycle.CREDENTIALS_REQUIRED,
            DatasetLifecycle.ACQUIRED,
            DatasetLifecycle.BLOCKED_ACCESS,
            DatasetLifecycle.BLOCKED_STORAGE,
        }
    ),
    DatasetLifecycle.DOWNLOAD_AVAILABLE: frozenset(
        {DatasetLifecycle.ACQUIRED, DatasetLifecycle.BLOCKED_ACCESS}
    ),
    DatasetLifecycle.MANUAL_DOWNLOAD_REQUIRED: frozenset(
        {DatasetLifecycle.ACQUIRED, DatasetLifecycle.BLOCKED_ACCESS}
    ),
    DatasetLifecycle.CREDENTIALS_REQUIRED: frozenset(
        {DatasetLifecycle.ACQUIRED, DatasetLifecycle.BLOCKED_ACCESS}
    ),
    DatasetLifecycle.ACQUIRED: frozenset(
        {DatasetLifecycle.CHECKSUM_VERIFIED, DatasetLifecycle.BLOCKED_VALIDATION}
    ),
    DatasetLifecycle.CHECKSUM_VERIFIED: frozenset(
        {DatasetLifecycle.EXTRACTED, DatasetLifecycle.RAW_VALIDATED}
    ),
    DatasetLifecycle.EXTRACTED: frozenset(
        {DatasetLifecycle.RAW_VALIDATED, DatasetLifecycle.BLOCKED_SCHEMA}
    ),
    DatasetLifecycle.RAW_VALIDATED: frozenset(
        {DatasetLifecycle.PREPARED, DatasetLifecycle.BLOCKED_VALIDATION}
    ),
    DatasetLifecycle.PREPARED: frozenset(
        {DatasetLifecycle.READY_FOR_SPLITTING, DatasetLifecycle.BLOCKED_VALIDATION}
    ),
    DatasetLifecycle.READY_FOR_SPLITTING: frozenset(),
}


def validate_transition(current: DatasetLifecycle, target: DatasetLifecycle) -> None:
    """Reject a lifecycle transition that skips required evidence gates."""
    if target not in _TRANSITIONS.get(current, frozenset()):
        raise ValueError(f"invalid dataset lifecycle transition: {current} -> {target}")


@dataclass(frozen=True, slots=True)
class NotApplicable:
    """Typed response for a representation that a dataset does not natively expose."""

    operation: str
    reason: str

    def to_dict(self) -> JsonRecord:
        """Return a JSON-compatible record."""
        return {"kind": "NOT_APPLICABLE", "operation": self.operation, "reason": self.reason}


@dataclass(frozen=True, slots=True)
class DatasetCapabilities:
    """Declare native dataset semantics without coercing incompatible sources."""

    supports_native_graph: bool = False
    supports_directed_edges: bool = False
    supports_temporal_order: bool = False
    supports_node_labels: bool = False
    supports_edge_labels: bool = False
    supports_subgraph_labels: bool = False
    supports_typology_labels: bool = False
    supports_unknown_labels: bool = False
    supports_heterogeneous_nodes: bool = False
    supports_heterogeneous_edges: bool = False
    supports_generation: bool = False
    supports_real_transactions: bool = False
    supports_synthetic_transactions: bool = False
    supports_full_scale_mode: bool = False
    supports_subset_mode: bool = False

    def to_dict(self) -> JsonRecord:
        """Return a JSON-compatible record."""
        return asdict(self)


@dataclass(frozen=True, slots=True)
class DatasetSpec:
    """Machine-readable source, access, licence and adapter declaration."""

    dataset_id: str
    canonical_name: str
    version: str
    source_url: str
    citation: str
    source_status: str
    licence_status: str
    acquisition_mode: str
    required_files: tuple[str, ...]
    graph_unit: str
    provenance: str
    blocker: str
    capabilities: DatasetCapabilities
    alternate_sources: tuple[str, ...] = ()

    def to_dict(self) -> JsonRecord:
        """Return a JSON-compatible record."""
        value = asdict(self)
        return value


@dataclass(frozen=True, slots=True)
class DatasetInspection:
    """Bounded metadata-first inspection result for a raw dataset directory."""

    dataset_id: str
    discovery_state: DatasetDiscoveryState
    raw_directory: str
    required_files: tuple[str, ...]
    present_files: tuple[str, ...]
    missing_files: tuple[str, ...]
    files: tuple[JsonRecord, ...]
    max_rows_per_file: int
    max_files: int

    def to_dict(self) -> JsonRecord:
        """Return a JSON-compatible record without materializing raw datasets."""
        return {
            "schema_version": "1.0.0",
            "dataset_id": self.dataset_id,
            "discovery_state": self.discovery_state.value,
            "raw_directory": self.raw_directory,
            "required_files": list(self.required_files),
            "present_files": list(self.present_files),
            "missing_files": list(self.missing_files),
            "files": list(self.files),
            "bounded": True,
            "limits": {
                "max_rows_per_file": self.max_rows_per_file,
                "max_files": self.max_files,
            },
        }
