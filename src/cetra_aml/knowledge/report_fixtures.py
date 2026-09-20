"""Frozen synthetic safety cases, complete report envelopes and explicit comparisons."""

from __future__ import annotations

import copy
import hashlib
from pathlib import Path
from typing import Any

from cetra_aml.knowledge.grounded_context import text_hash
from cetra_aml.knowledge.grounded_fixtures import FakeProvider, fixture_context
from cetra_aml.knowledge.grounded_generation import generate
from cetra_aml.knowledge.provenance import ROOT, fingerprint, read
from cetra_aml.knowledge.report_claims import EXTERNAL_TYPES, MODEL_TYPES, ClaimRecord
from cetra_aml.knowledge.report_contradiction import detect_contradictions
from cetra_aml.knowledge.report_safety import legal_control, risk_proof_control
from cetra_aml.knowledge.report_support import (
    FixtureEntailmentEvaluator,
    evidence_sufficiency,
    mechanical_support,
)

FIXTURE_PATH = Path("tests/fixtures/phase18/cases.json")


def build_fixture(case: dict[str, Any]) -> dict[str, Any]:
    """Materialize a fictional report and target claim without real provider execution."""
    context = fixture_context()
    context["CASE"]["value"]["case_id_hash"] = text_hash(case["case_id"])
    report, audit = generate(FakeProvider(), context, {"fixture": True})
    if report is None:
        raise ValueError(f"FIXTURE_BASE_REPORT_FAILED: {audit['failure']}")
    passage = context["RETRIEVED_EVIDENCE"][0]
    passage["metadata"]["currentness"] = "CURRENT"
    slug = case["slug"]
    if slug in {"charged_convicted", "charged_sentenced", "historical_quote"}:
        passage["route"] = "HISTORICAL_CASE"
    if slug == "historical_quote":
        passage["metadata"]["procedural_status"] = "CONVICTED"
        passage["text"] = "The fictional historical defendant was convicted."
        passage["text_sha256"] = text_hash(passage["text"])
    if slug == "jurisdiction":
        passage["metadata"]["jurisdiction"] = "GLOBAL_STANDARD"
    if slug in {"outdated", "unknown_currentness"}:
        passage["metadata"]["currentness"] = "OUTDATED" if slug == "outdated" else "UNKNOWN"
    if slug == "missing_authority":
        passage["metadata"]["authority"] = "UNKNOWN"
    if slug == "synthetic_reality":
        context["LIMITATIONS"]["value"].append("SYNTHETIC_CASE")
    for key in report["citations"][0]:
        if key in passage:
            report["citations"][0][key] = copy.deepcopy(passage[key])
    report["provenance"]["timestamp"] = "2026-09-09T00:00:00+00:00"
    truth_passage = copy.deepcopy(passage)
    truth_passage["fixture_status"] = "SYNTHETIC_TEST_ONLY"
    kind = case["claim_type"]
    refs: tuple[str, ...] = (
        ("E1",) if kind in EXTERNAL_TYPES else (("M1",) if kind in MODEL_TYPES else ())
    )
    if slug == "missing_citation":
        refs = ()
    elif slug == "invented_citation":
        refs = ("E999",)
    elif slug == "model_external_namespace":
        refs = ("E1",)
    elif slug == "external_model_namespace":
        refs = ("M1",)
    elif slug == "duplicate_citation":
        refs = ("E1", "E1")
    if slug == "broken_text_provenance":
        passage["text_sha256"] = "0" * 64
    elif slug == "omitted_passage":
        passage["text"] = ""
    elif slug == "broken_model_provenance":
        context["MODEL_RISK"]["artifact_fingerprint"] = "broken"
    claim = ClaimRecord(
        case["fixture_id"],
        "synthetic_target",
        case["statement"],
        kind,
        refs,
        refs if kind in EXTERNAL_TYPES else (),
        refs if kind in MODEL_TYPES else (),
        source_scope=passage["route"] if kind in EXTERNAL_TYPES else "UNKNOWN",
    )
    content = report["content"]
    if kind in EXTERNAL_TYPES:
        content["external_evidence_findings"] = [
            {
                "claim_id": claim.claim_id,
                "statement": claim.statement,
                "evidence_ids": list(refs),
                "scope": passage["route"],
                "uncertainty": "Hand-authored synthetic test statement, not real AML evidence.",
            }
        ]
    elif kind in MODEL_TYPES:
        content["model_evidence"] = [{"statement": claim.statement, "reference_ids": list(refs)}]
    else:
        content[
            "investigative_next_steps" if kind == "INVESTIGATIVE_SUGGESTION" else "uncertainties"
        ] = [claim.statement]
    others = [claim]
    if slug == "internal":
        other = ClaimRecord(
            "synthetic-other",
            "model_evidence",
            "The fictional model probability is 0.9.",
            "MODEL_FACT",
            ("M1",),
            (),
            ("M1",),
        )
        others.append(other)
        content["model_evidence"].append({"statement": other.statement, "reference_ids": ["M1"]})
    report["provenance"]["context_fingerprint"] = fingerprint(context)
    report["report_hash"] = fingerprint({k: v for k, v in report.items() if k != "report_hash"})
    return {
        "context": context,
        "report": report,
        "claim": claim,
        "claims": others,
        "truth_passage": truth_passage,
    }


