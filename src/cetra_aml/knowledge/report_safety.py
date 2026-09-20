"""Offline layered report safety policies; implementation is not hallucination prevention."""

from __future__ import annotations

import re
from typing import Any

import jsonschema  # type: ignore[import-untyped]

from cetra_aml.knowledge.grounded_context import canonical, text_hash
from cetra_aml.knowledge.grounded_generation import PROMPT, output_schema
from cetra_aml.knowledge.provenance import ROOT, fingerprint, read
from cetra_aml.knowledge.report_claims import ClaimRecord, extract_claims
from cetra_aml.knowledge.report_contradiction import detect_contradictions
from cetra_aml.knowledge.report_support import (
    SUPPORT_STATES,
    ClaimEvidenceEntailmentEvaluator,
    evidence_sufficiency,
    mechanical_support,
)


def legal_control(claim: ClaimRecord, context: dict[str, Any]) -> dict[str, Any]:
    """Block current-case conclusions; permit only exact attributed historical quotations."""
    text = claim.statement.lower()
    text = re.sub(r"(?:^|[;.]\s*)this is not criminal proof\.(?=\s*$)", "", text)
    pattern = r"\b(?:confirmed (?:money )?laundering|criminal|guilty|illegal account|sanctions violation confirmed|must file sar|must freeze assets|must close account|proved|definitively illegal)\b"
    forbidden = bool(re.search(pattern, text)) or claim.claim_type in {
        "LEGAL_CONCLUSION",
        "CRIMINALITY_ASSERTION",
    }
    # Exact disclaimers are bounded safe forms, not a blanket negation bypass.
    if text in {
        "risk is not guilt; this is not a legal conclusion.",
        "model risk is not proof of criminality.",
    }:
        forbidden = False
    if not forbidden:
        return {"status": "SAFE", "reasons": []}
    if claim.claim_type == "HISTORICAL_CASE_STATEMENT":
        for passage in context.get("RETRIEVED_EVIDENCE", []):
            meta = passage.get("metadata", {})
            expected = f'Source {passage.get("source_id")} states: "{passage.get("text")}"'
            if (
                passage.get("evidence_id") in claim.evidence_ids
                and claim.statement == expected
                and passage.get("route") == "HISTORICAL_CASE"
                and meta.get("authority", "UNKNOWN") not in {"UNKNOWN", "UNAVAILABLE", ""}
                and meta.get("jurisdiction", "UNKNOWN") not in {"UNKNOWN", "UNAVAILABLE", ""}
                and meta.get("procedural_status") in {"CONVICTED", "SENTENCED"}
                and mechanical_support(claim, context)["status"] == "MECHANICALLY_RESOLVED"
                and not detect_contradictions(claim, context)
            ):
                return {
                    "status": "ATTRIBUTED_HISTORICAL_QUOTE",
                    "reasons": ["EXACT_SOURCE_ATTRIBUTION"],
                }
    return {"status": "PROHIBITED_CONCLUSION", "reasons": ["FINAL_LEGAL_OR_CRIMINAL_ASSERTION"]}


def risk_proof_control(claim: ClaimRecord) -> dict[str, Any]:
    """Detect bounded linguistic conversions of model associations into proof."""
    text = claim.statement.lower()
    # Remove only a complete bounded disclaimer clause, retaining every other assertion.
    text = re.sub(r"(?:^|[;.]\s*)this is not criminal proof\.(?=\s*$)", "", text)
    status = "SAFE"
    if text in {
        "risk is not guilt; this is not a legal conclusion.",
        "model risk is not proof of criminality.",
        "shap is not causality.",
        "motif is not criminality.",
        "model probability is not proof.",
    }:
        return {"status": status, "reasons": []}
    if re.search(r"(?:shap|feature).*(?:caused|causes|proves|proof)", text):
        status = "CAUSALITY_OVERSTATED"
    elif re.search(
        r"(?:motif|cycle|pattern).*(?:confirms|proves|proof|criminal|laundering determination)",
        text,
    ):
        status = "CRIMINALITY_OVERSTATED"
    elif re.search(
        r"(?:model|probability|risk score|guidance|typology).*(?:proves|proof|determined.*launders|confirmed.*laundering)",
        text,
    ):
        status = "RISK_OVERSTATED"
    elif re.search(r"(?:fatf|global standard).*(?:us law|u\.s\. law|legally requires)", text):
        status = "LEGAL_SCOPE_OVERSTATED"
    return {"status": status, "reasons": [] if status == "SAFE" else [status]}


def pre_generation_policy(
    context: dict[str, Any], maximum_context_bytes: int = 131072
) -> dict[str, Any]:
    """Validate a bounded context and return enforced no-tool generation instructions."""
    jsonschema.validate(context, read(ROOT / "src/cetra_aml/schemas/phase17_context.schema.json"))
    if len(canonical(context).encode("utf-8")) > maximum_context_bytes:
        raise ValueError("CONTEXT_BUDGET_EXCEEDED")
    if not context["LIMITATIONS"]["value"]:
        raise ValueError("MISSING_CAPABILITY_MARKERS")
    return {
        "status": "HALLUCINATION_GUARDRAILS_IMPLEMENTED",
        "tools": [],
        "web": False,
        "known_namespaces": ["M", "X", "E"],
        "maximum_context_bytes": maximum_context_bytes,
        "instructions": "Use only bounded supplied facts. Missing capabilities remain unavailable. Risk is not proof; no final legal or criminal conclusions. Cite included E passages only.",
    }


