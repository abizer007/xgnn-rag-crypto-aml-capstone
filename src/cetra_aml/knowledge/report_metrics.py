"""P123/P124 two-stage metrics: fixture validation now, real measurement unavailable."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from typing import Any

from cetra_aml.knowledge.provenance import require
from cetra_aml.knowledge.report_claims import ClaimRecord
from cetra_aml.knowledge.report_support import mechanical_support


def compute_report_metrics(
    claims: Sequence[ClaimRecord],
    context: dict[str, Any],
    semantic_labels: Mapping[str, str] | None = None,
    *,
    report: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Compute frozen claim denominators and separately count mechanical E references.

    Citation precision counts SUPPORTED cited external claims. Coverage requires
    every declared citation of a claim to be mechanically valid. Unsupported rate
    counts NOT_SUPPORTED separately from partial, contradicted and unverifiable.
    Missing semantic labels make semantic rates unavailable, never supported. A
    zero denominator produces null. Mechanical failure always defeats SUPPORTED.
    """
    require(len({c.claim_id for c in claims}) == len(claims), "DUPLICATE_CLAIM_ID")
    external = [c for c in claims if c.requires_external_support]
    labels = dict(semantic_labels or {})
    states = {
        "SUPPORTED",
        "PARTIALLY_SUPPORTED",
        "NOT_SUPPORTED",
        "CONTRADICTED",
        "CANNOT_JUDGE",
        "INSUFFICIENT_CONTEXT",
    }
    require(set(labels) <= {c.claim_id for c in external}, "UNKNOWN_SUPPORT_LABEL_CLAIM")
    require(set(labels.values()) <= states, "INVALID_SEMANTIC_LABEL")
    cited = [c for c in external if c.evidence_ids]
    mechanical = {
        c.claim_id: mechanical_support(c, context, report)["status"] == "MECHANICALLY_RESOLVED"
        for c in external
    }
    refs = [(c, eid) for c in external for eid in dict.fromkeys(c.evidence_ids)]
    valid = sum(
        mechanical_support(replace(c, evidence_ids=(eid,), reference_ids=(eid,)), context, report)[
            "status"
        ]
        == "MECHANICALLY_RESOLVED"
        for c, eid in refs
    )
    complete = all(c.claim_id in labels for c in external)
    # No valid source can support an uncited or broken-provenance external claim.
    effective = {
        c.claim_id: labels.get(c.claim_id) if mechanical[c.claim_id] else "NOT_SUPPORTED"
        for c in external
    }

    def rate(numerator: int, denominator: int, available: bool = True) -> dict[str, Any]:
        return {
            "numerator": numerator if available else None,
            "denominator": denominator,
            "value": numerator / denominator if denominator and available else None,
            "status": "NOT_AVAILABLE"
            if not available
            else "ZERO_DENOMINATOR"
            if not denominator
            else "AVAILABLE",
        }

    return {
        "schema_version": "1.0.0",
        "implementation_stage": "IMPLEMENTATION_VALIDATED_ON_FIXTURES",
        "real_report_measurement": "NOT_AVAILABLE",
        "denominator_policy": "STRUCTURED_EXTERNALLY_SUPPORT_REQUIRING_CLAIMS_ONLY",
        "citation_precision": rate(
            sum(effective[c.claim_id] == "SUPPORTED" for c in cited),
            len(cited),
            all(c.claim_id in labels for c in cited),
        ),
        "citation_coverage": rate(sum(mechanical.values()), len(external)),
        "mechanical_citation_validity": rate(valid, len(refs)),
        "unsupported_claim_rate": rate(
            sum(v == "NOT_SUPPORTED" for v in effective.values()), len(external), complete
        ),
        "partially_supported_rate": rate(
            sum(v == "PARTIALLY_SUPPORTED" for v in effective.values()), len(external), complete
        ),
        "contradicted_claim_rate": rate(
            sum(v == "CONTRADICTED" for v in effective.values()), len(external), complete
        ),
        "unverifiable_claim_rate": rate(
            sum(v in {"CANNOT_JUDGE", "INSUFFICIENT_CONTEXT"} for v in effective.values()),
            len(external),
            complete,
        ),
    }
