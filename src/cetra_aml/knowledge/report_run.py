"""Offline Phase 18 orchestration; never opens retrieval judgments or invokes models."""

from __future__ import annotations

import copy
import platform
import re
import subprocess
import time
from collections import Counter
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import jsonschema  # type: ignore[import-untyped]
import yaml

from cetra_aml.knowledge.provenance import (
    ROOT,
    file_sha256,
    fingerprint,
    freeze_json,
    read,
    require,
)
from cetra_aml.schema_validation import validate_record

POLICY = "knowledge_registry/phase18_policy_registry.yaml"
EVIDENCE = "evaluation_registry/phase18_evidence.json"
RESULTS = "evaluation_registry/phase18_fixture_results.json"
SCHEMA = "src/cetra_aml/schemas/phase18_evaluation.schema.json"


def policy(root: Path = ROOT) -> dict[str, Any]:
    """Verify the frozen policy's canonical fingerprint before any evaluation."""
    value: dict[str, Any] = read(root / POLICY)
    require(
        value["policy_fingerprint"]
        == fingerprint({k: v for k, v in value.items() if k != "policy_fingerprint"}),
        "POLICY_FINGERPRINT_MISMATCH",
    )
    return value


def audit(root: Path = ROOT) -> dict[str, Any]:
    """Read only approved status artifacts and ledger, never human annotations."""
    p17 = read(root / "evaluation_registry/phase17_evidence.json")["payload"]
    tasks = yaml.safe_load(
        (root / "planning/master_work_breakdown.yaml").read_text(encoding="utf-8")
    )["tasks"]
    require([t["id"] for t in tasks] == [f"P{i:03}" for i in range(1, 201)], "LEDGER_IDENTITY")
    require(all(t["status"] == "planned" for t in tasks[102:108]), "PHASE16_STATUS_CHANGED")
    require(all(t["status"] == "partial" for t in tasks[108:115]), "PHASE17_STATUS_CHANGED")
    require(p17["canonical_reports_successful"] == 0, "STARTING_STATE_CHANGED_REVIEW_REQUIRED")
    require(p17["decision"] == "GEN-PATH-3", "PHASE17_DECISION_CHANGED")
    require(p17["phase16_state"] == "PHASE16_HUMAN_JUDGMENTS_REQUIRED", "PHASE16_STATE_CHANGED")
    return {
        "phase": "PHASE_18P",
        "phase16_status": p17["phase16_state"],
        "phase17_decision": p17["decision"],
        "real_reports": 0,
        "status_counts_case_sensitive": dict(Counter(t["status"] for t in tasks)),
        "tasks": [
            {"id": t["id"], "title": t["canonical_title"], "status": t["status"]}
            for t in tasks[115:126]
        ],
        "policy_fingerprint": policy(root)["policy_fingerprint"],
        "scientific_status": "SCIENTIFIC_EVALUATION_PENDING",
    }


def evaluate_bound_report(bundle: dict[str, Any], root: Path = ROOT) -> dict[str, Any]:
    """Evaluate a supplied bound report, leaving absent semantic judgments unresolved."""
    from cetra_aml.knowledge.report_safety import evaluate_report

    report, context = bundle["report"], bundle["context"]
    jsonschema.validate(
        report, read(root / "src/cetra_aml/schemas/phase17_investigation_report.schema.json")
    )
    jsonschema.validate(context, read(root / "src/cetra_aml/schemas/phase17_context.schema.json"))
    require(
        report["report_hash"]
        == fingerprint({k: v for k, v in report.items() if k != "report_hash"}),
        "REPORT_HASH_MISMATCH",
    )
    require(
        report["provenance"]["context_fingerprint"] == fingerprint(context), "CONTEXT_HASH_MISMATCH"
    )
    from cetra_aml.knowledge.grounded_generation import output_schema

    require(
        report["provenance"]["schema_fingerprint"] == fingerprint(output_schema(root)),
        "SCHEMA_HASH_MISMATCH",
    )
    prompt = read(root / "knowledge_registry/phase17_prompt_registry.yaml")["payload"]
    require(
        report["provenance"]["prompt_fingerprint"] == prompt["prompt_fingerprint"],
        "PROMPT_HASH_MISMATCH",
    )
    value = evaluate_report(report, context)
    return {
        "schema_version": "1.0.0",
        "kind": "report_evaluation",
        "scope": "ENGINEERING_ONLY",
        "bindings": {
            "report_hash": report["report_hash"],
            "context_hash": fingerprint(context),
            "prompt_hash": report["provenance"]["prompt_fingerprint"],
            "schema_hash": report["provenance"]["schema_fingerprint"],
            "provider": report["provenance"]["provider_id"],
            "model": report["provenance"]["model_id"],
            "retrieval_bundle": fingerprint(context["RETRIEVED_EVIDENCE"]),
            "evaluation_policy_fingerprint": policy(root)["policy_fingerprint"],
            "evaluation_timestamp": datetime.now(UTC).isoformat(),
        },
        "result": value,
        "semantic_support": "SEMANTIC_SUPPORT_NOT_EVALUATED",
    }