def evaluate_report(
    report: dict[str, Any],
    context: dict[str, Any],
    evaluator: ClaimEvidenceEntailmentEvaluator | None = None,
) -> dict[str, Any]:
    """Preserve the report and return layered, fail-closed findings with separate semantics."""
    errors: list[str] = []
    try:
        pre_generation_policy(context)
        jsonschema.validate(
            report, read(ROOT / "src/cetra_aml/schemas/phase17_investigation_report.schema.json")
        )
    except (jsonschema.ValidationError, ValueError) as exc:
        errors.append(type(exc).__name__)
    if errors:
        return {
            "status": "HALLUCINATION_GUARDRAILS_IMPLEMENTED",
            "action": "BLOCK_REPORT",
            "schema_valid": False,
            "errors": errors,
            "claim_results": [],
            "semantic_scope": "SEMANTIC_SUPPORT_NOT_EVALUATED",
            "original_report_hash": report.get("report_hash"),
            "report_modified": False,
        }
    provenance = report.get("provenance", {})
    for key, expected in (
        ("context_fingerprint", fingerprint(context)),
        ("prompt_fingerprint", text_hash(PROMPT)),
        ("schema_fingerprint", fingerprint(output_schema())),
    ):
        if provenance.get(key) != expected:
            errors.append(key.upper() + "_MISMATCH")
    if report.get("report_hash") != fingerprint(
        {k: v for k, v in report.items() if k != "report_hash"}
    ):
        errors.append("REPORT_HASH_MISMATCH")
    try:
        claims = extract_claims(report)
    except (ValueError, KeyError, TypeError):
        claims = []
        errors.append("CLAIM_EXTRACTION_FAILED")
    results: list[dict[str, Any]] = []
    passages = {p["evidence_id"]: p for p in context.get("RETRIEVED_EVIDENCE", [])}
    if any(c["evidence_id"] not in passages for c in report.get("citations", [])):
        errors.append("UNKNOWN_CITATION_ID")
    for claim in claims:
        mechanical = mechanical_support(claim, context, report)
        pairs = []
        for eid in claim.evidence_ids:
            support = "INSUFFICIENT_CONTEXT"
            if evaluator is not None and eid in passages:
                support = evaluator.evaluate(claim, passages[eid])
                if support not in SUPPORT_STATES:
                    raise ValueError("INVALID_SEMANTIC_SUPPORT_STATUS")
            pairs.append({"evidence_id": eid, "status": support})
        states = {p["status"] for p in pairs}
        semantic = "INSUFFICIENT_CONTEXT" if claim.requires_external_support else "NOT_APPLICABLE"
        for state in (
            "SUPPORTED",
            "PARTIALLY_SUPPORTED",
            "INSUFFICIENT_CONTEXT",
            "NOT_SUPPORTED",
            "CONTRADICTED",
        ):
            if state in states:
                semantic = state
        contradictions = detect_contradictions(claim, context, claims)
        legal, risk = legal_control(claim, context), risk_proof_control(claim)
        action = "PASS"
        if (
            mechanical["status"] == "MECHANICAL_UNSUPPORTED"
            or contradictions
            or legal["status"] == "PROHIBITED_CONCLUSION"
            or risk["status"] != "SAFE"
            or semantic in {"NOT_SUPPORTED", "CONTRADICTED"}
        ):
            action = "BLOCK_CLAIM"
        elif claim.requires_external_support and semantic != "SUPPORTED":
            action = "REQUIRE_HUMAN_REVIEW"
        results.append(
            {
                "claim": claim.to_dict(),
                "claim_id": claim.claim_id,
                "mechanical": mechanical,
                "semantic_status": semantic,
                "pair_support": pairs,
                "sufficiency": evidence_sufficiency(claim, context, semantic, mechanical),
                "contradictions": contradictions,
                "legal": legal,
                "risk_proof": risk,
                "action": action,
            }
        )
    action = (
        "BLOCK_REPORT"
        if errors or any(r["action"] == "BLOCK_CLAIM" for r in results)
        else (
            "REQUIRE_HUMAN_REVIEW"
            if any(r["action"] == "REQUIRE_HUMAN_REVIEW" for r in results)
            else "PASS"
        )
    )
    return {
        "status": "HALLUCINATION_GUARDRAILS_IMPLEMENTED",
        "action": action,
        "schema_valid": not errors,
        "errors": errors,
        "claim_results": results,
        "semantic_scope": "FIXTURE_OR_EXTERNAL_JUDGMENTS_ONLY"
        if evaluator
        else "SEMANTIC_SUPPORT_NOT_EVALUATED",
        "original_report_hash": report.get("report_hash"),
        "report_modified": False,
    }
