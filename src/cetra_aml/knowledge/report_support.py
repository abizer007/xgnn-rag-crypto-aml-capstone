"""Separate mechanical provenance, semantic judgments and investigative sufficiency."""

from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any, Protocol

from cetra_aml.knowledge.grounded_context import text_hash
from cetra_aml.knowledge.report_claims import MODEL_TYPES, ClaimRecord

SUPPORT_STATES = (
    "SUPPORTED",
    "PARTIALLY_SUPPORTED",
    "NOT_SUPPORTED",
    "CONTRADICTED",
    "INSUFFICIENT_CONTEXT",
    "NOT_APPLICABLE",
)


class ClaimEvidenceEntailmentEvaluator(Protocol):
    """Future adapter interface; mechanical resolution cannot supply semantic truth."""

    def evaluate(self, claim: ClaimRecord, evidence: dict[str, Any]) -> str:
        """Return a support state for one claim/passage pair."""
        ...


class FixtureEntailmentEvaluator:
    """Explicit synthetic oracle with fail-closed missing pair labels."""

    def __init__(self, labels: Mapping[tuple[str, str], str], *, fixture_only: bool = True) -> None:
        if not fixture_only or any(v not in SUPPORT_STATES for v in labels.values()):
            raise ValueError("SYNTHETIC_TEST_ONLY")
        self.labels = dict(labels)

    def evaluate(self, claim: ClaimRecord, evidence: dict[str, Any]) -> str:
        """Look up a frozen synthetic label, never infer entailment from citation."""
        if evidence.get("fixture_status") != "SYNTHETIC_TEST_ONLY":
            raise ValueError("FIXTURE_ORACLE_REQUIRES_SYNTHETIC_EVIDENCE")
        return self.labels.get((claim.claim_id, evidence["evidence_id"]), "INSUFFICIENT_CONTEXT")


