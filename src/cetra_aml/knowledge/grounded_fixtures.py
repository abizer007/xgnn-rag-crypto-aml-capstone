"""Explicitly fictional offline fixtures; never counted as real AML execution."""

from __future__ import annotations

from typing import Any

from cetra_aml.knowledge.grounded_context import (
    PROVISIONAL,
    RetrievalBundle,
    build_context,
    origin,
    text_hash,
)
from cetra_aml.knowledge.grounded_generation import ProviderResponse
from cetra_aml.knowledge.provenance import fingerprint


def fixture_case(dataset: str = "ethereum") -> dict[str, Any]:
    """Create a fictional capability-specific case containing no real evidence."""
    case: dict[str, Any] = {"case_id": "fixture-" + dataset, "dataset": dataset}
    if dataset != "amlsim":
        case["governance"] = {
            "model_id": "fictional-model",
            "model_fingerprint": "a" * 64,
            "policy_fingerprint": "b" * 64,
            "base_score": 0.4,
            "calibrated_probability": 0.3,
            "target_unit": "account_address"
            if dataset == "ethereum"
            else "connected_component_subgraph",
            "alert_tier": "TIER_C_LOW_CONFIDENCE_REVIEW",
            "alert": False,
            "abstain": True,
            "confidence": 0.7,
        }
    if dataset == "ethereum":
        case["explanation"] = {
            "explanation_id": "fictional-xai",
            "explanation_checksum": "c" * 64,
            "features": [{"feature_id": "fictional-field", "rank": 1, "shap_value": 0.03}],
        }
    elif dataset == "elliptic2":
        case["structure"] = {"component_node_count": 3, "component_edge_count": 2}
    else:
        case["structure"] = {"node_count": 3, "transaction_count": 3}
        case["motifs"] = [
            {
                "motif_id": "directed_cycle",
                "instance_hash": "d" * 64,
                "detector_version": "fixture-v1",
                "evidence_type": "SYNTHETIC_STRUCTURAL_DIAGNOSTIC",
                "status": "SUPPORTED_SYNTHETIC",
            }
        ]
    return case


def fixture_bundle() -> RetrievalBundle:
    """Provide fictional source/anchor lineage for isolated mechanical tests."""
    text = "Fictional engineering guidance: review available records and document uncertainty."
    p = {
        "chunk_id": "fictional-chunk",
        "source_id": "fictional-source",
        "source_sha256": "e" * 64,
        "text_sha256": text_hash(text),
        "anchor_ids": ["fictional-anchor"],
        "pdf_pages": [1],
        "metadata": {
            "authority": "FICTIONAL",
            "jurisdiction": "FICTIONAL",
            "publication_date": "UNKNOWN",
            "currentness": "UNKNOWN",
            "procedural_status": "CHARGED",
        },
        "route": "REGULATION_TYPOLOGY",
        "text": text,
        "origin": origin("RETRIEVED_PASSAGE", "fictional-query", "f" * 64, {"rank": 1}),
    }
    return RetrievalBundle("fixture", "fixture", PROVISIONAL, "0" * 64, "f" * 64, (p,))


def fixture_context(dataset: str = "ethereum") -> dict[str, Any]:
    """Build one deterministic synthetic context without model/tokenizer dependencies."""
    return build_context(fixture_case(dataset), "a" * 64, fixture_bundle(), lambda c: 100)[0]


def fixture_content(context: dict[str, Any]) -> dict[str, Any]:
    """Return explicit fictional output for fake-provider tests only."""
    return {
        **context["CASE"]["value"],
        "model_risk_summary": "Fictional fixture requires human review.",
        "model_evidence": [
            {"statement": "Saved model context is supplied.", "reference_ids": ["M1"]}
        ],
        "external_evidence_findings": [
            {
                "claim_id": "C1",
                "statement": "The fictional guidance suggests record review.",
                "evidence_ids": ["E1"],
                "scope": "REGULATION_TYPOLOGY",
                "uncertainty": "Fictional source only.",
            }
        ],
        "uncertainties": ["This is a synthetic engineering fixture."],
        "investigative_next_steps": ["Human review of available records."],
        "non_conclusion_notice": "Risk is not guilt; this is not a legal conclusion.",
    }


class FakeProvider:
    """Deterministic offline fixture provider, never a real model execution."""

    provider_id = "fake_fixture"
    model_id = "fake_fixture"
    revision = "fixture-v1"
    native_schema_enforcement = False

    def generate_structured(
        self, context: dict[str, Any], schema: dict[str, Any]
    ) -> ProviderResponse:
        """Return fixture content without network or model calls."""
        from cetra_aml.knowledge.grounded_context import canonical

        return ProviderResponse(
            canonical(fixture_content(context)),
            {"fixture": True, "fixture_schema_fingerprint": fingerprint(schema)},
        )
