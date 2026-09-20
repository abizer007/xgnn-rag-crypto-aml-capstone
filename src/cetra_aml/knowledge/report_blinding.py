"""Allowlisted, fail-closed assessment projection and synthetic label ingestion."""

from __future__ import annotations

import copy
import json
import random
import re
from collections.abc import Sequence
from typing import Any, Literal

from cetra_aml.knowledge.provenance import fingerprint, require
from cetra_aml.schema_validation import validate_record

DIMENSIONS = (
    "evidence_consistency",
    "investigative_usefulness",
    "clarity",
    "appropriate_uncertainty",
    "citation_usefulness",
    "risk_proof_distinction",
    "professional_tone",
)
_IDENTITY = re.compile(
    r"\b(?:gnn[ _-]*(?:only|rag)|llm[ _-]*only|model[ _-]*(?:only|plus[ _-]*rag)|qwen\w*|openai|anthropic|claude|gemini|gpt[ -]?\d\w*|huggingface|hybrid[ _-]*rrf|crossencoder|provider|retriever|generation method|quality score|citation precision|retrieval score|system label)\b",
    re.I,
)


def _check_text(value: str, tokens: Sequence[str]) -> None:
    require(not _IDENTITY.search(value), "BLINDING_IDENTITY_LEAK")
    require(
        not any(token.casefold() in value.casefold() for token in tokens if token),
        "BLINDING_IDENTITY_LEAK",
    )


def build_blinded_package(
    case_summary: str,
    reports: Sequence[dict[str, Any]],
    *,
    identity_tokens: Sequence[str],
    seed: int,
    scope: Literal["SYNTHETIC_TEST_ONLY", "HUMAN_REVIEW_TEMPLATE"] = "SYNTHETIC_TEST_ONLY",
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Return separate assessor and sealed mapping objects; never silently edit prose.

    Callers supply the complete identity inventory for their generation run. Any
    known identity embedded in prose causes rejection. Only prose and local E
    citations survive projection; metadata, IDs, scores and provenance do not.
    Textual style can still suggest a condition, requiring later blinding checks.
    """
    require(
        bool(identity_tokens) and all(t.strip() for t in identity_tokens),
        "IDENTITY_INVENTORY_REQUIRED",
    )
    require(bool(reports), "EMPTY_ASSESSMENT_PACKAGE")
    require(len({r["report_id"] for r in reports}) == len(reports), "DUPLICATE_REPORT_ID")
    _check_text(case_summary, identity_tokens)
    ordered = list(reports)
    random.Random(seed).shuffle(ordered)
    rows, mapping = [], []
    for index, report in enumerate(ordered, 1):
        content = report["content"]
        sections: list[dict[str, Any]] = []
        for section in (
            "model_risk_summary",
            "model_evidence",
            "external_evidence_findings",
            "uncertainties",
            "investigative_next_steps",
            "non_conclusion_notice",
        ):
            value = content.get(section, [])
            values = [value] if isinstance(value, str) else value
            require(isinstance(values, list), "INVALID_BLINDING_CONTENT")
            for item in values:
                if isinstance(item, str):
                    statement, refs = item, []
                else:
                    require(
                        isinstance(item, dict) and isinstance(item.get("statement"), str),
                        "INVALID_BLINDING_CONTENT",
                    )
                    statement, refs = item["statement"], item.get("evidence_ids", [])
                _check_text(statement, identity_tokens)
                require(
                    isinstance(refs, list)
                    and all(isinstance(r, str) and re.fullmatch(r"E[1-9][0-9]*", r) for r in refs),
                    "INVALID_BLINDED_CITATION",
                )
                sections.append({"text": statement, "citation_ids": list(refs)})
                if isinstance(item, dict) and item.get("uncertainty"):
                    _check_text(item["uncertainty"], identity_tokens)
                    sections.append({"text": item["uncertainty"], "citation_ids": []})
        snippets = []
        for citation in report.get("assessment_citations", []):
            eid, text = citation["evidence_id"], citation["text"]
            require(bool(re.fullmatch(r"E[1-9][0-9]*", eid)), "INVALID_BLINDED_CITATION")
            _check_text(text, identity_tokens)
            snippets.append({"citation_id": eid, "text": text})
        require(
            len({s["citation_id"] for s in snippets}) == len(snippets), "DUPLICATE_BLINDED_CITATION"
        )
        required_ids = {eid for s in sections for eid in s["citation_ids"]}
        require(
            required_ids <= {s["citation_id"] for s in snippets}, "BLINDED_CITATION_SNIPPET_MISSING"
        )
        label = f"Report {index}"
        rows.append({"label": label, "sections": sections, "citations": snippets})
        mapping.append(
            {
                "label": label,
                "report_id": report["report_id"],
                "report_fingerprint": fingerprint(report),
            }
        )
    package = {
        "schema_version": "1.0.0",
        "scope": scope,
        "case_summary": case_summary,
        "reports": rows,
        "rubric": {"dimensions": list(DIMENSIONS), "scale": [1, 2, 3, 4, 5]},
        "assessors_required": 2,
    }
    validate_record(package, "phase18_blinded_package")
    # Scan all projected strings as a final independent leak gate.
    _check_text(json.dumps(rows), identity_tokens)
    sealed = {
        "schema_version": "1.0.0",
        "package_fingerprint": fingerprint(package),
        "seed": seed,
        "mapping": mapping,
        "access": "COORDINATOR_ONLY_NEVER_ASSESSOR",
    }
    return package, sealed


def ingest_synthetic_assessments(
    records: Sequence[dict[str, Any]], package: dict[str, Any]
) -> list[dict[str, Any]]:
    """Validate fixture assessor rows, binding them to a package and report label."""
    validate_record(package, "phase18_blinded_package")
    require(package["scope"] == "SYNTHETIC_TEST_ONLY", "REAL_ASSESSMENT_NOT_AUTHORIZED")
    seen: set[tuple[str, str]] = set()
    for record in records:
        validate_record(record, "phase18_human_assessment")
        require(record["scope"] == "SYNTHETIC_TEST_ONLY", "REAL_ASSESSMENT_NOT_AUTHORIZED")
        require(
            record["package_fingerprint"] == fingerprint(package), "ASSESSMENT_PACKAGE_MISMATCH"
        )
        require(
            record["report_label"] in {r["label"] for r in package["reports"]},
            "UNKNOWN_REPORT_LABEL",
        )
        key = (record["assessor_id"], record["report_label"])
        require(key not in seen, "DUPLICATE_ASSESSMENT")
        seen.add(key)
    return copy.deepcopy(list(records))


def ingest_synthetic_support(
    records: Sequence[dict[str, Any]], *, report_fingerprint: str, claim_ids: set[str]
) -> dict[str, str]:
    """Validate fixture claim labels; absent claims remain absent, never guessed."""
    result = {}
    for record in records:
        validate_record(record, "phase18_human_support")
        require(record["scope"] == "SYNTHETIC_TEST_ONLY", "REAL_SUPPORT_NOT_AUTHORIZED")
        require(record["report_fingerprint"] == report_fingerprint, "SUPPORT_REPORT_MISMATCH")
        require(record["claim_id"] in claim_ids, "UNKNOWN_SUPPORT_CLAIM")
        require(record["claim_id"] not in result, "DUPLICATE_SUPPORT_CLAIM")
        result[record["claim_id"]] = record["label"]
    return result