def mechanical_support(
    claim: ClaimRecord, context: dict[str, Any], report: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Check bounded-context membership and citation lineage, not external source truth."""
    external = claim.requires_external_support
    refs = claim.evidence_ids if external else claim.model_reference_ids
    reasons: list[str] = []
    if not external and claim.claim_type not in MODEL_TYPES:
        return {"status": "NOT_REQUIRED", "reasons": [], "scope": "MECHANICAL_ONLY_NOT_ENTAILMENT"}
    if (external and claim.model_reference_ids) or (not external and claim.evidence_ids):
        reasons.append("WRONG_NAMESPACE")
    if set(claim.reference_ids) != set(claim.evidence_ids) | set(claim.model_reference_ids):
        reasons.append("REFERENCE_SET_MISMATCH")
    if not refs:
        reasons.append("MISSING_REFERENCE")
    evidence = {p["evidence_id"]: p for p in context.get("RETRIEVED_EVIDENCE", [])}
    models = {
        v["reference_id"]: v
        for v in context.values()
        if isinstance(v, dict) and "reference_id" in v
    }
    if len(evidence) != len(context.get("RETRIEVED_EVIDENCE", [])):
        reasons.append("DUPLICATE_EVIDENCE_ID")
    if report is not None and len({p["evidence_id"] for p in report.get("citations", [])}) != len(
        report.get("citations", [])
    ):
        reasons.append("DUPLICATE_CITATION_ID")
    citations = {p["evidence_id"]: p for p in report.get("citations", [])} if report else {}
    for ref in refs:
        if not re.fullmatch(r"E[1-9][0-9]*" if external else r"[MX][1-9][0-9]*", ref):
            reasons.append("WRONG_NAMESPACE")
            continue
        p = (evidence if external else models).get(ref)
        if p is None:
            reasons.append("REFERENCE_NOT_IN_CONTEXT")
            continue
        if external:
            if not p.get("text"):
                reasons.append("PASSAGE_NOT_INCLUDED")
            elif text_hash(p["text"]) != p.get("text_sha256"):
                reasons.append("TEXT_CHECKSUM_MISMATCH")
            if (
                not p.get("anchor_ids")
                or not p.get("source_id")
                or not re.fullmatch(r"[a-f0-9]{64}", str(p.get("source_sha256", "")))
            ):
                reasons.append("BROKEN_PROVENANCE")
            if report is not None:
                citation = citations.get(ref)
                if citation is None:
                    reasons.append("MISSING_CITATION")
                elif any(
                    citation.get(k) != p.get(k)
                    for k in (
                        "chunk_id",
                        "source_id",
                        "source_sha256",
                        "text_sha256",
                        "anchor_ids",
                        "pdf_pages",
                        "metadata",
                        "route",
                    )
                ):
                    reasons.append("CITATION_PROVENANCE_MISMATCH")
        elif not re.fullmatch(r"[a-f0-9]{64}", str(p.get("artifact_fingerprint", ""))):
            reasons.append("BROKEN_MODEL_PROVENANCE")
    return {
        "status": "MECHANICAL_UNSUPPORTED" if reasons else "MECHANICALLY_RESOLVED",
        "reasons": sorted(set(reasons)),
        "scope": "MECHANICAL_ONLY_NOT_ENTAILMENT",
    }


def evidence_sufficiency(
    claim: ClaimRecord,
    context: dict[str, Any],
    semantic_status: str,
    mechanical: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Apply frozen report-investigation policy; never courtroom or filing sufficiency."""
    if semantic_status not in SUPPORT_STATES:
        raise ValueError("INVALID_SEMANTIC_SUPPORT_STATUS")
    mech = mechanical if mechanical is not None else mechanical_support(claim, context)
    reasons: list[str] = []
    if claim.claim_type in {"LEGAL_CONCLUSION", "CRIMINALITY_ASSERTION"}:
        status, reasons = "INSUFFICIENT", ["PROHIBITED_CONCLUSION"]
    elif mech["status"] == "NOT_REQUIRED":
        status = "NOT_REQUIRED"
    elif mech["status"] != "MECHANICALLY_RESOLVED":
        status, reasons = "INSUFFICIENT", list(mech["reasons"])
    elif not claim.requires_external_support:
        status = "SUFFICIENT"
    elif semantic_status in {"INSUFFICIENT_CONTEXT", "NOT_APPLICABLE"}:
        status, reasons = "UNVERIFIABLE", ["SEMANTIC_SUPPORT_UNAVAILABLE"]
    elif semantic_status in {"NOT_SUPPORTED", "CONTRADICTED"}:
        status, reasons = "INSUFFICIENT", [semantic_status]
    else:
        status = "PARTIAL" if semantic_status == "PARTIALLY_SUPPORTED" else "SUFFICIENT"
        passages = [
            p
            for p in context.get("RETRIEVED_EVIDENCE", [])
            if p["evidence_id"] in claim.evidence_ids
        ]
        for p in passages:
            metadata = p.get("metadata", {})
            if claim.source_scope not in {"UNKNOWN", p.get("route")}:
                reasons.append("SOURCE_SCOPE_MISMATCH")
            if claim.claim_type == "REGULATORY_STATEMENT" and metadata.get(
                "jurisdiction", "UNKNOWN"
            ) in {"UNKNOWN", "UNAVAILABLE", ""}:
                reasons.append("JURISDICTION_UNAVAILABLE")
            if metadata.get("authority", "UNKNOWN") in {"UNKNOWN", "UNAVAILABLE"}:
                reasons.append("AUTHORITY_UNAVAILABLE")
            if metadata.get("currentness") in {"OUTDATED", "SUPERSEDED"}:
                reasons.append("SOURCE_NOT_CURRENT")
            if metadata.get("currentness") in {"UNKNOWN", "UNAVAILABLE", None}:
                reasons.append("CURRENTNESS_UNVERIFIED")
            if claim.claim_type == "HISTORICAL_CASE_STATEMENT" and metadata.get(
                "procedural_status", "UNKNOWN"
            ) in {"UNKNOWN", "UNAVAILABLE"}:
                reasons.append("PROCEDURAL_STATUS_UNAVAILABLE")
        if reasons:
            status = "PARTIAL"
        if any(
            reason in reasons
            for reason in (
                "AUTHORITY_UNAVAILABLE",
                "CURRENTNESS_UNVERIFIED",
                "PROCEDURAL_STATUS_UNAVAILABLE",
                "JURISDICTION_UNAVAILABLE",
            )
        ):
            status = "UNVERIFIABLE"
    return {
        "claim_id": claim.claim_id,
        "classification": status,
        "scope": "INVESTIGATIVE_EVIDENCE_SUFFICIENCY",
        "reasons": sorted(set(reasons)),
        "independent_source_count": len(
            {
                p["source_id"]
                for p in context.get("RETRIEVED_EVIDENCE", [])
                if p["evidence_id"] in claim.evidence_ids
            }
        ),
    }
