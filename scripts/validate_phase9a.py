"""Validate tracked Phase 9A evidence without requiring local Ethereum source data or SHAP."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any, cast

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]
ADDRESS = re.compile(r"0x[0-9a-fA-F]{40}")


def _yaml(path: str) -> dict[str, Any]:
    value = yaml.safe_load((ROOT / path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must be a mapping")
    return cast(dict[str, Any], value)


def _json(path: str) -> dict[str, Any]:
    value = json.loads((ROOT / path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must be an object")
    return cast(dict[str, Any], value)


def _canonical_text_sha256(path: Path) -> str:
    """Hash tracked text with repository-canonical LF line endings."""
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def validate() -> list[str]:
    """Return Phase 9A contract errors; an empty result means success."""
    errors: list[str] = []
    evidence = _json("evaluation_registry/phase9a_evidence.json")
    local = _json("evaluation_registry/phase9a_local_explanations.json")
    firewall = _yaml("evaluation_registry/phase9a_explanation_firewall.yaml")
    provenance = _yaml("evaluation_registry/ethereum_feature_provenance.yaml")
    ledger = _yaml("planning/master_work_breakdown.yaml")
    evidence_schema = _json("src/cetra_aml/schemas/phase9a_evidence.schema.json")
    local_schema = _json("src/cetra_aml/schemas/phase9a_local_explanation.schema.json")
    try:
        jsonschema.Draft202012Validator(evidence_schema).validate(evidence)
    except jsonschema.ValidationError as exc:
        errors.append(f"phase9a evidence schema: {exc.message}")
    explanations = cast(list[dict[str, Any]], local.get("explanations", []))
    for index, explanation in enumerate(explanations):
        try:
            jsonschema.Draft202012Validator(local_schema).validate(explanation)
        except jsonschema.ValidationError as exc:
            errors.append(f"local explanation {index}: {exc.message}")
    if firewall.get("status") != "CANONICAL_TEST_EXPLAINED":
        errors.append("explanation firewall is not CANONICAL_TEST_EXPLAINED")
    if firewall.get("test_explanations_generated_before_freeze") is not False:
        errors.append("test explanations were generated before explainer freeze")
    if firewall.get("background_membership_partition") != "train_only":
        errors.append("canonical background is not train-only")
    background_ids = firewall.get("background_member_ids", [])
    if len(background_ids) != 512 or len(set(background_ids)) != 512:
        errors.append("background membership must contain 512 unique hashed training IDs")
    if firewall.get("canonical_explanation_count") != 703:
        errors.append("canonical explanation count must be 703")
    features = cast(list[dict[str, Any]], provenance.get("features", []))
    used = [item for item in features if item.get("used_by_hgb") is True]
    if len(used) != 34 or provenance.get("model_feature_count") != 34:
        errors.append("feature provenance must resolve exactly 34 model inputs")
    prohibited = {"Index", "Address", "FLAG"}
    if any(item.get("original_source_name") in prohibited for item in used):
        errors.append("identifier or target field entered HGB feature provenance")
    known_names = {str(item["original_source_name"]) for item in used}
    cohorts = {name: 0 for name in ("TP", "TN", "FP", "FN")}
    hashes: set[str] = set()
    for explanation in explanations:
        cohort = str(explanation["outcome_cohort"])
        cohorts[cohort] += 1
        hashes.add(str(explanation["target_hash"]))
        feature_rows = cast(list[dict[str, Any]], explanation["features"])
        names = [str(item["source_name"]) for item in feature_rows]
        ranks = [int(item["rank"]) for item in feature_rows]
        if (
            len(set(names)) != 34
            or set(names) != known_names
            or sorted(ranks) != list(range(1, 35))
        ):
            errors.append(f"{explanation['explanation_id']}: feature order/names/ranks invalid")
    if cohorts["FP"] != 5 or cohorts["FN"] != 6:
        errors.append("tracked local evidence must include all five FP and six FN")
    if len(explanations) != 15 or len(hashes) != 15:
        errors.append(
            "tracked local evidence must contain 11 errors and four deterministic correct cases"
        )
    privacy_paths = [
        "evaluation_registry/phase9a_evidence.json",
        "evaluation_registry/phase9a_local_explanations.json",
        "evaluation_registry/phase9a_global_shap.json",
        "evaluation_registry/phase9a_diagnostics.json",
        "evaluation_registry/phase9a_explanation_firewall.yaml",
    ]
    for path in privacy_paths:
        if ADDRESS.search((ROOT / path).read_text(encoding="utf-8")):
            errors.append(f"raw Ethereum address found in tracked Phase 9A artifact: {path}")
    tasks = {item["id"]: item for item in cast(list[dict[str, Any]], ledger["tasks"])}
    for task_id in ("P046", "P050"):
        if tasks[task_id].get("status") != "complete" or not tasks[task_id].get("artifacts"):
            errors.append(f"{task_id} must be complete with artifact evidence")
    for task_id in ("P043", "P044", "P045", "P047", "P048", "P049", "P051"):
        if tasks[task_id].get("status") != "planned":
            errors.append(f"{task_id} must remain planned/evidence-gated")
    if (
        evidence.get("status") != "PARTIAL_EVIDENCE_GATED"
        or evidence.get("tasks", {}).get("phase9_overall") != "partial"
    ):
        errors.append("Phase 9 must remain partial/evidence-gated")
    for entry in cast(
        list[dict[str, Any]],
        _yaml("evaluation_registry/phase9a_artifact_registry.yaml")["artifacts"],
    ):
        if entry.get("public_tracked"):
            path = ROOT / str(entry["artifact"])
            if not path.is_file():
                errors.append(f"tracked artifact missing: {entry['artifact']}")
            elif _canonical_text_sha256(path) != entry.get("sha256"):
                errors.append(f"tracked artifact checksum mismatch: {entry['artifact']}")
    return errors


def main() -> int:
    """Validate Phase 9A and return a shell-friendly status."""
    try:
        errors = validate()
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(f"Phase 9A validation failed: {exc}", file=sys.stderr)
        return 1
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("Phase 9A valid: P046/P050 complete; 703 privacy-safe explanations; Phase 9 partial.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
