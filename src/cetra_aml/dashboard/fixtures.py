"""Hand-authored fictional UI packages; no pipeline, model or provider invocation."""

from __future__ import annotations

import hashlib
from typing import Any

from cetra_aml.dashboard.view_models import absent
from cetra_aml.integration.package import validate_package
from cetra_aml.knowledge.provenance import fingerprint
from cetra_aml.schema_validation import validate_record


def supported(value: Any) -> dict[str, Any]:
    """Wrap explicit fictional saved evidence in the existing Phase19 contract."""
    return {"status": "SUPPORTED", "reason": None, "value": value}


def fixture_package(dataset: str = "ethereum", *, full: bool = True) -> dict[str, Any]:
    """Create isolated fictional UI data, visibly distinguished from real investigations."""
    case_id = "SYNTHETIC-UI-" + dataset
    targets = {
        "ethereum": "account_address",
        "elliptic2": "connected_component_subgraph",
        "amlsim": "synthetic_source_subgraph",
    }
    events = [
        {"id": "fictional-t1", "source": "node-a", "target": "node-c", "step": 1, "amount": 12},
        {"id": "fictional-t2", "source": "node-b", "target": "node-c", "step": 3, "amount": 7},
    ]
    payload = {
        "schema_version": "1.0.0",
        "scope": "SYNTHETIC UI FIXTURE",
        "graph": {
            "nodes": [{"id": n} for n in ("node-a", "node-b", "node-c")],
            "edges": [
                {"id": e["id"], "source": e["source"], "target": e["target"]} for e in events
            ],
            "highlight_edges": ["fictional-t1", "fictional-t2"],
            "highlight_type": "MOTIF FOOTPRINT",
        },
        "transactions": events,
        "timeline": events,
    }
    structure = supported(
        {
            "type": "STRUCTURAL_CONTEXT",
            "explanation_method": "STRUCTURAL_SUMMARY",
            "content": {
                "node_count": 3,
                "transaction_count": 2,
                "time_span_source_units": 2,
                **({"dashboard_display": payload} if full else {}),
            },
        }
    )
    feature = supported(
        {
            "type": "FEATURE_ATTRIBUTION",
            "explanation_method": "TreeSHAP",
            "content": {
                "features": [
                    {"anonymous_feature_id": "fixture-feature-01", "shap_value": 0.1},
                    {"anonymous_feature_id": "fixture-feature-02", "shap_value": -0.2},
                ]
            },
        }
    )
    motifs = supported(
        {
            "type": "MOTIF_CONTEXT",
            "explanation_method": "MOTIF_CONTEXT",
            "content": [
                {"motif_id": "fictional-fan-in", "status": "SYNTHETIC_STRUCTURAL_DIAGNOSTIC"}
            ],
        }
    )
    report_content = {
        "case_id_hash": case_id,
        "dataset": dataset,
        "target_unit": targets[dataset],
        "model_risk_summary": "Fictional UI example; no model was executed.",
        "model_evidence": [],
        "external_evidence_findings": [
            {
                "claim_id": "SYNTHETIC-CLAIM-1",
                "statement": "Fictional training guidance asks reviewers to inspect available evidence.",
                "evidence_ids": ["E1"],
                "scope": "REGULATION_TYPOLOGY",
                "uncertainty": "SYNTHETIC UI FIXTURE; no real authority or semantic evaluation.",
            }
        ],
        "uncertainties": ["SYNTHETIC UI FIXTURE"],
        "investigative_next_steps": ["Verify real evidence separately."],
        "non_conclusion_notice": "Not a legal determination. Human review required.",
    }
    provenance: dict[str, Any] = {
        k: "a" * 64
        for k in (
            "context_fingerprint",
            "prompt_fingerprint",
            "schema_fingerprint",
            "case_artifact_fingerprint",
        )
    }
    provenance.update(
        {
            "provider_id": "HAND_AUTHORED_UI_FIXTURE",
            "model_id": "NONE_EXECUTED",
            "revision": "fixture-v1",
            "config": {},
            "timestamp": "2026-09-14T00:00:00+00:00",
            "input_lineage": {},
        }
    )
    report = {
        "schema_version": "1.0.0",
        "report_id": "fixture-report-" + dataset,
        "content": report_content,
        "citations": [
            {
                "evidence_id": "E1",
                "chunk_id": "fictional-chunk-1",
                "source_id": "FICTIONAL_GUIDANCE",
                "source_sha256": "b" * 64,
                "text_sha256": hashlib.sha256(
                    b"Fictional example: inspect available evidence. This is not a real authority document."
                ).hexdigest(),
                "anchor_ids": ["fictional-anchor-1"],
                "pdf_pages": [1],
                "route": "REGULATION_TYPOLOGY",
                "metadata": {
                    "authority": "FICTIONAL AUTHORITY",
                    "jurisdiction": "FICTIONAL",
                    "publication_date": "2026-01-01",
                    "currentness": "FICTIONAL",
                    "procedural_status": "CHARGED_NOT_CONVICTED",
                },
            }
        ],
        "retriever_selection_status": "PROVISIONAL_PENDING_PHASE16",
        "provenance": provenance,
    }
    report["report_hash"] = fingerprint(report)
    validate_record(report, "phase17_investigation_report")
    content = {
        "schema_version": "1.0.0",
        "case_id": case_id,
        "dataset": dataset,
        "target_unit": targets[dataset],
        "fixture_only": True,
        "input_fingerprint": fingerprint(payload),
        "pipeline_status": "COMPLETE_WITH_UNAVAILABLE_OPTIONAL_CAPABILITIES"
        if full
        else "PARTIAL_PROVIDER_BLOCKED",
        "integration_status": "PROVISIONAL_PENDING_PHASE16_AND_PHASE17",
        "prediction": absent("AMLSIM_PHASE15_NO_SAVED_PREDICTION")
        if dataset == "amlsim"
        else supported(
            {
                "raw_score": 0.4,
                "task_id": "fictional-task",
                "model_id": "fictional-model",
                "calibration_id": "fictional-calibration",
            }
        ),
        "governance": absent("UNAVAILABLE_FOR_THIS_LANE")
        if dataset == "amlsim"
        else supported(
            {
                "review_status": "REQUIRES_REVIEW",
                "saved_case": {
                    "abstain": True,
                    "base_score": 0.4,
                    "calibrated_probability": 0.3,
                    "confidence": 0.7,
                    "alert_tier": "TIER_C_LOW_CONFIDENCE_REVIEW",
                    "alert_budget_status": "BELOW_FROZEN_THRESHOLD",
                    "alert": False,
                },
                "saved_policy": {"threshold": 0.8, "budget": 0.05},
            }
        ),
        "structure": structure,
        "motifs": motifs,
        "explanation": supported(
            {
                "feature": feature
                if dataset == "ethereum"
                else absent("CAPABILITY_NOT_ESTABLISHED"),
                "structure": structure,
                "motifs": motifs,
                "graph_mask": absent("GRAPH_VALUE_NOT_SUPPORTED"),
                "intrinsic_mask": absent("P052_P059_PLANNED_NO_MASK"),
            }
        ),
        "query_alignment": supported([{"query_id": "fictional-query"}]),
        "retrieval": supported(
            {
                "method": "SAVED_FICTIONAL_RANKING",
                "passages": [
                    {
                        "source_id": "FICTIONAL_GUIDANCE",
                        "source_title": "Fictional training guidance",
                        "source_sha256": "b" * 64,
                        "chunk_id": "fictional-chunk-1",
                        "pdf_pages": [1],
                        "reference_id": "E1",
                        "route": route,
                        "text": "Fictional example: inspect available evidence. This is not a real authority document.",
                        "metadata": {
                            "authority": "FICTIONAL AUTHORITY",
                            "jurisdiction": "FICTIONAL",
                            "publication_date": "2026-01-01",
                            "currentness": "FICTIONAL",
                            "procedural_status": "CHARGED_NOT_CONVICTED",
                        },
                        "origin": {"value": {"rank": i + 1}},
                    }
                    for i, route in enumerate(("REGULATION_TYPOLOGY", "HISTORICAL_CASE"))
                ],
            }
        ),
        "investigation_context": supported(
            {"context": {"CASE": {"value": {"case_id_hash": case_id}}}}
        ),
        "report": supported(report)
        if full
        else {
            "status": "UNAVAILABLE_PROVIDER_RESOURCE_BLOCKED",
            "reason": "phase17_qwen_cuda_oom",
            "value": None,
        },
        "report_safety": supported({"status": "SYNTHETIC_UI_FIXTURE_NOT_REAL_SAFETY_EVALUATION"})
        if full
        else {"status": "NOT_APPLICABLE", "reason": "NOT_APPLICABLE_NO_REPORT", "value": None},
        "citations": report["citations"] if full else None,
        "limitations": ["SYNTHETIC UI FIXTURE", "NOT_CROSS_DATASET_COMPARABLE"],
        "provenance": {
            "parent_bindings": {},
            "case_source_bindings": {},
            "integration_config_fingerprint": "c" * 64,
        },
        "runtime": {"authority": "SEPARATE_PIPELINE_RUN_ENVELOPE"},
        "audit": {"authority": "APPEND_ONLY_HASH_CHAIN"},
    }
    digest = fingerprint(content)
    package = {
        "schema_version": "1.0.0",
        "package_id": "p19-" + digest[:24],
        "content_hash": digest,
        "content": content,
    }
    validate_package(package)
    return package
