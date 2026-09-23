"""Fail-closed validation of frozen audits and final document surfaces."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import jsonschema  # type: ignore[import-untyped]

from . import claims, deliverables, predictions
from .contracts import gate, read, safe_path, sha

DANGEROUS = [
    r"SHAP (?:identifies|reveals|proves) causal",
    r"synthetic (?:AMLSim )?(?:results?|evidence) (?:proves?|establish(?:es)?) real.world",
    r"RAG (?:improved|improves) investigations",
    r"(?:LLM|generated) reports (?:were|are) accurate",
    r"all (?:200|planned scientific) tasks (?:are|were) complete",
]


def language_errors(text: str) -> list[str]:
    """Reject known direct status/causality/fixture overclaims on final surfaces."""
    return [
        "unsupported language: " + pattern
        for pattern in DANGEROUS
        if re.search(pattern, text, re.I)
    ]


def surface_errors(text: str, allowed: set[str], references: set[str]) -> list[str]:
    """Detect orphan claim IDs, undefined citations, placeholders, and overclaims."""
    errors = language_errors(text)
    ids = set(re.findall(r"\bC(?:21-\d+|22-P\d+(?:-[a-z0-9_]+)?)\b", text))
    errors += ["unsupported claim ID: " + key for key in sorted(ids - allowed)]
    errors += [
        "undefined reference: " + key
        for key in sorted(set(re.findall(r"\[@([^]]+)\]", text)) - references)
    ]
    if "{{" in text or "TODO result" in text:
        errors.append("unfinished scientific placeholder")
    return errors


def validate(root: Path, *, real_local: bool = False, require: str | None = None) -> dict[str, Any]:
    """Check scope freshness, upstream immutability, exact projections and readiness."""
    errors: list[str] = []
    baseline = read(root, "evaluation_registry/phase24_baseline.json")
    protocol = root / "evaluation_registry/phase24_audit_protocol.yaml"
    expected = read(root, "evaluation_registry/phase24_protocol_fingerprint.json")["sha256"]
    if sha(protocol) != expected:
        errors.append("frozen protocol fingerprint changed")
    for path, checksum in baseline["inputs"].items():
        if path not in {"planning/master_work_breakdown.yaml", "docs/master_execution_plan.md"}:
            if sha(safe_path(root, path)) != checksum:
                errors.append("frozen upstream input changed: " + path)
    current = read(root, "planning/master_work_breakdown.yaml")["tasks"]
    old = baseline["ledger"]["tasks"]
    if [t["id"] for t in current] != [t["id"] for t in old]:
        errors.append("canonical task set changed")
    for previous, task in zip(old, current, strict=True):
        if task["id"] < "P194" and task != previous:
            errors.append("upstream ledger changed: " + task["id"])
        for field in (
            "canonical_title",
            "acceptance_criteria",
            "dependencies",
            "phase",
            "canonical_number",
        ):
            if task[field] != previous[field]:
                errors.append("canonical acceptance changed: " + task["id"])
    firewall = read(root, "evaluation_registry/phase24_firewall.yaml")
    if any(v is not False for k, v in firewall.items() if k != "schema_version"):
        errors.append("Phase24 firewall violation")
    evidence = read(root, "evaluation_registry/phase24_evidence.json")
    schema = read(root, "src/cetra_aml/schemas/phase24_audit.schema.json")
    jsonschema.validate(evidence, schema)
    parts = [
        read(root, f"evaluation_registry/phase24_{name}_audit.json")
        for name in ("p194_leakage", "p195_grounding", "p196_claim", "p197_reproduction")
    ]
    for name, task in zip(
        ("p194_leakage", "p195_grounding", "p196_claim", "p197_reproduction"),
        ("P194", "P195", "P196", "P197"),
        strict=True,
    ):
        if evidence["audit_records"][task] != sha(
            root / f"evaluation_registry/phase24_{name}_audit.json"
        ):
            errors.append("audit record changed after gate: " + task)
    critical = [error for item in parts for error in item["critical_findings"]]
    parity = read(root, "evaluation_registry/phase24_prediction_parity.json")
    critical += parity["critical_findings"]
    if evidence["prediction_parity_sha256"] != sha(
        root / "evaluation_registry/phase24_prediction_parity.json"
    ):
        errors.append("prediction audit changed after gate")
    if gate(critical, [], parts[-1]["status"]) != evidence["audit_gate"]:
        errors.append("audit gate disagrees with findings")
    errors += claims.audit(root)["critical_findings"]
    if real_local:
        errors += predictions.audit(root)["critical_findings"]
    delivery = evidence["audit_gate"] in {"AUDIT-GATE-1", "AUDIT-GATE-2"}
    if delivery:
        expected_documents = deliverables.build(root)
        allowed = set(
            read(root, "publication_registry/phase24_manuscript_scope.yaml")["audited_claim_ids"]
        )
        references = {
            r["key"]
            for r in read(root, "publication_registry/phase24_reference_audit.json")["references"]
        }
        for path, content in expected_documents.items():
            target = safe_path(root, path)
            if not target.is_file() or target.read_text(encoding="utf-8") != content:
                errors.append("document projection stale or modified: " + path)
            # The Markdown draft is the authoritative claim surface. LaTeX escapes
            # underscores, so scanning its source would split valid claim IDs.
            if path.endswith(".md"):
                errors += [path + ": " + e for e in surface_errors(content, allowed, references)]
        for path in (
            "presentation/final_presentation.md",
            "presentation/speaker_notes.md",
            "presentation/demo_runbook.md",
        ):
            text = (root / path).read_text(encoding="utf-8")
            errors += [path + ": " + e for e in surface_errors(text, allowed, references)]
        for path in ("paper/manuscript.md", "capstone_report/report.md"):
            content = (root / path).read_text(encoding="utf-8")
            for boundary in (
                "historical test exposure",
                "human",
                "real",
                "synthetic",
                "rights",
                "intrinsic",
                "clean",
            ):
                if boundary not in content.lower():
                    errors.append("missing scientific boundary: " + path + "/" + boundary)
        for folder, file in (
            ("paper", "table_figure_map.yaml"),
            ("capstone_report", "asset_map.yaml"),
        ):
            for payload in read(root, f"{folder}/{file}")["tables"].values():
                errors += claims.audit_cells(root, payload)
    if (root / "evaluation_registry/phase24_file_manifest.json").exists():
        for path, checksum in read(root, "evaluation_registry/phase24_file_manifest.json")[
            "files"
        ].items():
            target = safe_path(root, path)
            if not target.exists() or sha(target) != checksum:
                errors.append("final output/code hash mismatch: " + path)
    readiness = (
        read(root, "evaluation_registry/phase24_readiness.json")
        if (root / "evaluation_registry/phase24_readiness.json").exists()
        else {}
    )
    fields = {
        "audit": "AUDITS_COMPLETED",
        "paper": "CONFERENCE_PAPER_DRAFT_READY",
        "capstone": "CAPSTONE_REPORT_READY",
        "presentation": "FINAL_PRESENTATION_READY",
        "final-delivery": "FINAL_DELIVERY_READY",
    }
    if require and not readiness.get(fields[require], False):
        errors.append("readiness gate not met: " + require)
    if readiness.get("FULL_PROJECT_SCIENTIFIC_READY") or readiness.get(
        "FULL_SCIENTIFIC_EVIDENCE_COMPLETE"
    ):
        errors.append("upstream blocked science was promoted")
    return {
        "schema_version": "1.0.0",
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "audit_gate": evidence["audit_gate"],
        "real_local": real_local,
        "readiness": readiness,
    }
