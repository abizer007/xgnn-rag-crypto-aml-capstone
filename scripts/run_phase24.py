"""Run the gated Phase 24 audit and final-document pipeline."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from cetra_aml.audit.phase24 import claims, grounding, leakage, predictions, reproduction
from cetra_aml.audit.phase24.contracts import gate, read, sha, write
from cetra_aml.audit.phase24.deliverables import generate as generate_documents
from cetra_aml.audit.phase24.presentation import generate as generate_presentation

ROOT = Path(__file__).resolve().parents[1]


def audit() -> dict[str, object]:
    """Run read-only audits and freeze their evidence before any writing."""
    outputs = {
        "P194": leakage.audit(ROOT),
        "P195": grounding.audit(ROOT),
        "P196": claims.audit(ROOT),
        "P197": reproduction.audit(ROOT),
    }
    for task, payload in outputs.items():
        name = {
            "P194": "p194_leakage",
            "P195": "p195_grounding",
            "P196": "p196_claim",
            "P197": "p197_reproduction",
        }[task]
        write(ROOT, f"evaluation_registry/phase24_{name}_audit.json", payload)
    parity = predictions.audit(ROOT)
    write(ROOT, "evaluation_registry/phase24_prediction_parity.json", parity)
    critical = [item for payload in outputs.values() for item in payload["critical_findings"]]
    critical.extend(parity["critical_findings"])
    reproduction_status = str(outputs["P197"]["status"])
    audit_gate = gate(critical, [], reproduction_status)
    evidence = {
        "schema_version": "1.0.0",
        "audit_kind": "INDEPENDENT_CODEPATH_AUDIT",
        "audit_gate": audit_gate,
        "critical_findings": critical,
        "protocol_sha256": sha(ROOT / "evaluation_registry/phase24_audit_protocol.yaml"),
        "audit_records": {
            task: sha(ROOT / f"evaluation_registry/phase24_{name}_audit.json")
            for task, name in {
                "P194": "p194_leakage",
                "P195": "p195_grounding",
                "P196": "p196_claim",
                "P197": "p197_reproduction",
            }.items()
        },
        "prediction_parity_sha256": sha(
            ROOT / "evaluation_registry/phase24_prediction_parity.json"
        ),
        "audit_coverage": "; ".join(outputs["P194"]["coverage_gaps"]),
        "FULL_SCIENTIFIC_EVIDENCE_COMPLETE": False,
        "FULL_PROJECT_SCIENTIFIC_READY": False,
    }
    write(ROOT, "evaluation_registry/phase24_evidence.json", evidence)
    audited = outputs["P196"]
    write(
        ROOT,
        "publication_registry/phase24_audited_claims.yaml",
        {
            "schema_version": "1.0.0",
            "claims": audited["claims"],
            "audit_evidence_sha256": sha(ROOT / "evaluation_registry/phase24_evidence.json"),
        },
    )
    scope_path = ROOT / "publication_registry/phase24_manuscript_scope.yaml"
    if scope_path.exists():
        scope = read(ROOT, "publication_registry/phase24_manuscript_scope.yaml")
        scope["audit_evidence_sha256"] = sha(ROOT / "evaluation_registry/phase24_evidence.json")
        write(ROOT, "publication_registry/phase24_manuscript_scope.yaml", scope)
    return evidence


def main() -> int:
    """Execute only requested stages; ``--all`` remains audit-gated."""
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in (
        "audit",
        "p194",
        "p195",
        "p196",
        "p197",
        "freeze-scope",
        "paper",
        "capstone-report",
        "presentation",
        "post-write-audit",
        "all",
        "check",
    ):
        parser.add_argument("--" + flag, action="store_true")
    args = parser.parse_args()
    evidence = (
        audit()
        if args.audit
        or args.all
        or args.p194
        or args.p195
        or args.p196
        or args.p197
        or args.freeze_scope
        else read(ROOT, "evaluation_registry/phase24_evidence.json")
    )
    if args.paper or args.capstone_report or args.presentation or args.all:
        if evidence["audit_gate"] not in {"AUDIT-GATE-1", "AUDIT-GATE-2"}:
            raise SystemExit("Phase 24 audit gate prohibits final writing")
        if args.paper or args.capstone_report or args.all:
            generate_documents(ROOT)
        if args.presentation or args.all:
            generate_presentation(ROOT)
    if args.check or args.all:
        from validate_phase24 import validate

        result = validate(ROOT)
        print(json.dumps(result, indent=2))
        return int(result["status"] != "PASS")
    print(json.dumps({"audit_gate": evidence["audit_gate"], "status": "PASS"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
