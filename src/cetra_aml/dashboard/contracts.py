"""Immutable display contracts and conservative investigator language."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

BANNER = (
    "CETRA-AML RESEARCH PROTOTYPE | Provisional investigation-support interface. "
    "Model risk is not proof of criminal activity. Human review is required. "
    "Retrieval is provisional pending Phase16 evaluation. "
    "No real generated investigation report is currently available."
)
RISK_NOTICE = (
    "This score represents model-estimated risk for this specific prediction task. "
    "It is not a probability of guilt or proof of money laundering. "
    "Probabilities are not directly comparable across datasets/tasks."
)
HISTORY_NOTICE = (
    "HISTORICAL CASE CANDIDATES: Retrieved as potentially relevant historical context. "
    "Not an established match to the present case. No human-validated similarity."
)
PANELS = (
    "Overview",
    "Graph",
    "Transactions / Structure",
    "Timeline",
    "Risk & Confidence",
    "Explanation",
    "Evidence",
    "Historical Cases",
    "Report",
    "Provenance / Audit",
    "Feedback",
)


@dataclass(frozen=True)
class DashboardCapability:
    """Availability is separate from content; missing values never become zero."""

    status: str
    reason: str | None
    content_json: str = "null"

    @property
    def value(self) -> Any:
        """Return an isolated display copy, preserving the immutable contract."""
        return json.loads(self.content_json)


@dataclass(frozen=True)
class DashboardCaseView:
    """Deterministic approved projection, with no mutable scientific references."""

    package_id: str
    package_hash: str
    case_id: str
    dataset: str
    target_unit: str
    pipeline_status: str
    fixture_only: bool
    display_json: str

    @property
    def display(self) -> dict[str, Any]:
        """Return a defensive copy of approved display fields."""
        return dict(json.loads(self.display_json))

    def capability(self, name: str) -> DashboardCapability:
        """Retrieve a typed view without inferring scientific availability."""
        item = self.display[name]
        return DashboardCapability(item["status"], item["reason"], json.dumps(item["value"]))
