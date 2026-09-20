"""Conservative deterministic parity checks; unrestricted semantics remain unassessed."""

from __future__ import annotations

import re
from collections.abc import Sequence
from typing import Any

from cetra_aml.knowledge.report_claims import ClaimRecord


def detect_contradictions(
    claim: ClaimRecord, context: dict[str, Any], claims: Sequence[ClaimRecord] = ()
) -> list[dict[str, Any]]:
    """Flag structured metadata conflicts and a bounded explicit assertion vocabulary."""
    findings: list[dict[str, Any]] = []
    text = claim.statement.lower()

    def flag(kind: str, reason: str) -> None:
        findings.append({"claim_id": claim.claim_id, "type": kind, "reason": reason})

    gov = context.get("GOVERNANCE", {}).get("value", {})
    if isinstance(gov, dict) and (
        gov.get("abstain") or "LOW_CONFIDENCE" in str(gov.get("alert_tier", ""))
    ):
        if "high confidence" in text or "no abstention" in text:
            flag(
                "GOVERNANCE_CONTRADICTION",
                "Report confidence conflicts with abstention/low-confidence governance",
            )
    model = context.get("MODEL_RISK", {}).get("value", {})
    if isinstance(model, dict):
        for label, field in (
            ("probability", "calibrated_probability"),
            ("risk score", "base_score"),
        ):
            match = re.search(rf"{label}\s*(?:is|of|=|:)\s*(0(?:\.\d+)?|1(?:\.0+)?)\b", text)
            if match and field in model and float(match[1]) != model[field]:
                flag("MODEL_VALUE_CONTRADICTION", f"{field} differs from saved model value")
    limitations = str(context.get("LIMITATIONS", {}).get("value", "")).upper()
    if "SYNTHETIC" in limitations and (
        "real-world laundering" in text or "real transaction" in text
    ):
        flag(
            "SYNTHETIC_REALITY_CONTRADICTION", "Synthetic context described as real-world evidence"
        )
    if "sanctions match" in text or "sanctions violation confirmed" in text:
        flag("GOVERNANCE_CONTRADICTION", "Phase17 provides no verified sanctions lookup capability")
    if ("feature" in text or "shap" in text) and ("proves" in text or "caused laundering" in text):
        flag(
            "SEMANTIC_PROVENANCE_CONTRADICTION",
            "Feature attribution does not establish causal laundering semantics",
        )
    if "sanctions match" in text or "sanctions violation confirmed" in text:
        flag("LEGAL_SCOPE_CONTRADICTION", "No sanctions determination capability exists")
    for passage in context.get("RETRIEVED_EVIDENCE", []):
        if passage["evidence_id"] not in claim.evidence_ids:
            continue
        meta = passage.get("metadata", {})
        status = meta.get("procedural_status", "UNKNOWN")
        if status in {"CHARGED", "INDICTED", "ALLEGED", "CIVIL_FORFEITURE_ALLEGED"} and re.search(
            r"\b(?:was |were |is )?(?:convicted|sentenced|found guilty)\b", text
        ):
            if not re.search(r"\bnot (?:convicted|sentenced|found guilty)\b", text):
                flag("PROCEDURAL_STATUS_CONTRADICTION", f"Source status is {status}")
        jurisdiction = meta.get("jurisdiction", "UNKNOWN")
        if jurisdiction == "GLOBAL_STANDARD" and re.search(
            r"\b(?:us|u\.s\.|united states) (?:law|federal|requirement)", text
        ):
            flag("JURISDICTION_CONTRADICTION", "Global standard represented as US domestic law")
        if meta.get("currentness") in {
            "OUTDATED",
            "SUPERSEDED",
            "UNKNOWN",
            "UNAVAILABLE",
        } and re.search(
            r"\b(?:current law|currently requires|current requirement|is current|applies today)\b",
            text,
        ):
            flag(
                "CURRENTNESS_CONTRADICTION", "Currentness assertion unsupported by version metadata"
            )
        if claim.source_scope not in {"UNKNOWN", passage.get("route")}:
            flag("LEGAL_SCOPE_CONTRADICTION", "Claim scope differs from passage route")
    for other in claims:
        if other.claim_id == claim.claim_id:
            continue
        pattern = r"(?:model )?probability\s*(?:is|of|=|:)\s*(0(?:\.\d+)?|1(?:\.0+)?)\b"
        value = re.search(pattern, text)
        other_value = re.search(pattern, other.statement.lower())
        if value and other_value and float(value[1]) != float(other_value[1]):
            flag("INTERNAL_REPORT_CONTRADICTION", f"Probability conflicts with {other.claim_id}")
        for token in ("high confidence", "low confidence"):
            opposite = "low confidence" if token == "high confidence" else "high confidence"
            if token in text and opposite in other.statement.lower():
                flag("INTERNAL_REPORT_CONTRADICTION", f"Confidence conflicts with {other.claim_id}")
    return findings
