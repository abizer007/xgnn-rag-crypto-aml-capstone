"""Versioned deterministic claim units; no generative claim extraction."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

CLAIM_TYPES = (
    "MODEL_FACT",
    "MODEL_ATTRIBUTION",
    "STRUCTURAL_OBSERVATION",
    "MOTIF_OBSERVATION",
    "EXTERNAL_EVIDENCE_SUMMARY",
    "REGULATORY_STATEMENT",
    "HISTORICAL_CASE_STATEMENT",
    "THREAT_INTELLIGENCE_STATEMENT",
    "INVESTIGATIVE_SUGGESTION",
    "UNCERTAINTY_STATEMENT",
    "LEGAL_CONCLUSION",
    "CRIMINALITY_ASSERTION",
)
EXTERNAL_TYPES = frozenset(CLAIM_TYPES[4:8]) | {"LEGAL_CONCLUSION", "CRIMINALITY_ASSERTION"}
MODEL_TYPES = frozenset(CLAIM_TYPES[:4])


@dataclass(frozen=True)
class ClaimRecord:
    """An immutable structured statement; classification does not imply truth."""

    claim_id: str
    report_section: str
    statement: str
    claim_type: str
    reference_ids: tuple[str, ...] = ()
    evidence_ids: tuple[str, ...] = ()
    model_reference_ids: tuple[str, ...] = ()
    requires_external_support: bool = False
    legal_risk_class: str = "UNASSESSED"
    risk_proof_class: str = "UNASSESSED"
    source_scope: str = "UNKNOWN"
    verification_status: str = "UNVERIFIED"
    schema_version: str = "1.0.0"

    def __post_init__(self) -> None:
        if self.claim_type not in CLAIM_TYPES or not self.claim_id or not self.statement:
            raise ValueError("INVALID_CLAIM")
        for field in ("reference_ids", "evidence_ids", "model_reference_ids"):
            object.__setattr__(self, field, tuple(dict.fromkeys(getattr(self, field))))
        if self.claim_type in EXTERNAL_TYPES and not self.requires_external_support:
            object.__setattr__(self, "requires_external_support", True)

    def to_dict(self) -> dict[str, Any]:
        """Return JSON-compatible schema fields."""
        value = asdict(self)
        for field in ("reference_ids", "evidence_ids", "model_reference_ids"):
            value[field] = list(value[field])
        return value


def extract_claims(report: dict[str, Any]) -> list[ClaimRecord]:
    """Extract all narrative fields from Phase17 JSON, never from Markdown."""
    content = report.get("content", report)
    claims: list[ClaimRecord] = []
    for index, item in enumerate(content.get("model_evidence", []), 1):
        refs = tuple(item.get("reference_ids", []))
        claims.append(
            ClaimRecord(
                f"model-{index}", "model_evidence", item["statement"], "MODEL_FACT", refs, (), refs
            )
        )
    types = {
        "REGULATION_TYPOLOGY": "REGULATORY_STATEMENT",
        "HISTORICAL_CASE": "HISTORICAL_CASE_STATEMENT",
        "THREAT_INTELLIGENCE": "THREAT_INTELLIGENCE_STATEMENT",
    }
    for item in content.get("external_evidence_findings", []):
        refs = tuple(item.get("evidence_ids", []))
        claims.append(
            ClaimRecord(
                item["claim_id"],
                "external_evidence_findings",
                item["statement"],
                types.get(item.get("scope"), "EXTERNAL_EVIDENCE_SUMMARY"),
                refs,
                refs,
                source_scope=item.get("scope", "UNKNOWN"),
            )
        )
        if item.get("uncertainty"):
            claims.append(
                ClaimRecord(
                    item["claim_id"] + "-uncertainty",
                    "finding_uncertainty",
                    item["uncertainty"],
                    "UNCERTAINTY_STATEMENT",
                )
            )
    for section, kind in (
        ("model_risk_summary", "MODEL_FACT"),
        ("non_conclusion_notice", "UNCERTAINTY_STATEMENT"),
        ("uncertainties", "UNCERTAINTY_STATEMENT"),
        ("investigative_next_steps", "INVESTIGATIVE_SUGGESTION"),
    ):
        values = content.get(section, [])
        if isinstance(values, str):
            values = [values]
        for index, value in enumerate(values, 1):
            # Phase17 summary has no inline IDs: link its structured model findings.
            refs = (
                tuple(
                    dict.fromkeys(
                        ref
                        for item in content.get("model_evidence", [])
                        for ref in item.get("reference_ids", [])
                    )
                )
                if section == "model_risk_summary"
                else ()
            )
            claims.append(
                ClaimRecord(
                    f"{section}-{index}",
                    section,
                    value,
                    kind,
                    reference_ids=refs,
                    model_reference_ids=refs,
                )
            )
    if len({c.claim_id for c in claims}) != len(claims):
        raise ValueError("DUPLICATE_CLAIM_ID")
    return claims