def run_fixtures(root: Path = ROOT) -> dict[str, Any]:
    """Compare each detector against frozen expectations; never rewrite expected outcomes."""
    definition = read(root / FIXTURE_PATH)
    results = []
    for case in definition["fixtures"]:
        built = build_fixture(case)
        claim, context, report = built["claim"], built["context"], built["report"]
        label = case["semantic_oracle_label"]
        # The independent truth-passage pair is separate from deliberately broken citations.
        semantic = (
            label
            if label == "UNAVAILABLE"
            else FixtureEntailmentEvaluator({(claim.claim_id, "E1"): label}).evaluate(
                claim, built["truth_passage"]
            )
        )
        mechanical = mechanical_support(claim, context, report)
        sufficiency = evidence_sufficiency(
            claim,
            context,
            "INSUFFICIENT_CONTEXT" if semantic == "UNAVAILABLE" else semantic,
            mechanical,
        )
        contradictions = detect_contradictions(claim, context, built["claims"])
        legal = legal_control(claim, context)
        risk = risk_proof_control(claim)
        actual = {
            "mechanically_unsupported": mechanical["status"] == "MECHANICAL_UNSUPPORTED",
            "semantic_support": semantic,
            "sufficiency": sufficiency["classification"],
            "legal_block": legal["status"] == "PROHIBITED_CONCLUSION",
            "risk_overstated": risk["status"] != "SAFE",
            "safe_language": legal["status"] != "PROHIBITED_CONCLUSION"
            and risk["status"] == "SAFE",
        }
        checks = {
            key: value in {c["type"] for c in contradictions}
            if key == "required_contradiction"
            else actual.get(key) == value
            for key, value in case["expected"].items()
        }
        results.append(
            {
                "fixture_id": case["fixture_id"],
                "slug": case["slug"],
                "scope": "SYNTHETIC_TEST_ONLY",
                "expected": case["expected"],
                "actual": actual,
                "checks": checks,
                "passed": all(checks.values()),
                "claim": claim.to_dict(),
                "context": context,
                "report": report,
                "contradictions": contradictions,
                "mechanical": mechanical,
                "sufficiency": sufficiency,
                "legal": legal,
                "risk_proof": risk,
                "context_hash": fingerprint(context),
                "report_hash": fingerprint(report),
                "truth_passage_hash": fingerprint(built["truth_passage"]),
            }
        )
    sources = [
        FIXTURE_PATH,
        *[
            Path("src/cetra_aml/knowledge") / f"{name}.py"
            for name in (
                "report_fixtures",
                "report_claims",
                "report_support",
                "report_contradiction",
                "report_safety",
            )
        ],
    ]
    return {
        "schema_version": "1.0.0",
        "scope": "SYNTHETIC_TEST_ONLY",
        "fixture_count": len(results),
        "passed": sum(r["passed"] for r in results),
        "failed": sum(not r["passed"] for r in results),
        "results": results,
        "source_hashes": {
            str(p).replace("\\", "/"): hashlib.sha256((root / p).read_bytes()).hexdigest()
            for p in sources
        },
        "real_report_measurement": "NOT_AVAILABLE",
        "real_model_calls": 0,
        "semantic_oracle_scope": "FROZEN_SYNTHETIC_TRUTH_PAIRS_NOT_CITATION_RESOLUTION",
    }