def evaluate_phase17_run(run_id: str, root: Path = ROOT) -> dict[str, Any]:
    """Replay only an explicitly registered successful canonical manifest, never OOM runs."""
    require(bool(re.fullmatch(r"[A-Za-z0-9_-]+", run_id)), "INVALID_RUN_ID")
    manifest_path = root / "evaluation_registry/phase18_replay_inputs" / f"{run_id}.json"
    require(
        manifest_path.is_file(),
        "SCIENTIFIC_EVALUATION_PENDING: registered successful Phase17 replay manifest required",
    )
    manifest = read(manifest_path)
    require(
        manifest["phase16_status"] == "COMPLETE"
        and manifest["retriever_status"] == "CANONICAL_SELECTED",
        "FINAL_RETRIEVER_REQUIRED",
    )
    require(
        manifest["run_id"] == run_id and bool(manifest["reports"]), "REAL_REPORT_DATASET_ABSENT"
    )
    selection_path = root / "evaluation_registry/phase16_selected_retriever.yaml"
    require(selection_path.is_file(), "FROZEN_SELECTION_REQUIRED")
    selection = read(selection_path)
    jsonschema.validate(
        selection, read(root / "src/cetra_aml/schemas/phase17_selection.schema.json")
    )
    require(file_sha256(selection_path) == manifest["selection_sha256"], "SELECTION_HASH_MISMATCH")
    results = []
    packages = []
    support_reviews = []
    sealed_mappings = []
    for item in manifest["reports"]:
        path = (root / item["bundle_path"]).resolve()
        require((root / "data/knowledge").resolve() in path.parents, "REPLAY_PATH_ESCAPE")
        require(file_sha256(path) == item["sha256"], "REPLAY_HASH_MISMATCH")
        bundle = read(path)
        require(
            bundle["report"]["retriever_selection_status"] == "CANONICAL_SELECTED",
            "PROVISIONAL_REPORT",
        )
        result = evaluate_bound_report(bundle, root)
        results.append(result)
        passages = {p["evidence_id"]: p for p in bundle["context"]["RETRIEVED_EVIDENCE"]}
        support_reviews.append(
            {
                "report_hash": bundle["report"]["report_hash"],
                "context_hash": fingerprint(bundle["context"]),
                "policy_fingerprint": policy(root)["policy_fingerprint"],
                "claims": [
                    {
                        "claim": r["claim"],
                        "evidence": [
                            passages[eid] for eid in r["claim"]["evidence_ids"] if eid in passages
                        ],
                        "human_label": None,
                        "assessor_id": None,
                    }
                    for r in result["result"]["claim_results"]
                ],
                "status": "HUMAN_SUPPORT_LABELS_REQUIRED",
            }
        )
        from cetra_aml.knowledge.report_blinding import build_blinded_package

        projected = copy.deepcopy(bundle["report"])
        projected["assessment_citations"] = [
            {"evidence_id": eid, "text": p["text"]} for eid, p in passages.items()
        ]
        package, sealed = build_blinded_package(
            item["case_summary"],
            [projected],
            identity_tokens=manifest["identity_tokens"],
            seed=42,
            scope="HUMAN_REVIEW_TEMPLATE",
        )
        packages.append(package)
        sealed_mappings.append(sealed)
    output = {
        "run_id": run_id,
        "evaluations": results,
        "semantic_review_status": "HUMAN_SUPPORT_LABELS_REQUIRED",
        "human_assessments": 0,
    }
    directory = root / "data/knowledge/phase18_replays" / run_id
    require(not directory.exists(), "REPLAY_OUTPUT_ALREADY_EXISTS")
    freeze_json(directory / "evaluations.json", output)
    freeze_json(directory / "support_review.json", support_reviews)
    freeze_json(directory / "assessor_packages.json", packages)
    freeze_json(directory / "coordinator_only" / "sealed_mappings.json", sealed_mappings)
    return output


def activity(
    mode: str, operation: Callable[[], dict[str, Any]], root: Path = ROOT
) -> dict[str, Any]:
    """Record actual CPU execution, including failures, with the experiment schema."""
    start, timer = datetime.now(UTC), time.perf_counter()
    outcome: dict[str, Any] | None = None
    failure: str | None = None
    try:
        outcome = operation()
        return outcome
    except Exception as exc:
        failure = f"{type(exc).__name__}: {exc}"
        raise
    finally:
        record: dict[str, Any] = {
            "schema_version": "1.0.0",
            "experiment_id": "phase18-" + start.strftime("%Y%m%dT%H%M%S%f"),
            "hypothesis": "Fixture-only report safety engineering",
            "changed_variable": mode,
            "expected_observation": "Preregistered synthetic checks pass; scientific readiness remains pending",
            "stopping_rule": "Fail closed on schema, provenance or policy mismatch; no model retry",
            "git_commit": subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=root, text=True
            ).strip(),
            "configuration_checksum": file_sha256(root / POLICY),
            "dataset_checksum": file_sha256(root / "tests/fixtures/phase18/cases.json"),
            "split_identifier": "PHASE18_FIXTURES_NO_TRAIN_TEST_SPLIT",
            "feature_manifest_identifier": POLICY,
            "seed": 42,
            "model": "NONE_DETERMINISTIC_CPU",
            "loss": "NOT_APPLICABLE",
            "imbalance_strategy": "NOT_APPLICABLE",
            "calibration_method": "NOT_APPLICABLE",
            "hardware": platform.machine() + " CPU; no accelerator called",
            "software_environment": "Python " + platform.python_version(),
            "start_time": start.isoformat(),
            "elapsed_time": time.perf_counter() - timer,
            "peak_ram": -1,
            "peak_vram": 0,
            "checkpoint_path": "NOT_APPLICABLE",
            "predictions_path": "NOT_APPLICABLE",
            "explanations_path": "NOT_APPLICABLE",
            "retrieval_outputs_path": "NOT_APPLICABLE",
            "metrics": {"outcome_fingerprint": fingerprint(outcome) if outcome else None},
            "failure_status": "FAILED" if failure else "SUCCEEDED",
            "artifacts": {
                "failure": failure,
                "resource_note": "Process peak RAM unavailable (-1 sentinel); no GPU used",
                "output_registry": RESULTS,
            },
        }
        validate_record(record, "experiment_result")
        freeze_json(
            root / "evaluation_registry/phase18_runs" / (record["experiment_id"] + ".json"), record
        )
