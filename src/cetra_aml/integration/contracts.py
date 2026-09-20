"""Versioned integration types and explicit capability absence."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import StrEnum
from typing import Any, Protocol

from cetra_aml.knowledge.provenance import require


class Status(StrEnum):
    """A capability decision is separate from a case's final outcome."""

    SUPPORTED = "SUPPORTED"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    EVIDENCE_GATED = "UNAVAILABLE_EVIDENCE_GATED"
    NOT_PERSISTED = "UNAVAILABLE_ARTIFACT_NOT_PERSISTED"
    PROVIDER_BLOCKED = "UNAVAILABLE_PROVIDER_RESOURCE_BLOCKED"
    RIGHTS = "BLOCKED_RIGHTS"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED_DEPENDENCY"


@dataclass(frozen=True)
class Evidence:
    """Absent evidence has null content, never a fake object or numeric zero."""

    status: Status
    value: Any = None
    reason: str | None = None

    def __post_init__(self) -> None:
        require(
            (self.status == Status.SUPPORTED and self.value not in (None, {}, []))
            or (self.status != Status.SUPPORTED and self.value is None and bool(self.reason)),
            "INVALID_CAPABILITY_CONTENT",
        )

    def record(self) -> dict[str, Any]:
        """Return JSON-compatible fields."""
        return asdict(self)


@dataclass(frozen=True)
class DetectionEvidence:
    """Task-specific detector score; never a cross-dataset guilt probability."""

    target_unit: str
    task_id: str
    model_id: str
    model_family: str
    raw_score: float
    dataset: str
    artifact_fingerprint: str
    prediction_scope: str
    calibration_id: str | None
    comparability: str = "NOT_CROSS_DATASET_COMPARABLE"


class DetectionProvider(Protocol):
    """Consume a registered saved prediction without executing a model."""

    def bind(self, case: dict[str, Any]) -> Evidence:
        """Validate identity and return evidence or explicit absence."""
        ...


@dataclass(frozen=True)
class CaseInput:
    """Frozen case identity and source digest supplied to the pipeline."""

    case_id: str
    dataset: str
    artifact_fingerprint: str


STAGES = (
    "artifact_loading",
    "prediction",
    "governance",
    "explanation",
    "query_alignment",
    "retrieval",
    "investigation_context",
    "report",
    "report_safety",
    "package_serialization",
)
PROVISIONAL = "PROVISIONAL_PENDING_PHASE16_AND_PHASE17"
CONFIG = "configs/integration/phase19_provisional_v1.yaml"
LOCAL = "data/investigations/phase19-provisional-v1-locked"
