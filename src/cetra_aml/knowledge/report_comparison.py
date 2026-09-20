"""Isolated, equally bounded P126 comparison inputs; no model execution."""

from __future__ import annotations

import copy
from typing import Any

from cetra_aml.knowledge.provenance import fingerprint, require
from cetra_aml.schema_validation import validate_record

CONDITIONS = ("MODEL_ONLY", "LLM_ONLY", "MODEL_PLUS_RAG")
BASE_FIELDS = (
    "CASE",
    "MODEL_RISK",
    "GOVERNANCE",
    "MODEL_EXPLANATION",
    "STRUCTURAL_CONTEXT",
    "MOTIF_CONTEXT",
)


def build_comparison_matrix(
    base_context: dict[str, Any], *, output_schema_id: str, max_output_tokens: int
) -> dict[str, Any]:
    """Project common case/model facts and vary only evidence and generation mechanism.

    Unknown top-level inputs fail closed, preventing hidden evidence channels. No
    tools/web access is permitted. MODEL_ONLY uses deterministic rendering.
    """
    require(max_output_tokens > 0, "INVALID_OUTPUT_CAP")
    allowed = {
        *BASE_FIELDS,
        "RETRIEVED_EVIDENCE",
        "schema_version",
        "retriever_selection_status",
        "MISSING_CAPABILITIES",
        "budget",
        "PROVENANCE",
        "LIMITATIONS",
    }
    require(set(base_context) <= allowed, "UNDECLARED_COMPARISON_CONTEXT_FIELD")
    require(all(k in base_context for k in BASE_FIELDS), "MISSING_COMMON_FACTS")
    common = {k: copy.deepcopy(base_context[k]) for k in BASE_FIELDS}
    # Phase17 origin wrappers have a closed shape. Evidence must use the dedicated channel.
    for value in common.values():
        require(isinstance(value, dict), "INVALID_FACT_WRAPPER")
        require(
            set(value)
            <= {"origin_type", "origin_id", "artifact_fingerprint", "value", "reference_id"},
            "UNDECLARED_FACT_WRAPPER_FIELD",
        )
        require("value" in value, "MISSING_FACT_VALUE")
    rows = []
    for condition in CONDITIONS:
        rows.append(
            {
                "condition": condition,
                "case_fingerprint": fingerprint(common["CASE"]),
                "common_facts_fingerprint": fingerprint(common),
                "context": {
                    **copy.deepcopy(common),
                    "RETRIEVED_EVIDENCE": copy.deepcopy(base_context.get("RETRIEVED_EVIDENCE", []))
                    if condition == "MODEL_PLUS_RAG"
                    else [],
                },
                "generation_method": "DETERMINISTIC_NON_LLM"
                if condition == "MODEL_ONLY"
                else "BOUNDED_LLM_FUTURE_ONLY",
                "output_schema_id": output_schema_id,
                "max_output_tokens": max_output_tokens,
                "tools_allowed": False,
                "web_allowed": False,
            }
        )
    result = {
        "schema_version": "1.0.0",
        "status": "IMPLEMENTATION_ONLY_NO_REAL_COMPARISON",
        "conditions": rows,
    }
    validate_record(result, "phase18_comparison")
    return result


def render_model_only(context: dict[str, Any], *, max_output_tokens: int = 2048) -> dict[str, Any]:
    """Render common structured facts without a provider or external evidence.

    UTF-8 byte length is a conservative output bound for the expected byte-level
    tokenizer; no truncation silently removes claims. A future provider adapter
    must additionally enforce its own tokenizer cap under the same matrix budget.
    """
    from cetra_aml.knowledge.grounded_context import canonical
    from cetra_aml.knowledge.grounded_generation import output_schema, validate_content

    matrix = build_comparison_matrix(
        context,
        output_schema_id="phase17_investigation_report",
        max_output_tokens=max_output_tokens,
    )
    bounded = matrix["conditions"][0]["context"]
    risk = bounded["MODEL_RISK"]["value"]
    governance = bounded["GOVERNANCE"]["value"]
    content = {
        **bounded["CASE"]["value"],
        "model_risk_summary": "Saved model indicators require human interpretation; risk is not guilt.",
        "model_evidence": [
            {
                "statement": "Saved calibrated probability: "
                + str(risk.get("calibrated_probability", "UNAVAILABLE"))
                + ".",
                "reference_ids": [bounded["MODEL_RISK"]["reference_id"]],
            },
            {
                "statement": "Saved alert tier: "
                + str(governance.get("alert_tier", "UNAVAILABLE"))
                + "; abstention: "
                + str(governance.get("abstain", "UNAVAILABLE"))
                + ".",
                "reference_ids": [bounded["GOVERNANCE"]["reference_id"]],
            },
        ],
        "external_evidence_findings": [],
        "uncertainties": [
            "External evidence is unavailable in this condition. SHAP is not causality."
        ],
        "investigative_next_steps": ["A human investigator should verify available records."],
        "non_conclusion_notice": "Model probability is not proof of criminality or a legal conclusion.",
    }
    validate_content(content, bounded, output_schema())
    require(len(canonical(content).encode("utf-8")) <= max_output_tokens, "OUTPUT_BUDGET_EXCEEDED")
    return content
