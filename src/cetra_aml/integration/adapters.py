"""Frozen Phase6/11/15 evidence adapters with no training or inference imports."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

from cetra_aml.integration.contracts import DetectionEvidence, Evidence, Status
from cetra_aml.integration.storage import safe_parent, verify_bindings
from cetra_aml.knowledge.grounded_context import fuse_case
from cetra_aml.knowledge.provenance import fingerprint, read, require
from cetra_aml.schema_validation import validate_record

LANES = {
    "ethereum": ("ethereum_hgb", "account_address", "ethereum_fraud_account_v1", "HGB"),
    "elliptic2": (
        "elliptic2_topology_free_native_context",
        "connected_component_subgraph",
        "elliptic2_subgraph_v1",
        "TOPOLOGY_FREE_NATIVE_CONTEXT",
    ),
    "amlsim": (None, "synthetic_source_subgraph", "AMLSIM_PHASE15_STRUCTURE_ONLY", None),
}
FAMILIES = {
    "ethereum": ["P094", "P097", "P099"],
    "elliptic2": ["P094", "P095", "P099"],
    "amlsim": ["P095", "P098"],
}


class SavedDetectionAdapter:
    """Bind exact Phase11 saved cases and policies to frozen Phase15 identities."""

    def __init__(self, root: Path, case_hash: str, bindings: dict[str, str]) -> None:
        self.root, self.case_hash, self.bindings = root, case_hash, bindings

    def governance(self, case: dict[str, Any]) -> Evidence:
        """Recover the full saved governance row, including budget and abstention state."""
        require(case["dataset"] in LANES, "UNKNOWN_CAPABILITY")
        lane, target, _, _ = LANES[case["dataset"]]
        if lane is None:
            require(not case.get("governance"), "AMLSIM_SCORE_SUBSTITUTION")
            return Evidence(Status.NOT_PERSISTED, reason="UNAVAILABLE_FOR_THIS_LANE")
        path = f"artifacts/phase11/{lane}-cases.json"
        verify_bindings(self.root, {path: self.bindings[path]})
        saved = case["governance"]
        rows = [
            r
            for r in read(safe_parent(self.root, path))
            if r["case_id_hash"] == saved["case_id_hash"]
            and r["policy_fingerprint"] == saved["policy_fingerprint"]
        ]
        require(len(rows) == 1, "GOVERNANCE_IDENTITY_MISMATCH")
        row = rows[0]
        validate_record(row, "phase11_case")
        require(all(row[k] == v for k, v in saved.items()), "SAVED_CASE_MISMATCH")
        require(row["target_unit"] == target, "TARGET_UNIT_MISMATCH")
        policies = read(self.root / "evaluation_registry/phase11_governance_policies.yaml")
        matches = [
            p for p in policies["models"][lane] if p["config_checksum"] == row["policy_fingerprint"]
        ]
        require(len(matches) == 1, "POLICY_IDENTITY_MISMATCH")
        policy = matches[0]
        require(policy["model_id"] == row["model_id"], "MODEL_MISMATCH")
        return Evidence(
            Status.SUPPORTED,
            {
                "saved_case": row,
                "saved_policy": policy,
                "calibration_id": policy["calibrator_fingerprint"],
                "artifact_path": path,
                "artifact_fingerprint": self.bindings[path],
                "review_status": "REQUIRES_REVIEW"
                if row["abstain"] or row["alert"]
                else "DEPRIORITIZED_NOT_CLEARED",
            },
        )

    def bind(self, case: dict[str, Any]) -> Evidence:
        """Expose base score independently of calibrated probability and policy decisions."""
        governance = self.governance(case)
        if governance.status != Status.SUPPORTED:
            return Evidence(Status.NOT_PERSISTED, reason="AMLSIM_PHASE15_NO_SAVED_PREDICTION")
        row = governance.value["saved_case"]
        _, target, task, family = LANES[case["dataset"]]
        return Evidence(
            Status.SUPPORTED,
            asdict(
                DetectionEvidence(
                    target,
                    task,
                    row["model_id"],
                    str(family),
                    row["base_score"],
                    case["dataset"],
                    governance.value["artifact_fingerprint"],
                    "SAVED_PHASE11_CASE",
                    governance.value["calibration_id"],
                )
            ),
        )


class ContrastiveTemporalAdapter:
    """Consume Phase6 registered metadata; absent individual predictions stay unavailable."""

    def __init__(self, runs: list[dict[str, Any]]) -> None:
        self.runs = {
            r["experiment_id"]: r for r in runs if r["model_name"] == "contrastive_temporal"
        }

    def metadata(self, run_id: str) -> dict[str, Any]:
        """Project historical metadata without aggregate labels, metrics or fabricated scores."""
        require(run_id in self.runs, "UNREGISTERED_PHASE6_MODEL")
        row = self.runs[run_id]
        require(row["task_id"] == "P028" and row["status"] == "SUCCEEDED", "PHASE6_INVALID")
        return {
            "model_id": run_id,
            "model_family": "contrastive_temporal",
            "task_id": "P028",
            "target_unit": "transaction",
            "dataset": "amlsim",
            "split_id": row["split_id"],
            "checkpoint_sha256": row["checkpoint_sha256"],
            "temporal_policy": row["temporal_policy"],
            "role": "HISTORICAL_RESEARCH_SUPPORTED_ADAPTER",
            "individual_prediction_status": "UNAVAILABLE_ARTIFACT_NOT_PERSISTED",
        }

    def bind_prediction(self, prediction: dict[str, Any], registered: dict[str, Any]) -> Evidence:
        """Accept separately registered immutable per-target evidence; never the Phase15 lane."""
        metadata = self.metadata(registered["model_id"])
        require(
            registered["prediction_fingerprint"] == fingerprint(prediction), "CHECKSUM_MISMATCH"
        )
        for key in ("model_id", "dataset", "target_unit", "split_id", "checkpoint_sha256"):
            require(prediction[key] == metadata[key] == registered[key], "PHASE6_IDENTITY_MISMATCH")
        require(prediction["lane"] == "PHASE6_ADAPTER_ONLY", "AMLSIM_SCORE_SUBSTITUTION")
        require(prediction["target_id_hash"] == registered["target_id_hash"], "WRONG_TARGET")
        score = prediction["raw_score"]
        require(
            isinstance(score, (int, float)) and not isinstance(score, bool) and 0 <= score <= 1,
            "INVALID_SCORE",
        )
        return Evidence(
            Status.SUPPORTED,
            asdict(
                DetectionEvidence(
                    "transaction",
                    "P028",
                    metadata["model_id"],
                    "contrastive_temporal",
                    score,
                    "amlsim",
                    fingerprint(prediction),
                    "PHASE6_ADAPTER_ONLY",
                    None,
                )
            ),
        )


def explanations(case: dict[str, Any], case_hash: str) -> dict[str, Any]:
    """Preserve TreeSHAP, structure and motifs separately; intrinsic masks remain gated."""
    fused = fuse_case(case, case_hash)
    result: dict[str, Any] = {}
    for key, source, kind in (
        ("feature", "MODEL_EXPLANATION", "FEATURE_ATTRIBUTION"),
        ("structure", "STRUCTURAL_CONTEXT", "STRUCTURAL_SUMMARY"),
        ("motifs", "MOTIF_CONTEXT", "MOTIF_CONTEXT"),
    ):
        value = fused[source]["value"]
        present = (
            bool(value.get("features"))
            if key == "feature"
            else (bool(case.get("structure")) if key == "structure" else bool(value))
        )
        if present:
            if key == "feature":
                require(
                    case["explanation"]["model_id"] == case["governance"]["model_id"],
                    "EXPLANATION_MODEL_MISMATCH",
                )
            result[key] = Evidence(
                Status.SUPPORTED,
                {
                    "type": kind,
                    "explanation_method": "TreeSHAP" if key == "feature" else kind,
                    "supported_target_unit": LANES[case["dataset"]][1],
                    "model_id": case.get("governance", {}).get("model_id"),
                    "artifact_fingerprint": case_hash,
                    "semantic_status": "SEMANTICS_UNVERIFIED"
                    if key == "feature"
                    else "SYNTHETIC_STRUCTURAL_DIAGNOSTIC"
                    if case["dataset"] == "amlsim"
                    else "STRUCTURAL_COUNTS_ONLY",
                    "causality_status": "NOT_CAUSAL_NOT_CRIMINAL_PROOF",
                    "content": value,
                },
            ).record()
        else:
            result[key] = Evidence(
                Status.EVIDENCE_GATED, reason="CAPABILITY_NOT_ESTABLISHED"
            ).record()
    result["intrinsic_mask"] = Evidence(
        Status.EVIDENCE_GATED, reason="P052_P059_PLANNED_NO_MASK"
    ).record()
    result["graph_mask"] = Evidence(
        Status.EVIDENCE_GATED, reason="GRAPH_VALUE_NOT_SUPPORTED"
    ).record()
    return result


def align(
    case: dict[str, Any], queries: list[dict[str, Any]], source_hash: str
) -> list[dict[str, Any]]:
    """Map permitted capabilities to exact frozen query IDs without regenerating text."""
    rows = [q for q in queries if q["case_id"] == case["case_id"]]
    require(sorted(q["family"] for q in rows) == FAMILIES[case["dataset"]], "QUERY_FAMILY_MISMATCH")
    capability = {
        "P094": "prediction",
        "P095": "structure",
        "P096": "motifs",
        "P097": "TreeSHAP",
        "P098": "motifs",
        "P099": "confidence",
    }
    result = []
    for q in rows:
        require(
            q["dataset"] == case["dataset"]
            and q["query_id"] == case["case_id"] + "-" + q["family"],
            "QUERY_IDENTITY_MISMATCH",
        )
        require(fingerprint(q["text"]) == q["text_hash"], "QUERY_TEXT_MISMATCH")
        result.append(
            {
                "case_id": case["case_id"],
                "query_family": q["family"],
                "explanation_capability": capability[q["family"]],
                "serialization_version": q["template_version"],
                "retrieval_query_id": q["query_id"],
                "semantic_status": "PROVISIONAL_SEMANTICS_LIMITED",
                "query_text_hash": q["text_hash"],
                "artifact_fingerprint": source_hash,
            }
        )
    return sorted(result, key=lambda r: r["query_family"])
