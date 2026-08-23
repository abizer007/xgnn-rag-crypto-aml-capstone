from __future__ import annotations

import json
from pathlib import Path

import yaml

from cetra_aml.data.integrity import sha256_file, stable_sha256
from cetra_aml.schema_validation import validate_record


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    folds = yaml.safe_load((root / "evaluation_registry/mda_c_folds.yaml").read_text())
    config = yaml.safe_load((root / "configs/models/mda_c/canonical.yaml").read_text())
    hypotheses = yaml.safe_load((root / "evaluation_registry/mda_c_hypotheses.yaml").read_text())
    novelty = yaml.safe_load(
        (root / "evaluation_registry/mda_c_candidate_novelty.yaml").read_text()
    )
    claims = yaml.safe_load((root / "evaluation_registry/research_claims_mda_c.yaml").read_text())
    compute = yaml.safe_load((root / "evaluation_registry/compute_environment.yaml").read_text())
    if folds["maximum_timestep"] != 41 or folds["legacy_steps_42_49_accessible"]:
        raise ValueError("MDA-C rolling registry exposes prohibited Elliptic steps")
    if len(folds["folds"]) < 3:
        raise ValueError("MDA-C requires at least three future folds")
    for fold in folds["folds"]:
        if fold["train_steps"][1] >= fold["future_steps"][0] or fold["future_steps"][1] > 41:
            raise ValueError(f"non-causal rolling fold: {fold['fold_id']}")
        if fold["future_known"]["positive"] < 1 or fold["future_known"]["negative"] < 1:
            raise ValueError(f"fold lacks known-label support: {fold['fold_id']}")
    if config["compute"] != {
        "device": "cuda",
        "allow_cpu_fallback": False,
        "mixed_precision": "fp32",
    }:
        raise ValueError("canonical MDA-C neural compute must fail closed on FP32 CUDA")
    if config["maximum_timestep"] != 41 or config["legacy_holdout_policy"] != "NOT_ACCESSED":
        raise ValueError("MDA-C config violates the reused-holdout firewall")
    if len(config["gate"]["candidates"]) > 12:
        raise ValueError("gate development budget exceeds 12 meaningful configurations")
    if {item["id"] for item in hypotheses["hypotheses"]} != {f"H-C{i}" for i in range(1, 7)}:
        raise ValueError("MDA-C hypothesis registry is incomplete")
    if novelty["literature_audit_required"] is not True or not novelty["sources"]:
        raise ValueError("MDA-C candidate novelty boundary is incomplete")
    if {item["id"] for item in claims["claims"]} != {f"C-C{i}" for i in range(1, 7)}:
        raise ValueError("MDA-C research claim registry is incomplete")
    current_compute = compute["environments"][-1]
    if (
        current_compute["verification_status"] != "CUDA_MIGRATION_COMPLETE"
        or current_compute["canonical_cpu_fallbacks"] != 0
    ):
        raise ValueError("MDA-C CUDA migration is not fully verified")
    evidence_path = root / "evaluation_registry/mda_c_evidence.json"
    evidence_status = "NOT_YET_FROZEN"
    if evidence_path.exists():
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        validate_record(evidence, "mda_c_evidence")
        if (
            evidence["maximum_timestep_used"] > 41
            or evidence["legacy_steps_42_49_usage"] != "NOT_ACCESSED"
        ):
            raise ValueError("frozen evidence used prohibited Elliptic steps")
        fingerprint = evidence.pop("evidence_fingerprint")
        if stable_sha256(evidence) != fingerprint:
            raise ValueError("MDA-C evidence fingerprint mismatch")
        if set(evidence["controls"]) != {"real", "none", "shuffled"}:
            raise ValueError("frozen evidence is missing graph falsification controls")
        for control_name, control in evidence["controls"].items():
            if len(control["folds"]["cetra_guard"]) != 4:
                raise ValueError(f"{control_name} is missing rolling GUARD folds")
            if not all(item["oof_only"] for item in control["folds"]["cetra_guard"]):
                raise ValueError(f"{control_name} gate consumed non-OOF expert evidence")
            for provenance in control["graph_provenance"]:
                if provenance["steps_42_49_used"] or provenance["labels_used"]:
                    raise ValueError(f"{control_name} graph provenance violates causal safety")
            artifact = root / control["representation_artifact"]["path"]
            if (
                artifact.exists()
                and sha256_file(artifact) != control["representation_artifact"]["sha256"]
            ):
                raise ValueError(f"{control_name} representation checksum mismatch")
        for required in (
            "evaluation_registry/mda_c_failure_cases.yaml",
            "evaluation_registry/mda_c_drift_analysis.json",
        ):
            if not (root / required).exists():
                raise FileNotFoundError(f"required MDA-C diagnostic is absent: {required}")
        evidence_status = evidence["status"]
    print(
        json.dumps(
            {
                "status": "PASS",
                "folds": len(folds["folds"]),
                "gate_candidates": len(config["gate"]["candidates"]),
                "maximum_timestep": 41,
                "legacy_test_usage": "NOT_ACCESSED",
                "evidence": evidence_status,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
