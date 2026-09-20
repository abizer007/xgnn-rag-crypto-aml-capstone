"""Immutable Phase 17 run preparation, local execution and tracked engineering evidence."""

from __future__ import annotations

import importlib
import os
import platform
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path
from statistics import mean, median
from typing import Any

import jsonschema  # type: ignore[import-untyped]

from cetra_aml.knowledge.grounded_context import (
    CASE_SET,
    PARENT,
    PROVISIONAL,
    ROUTE_CAPS,
    SavedEvidenceStore,
    build_context,
    select_cases,
    text_hash,
)
from cetra_aml.knowledge.grounded_fixtures import fixture_context
from cetra_aml.knowledge.grounded_generation import (
    PROMPT,
    PROMPT_ID,
    generate,
    output_schema,
    render_report,
    verify_citations,
)
from cetra_aml.knowledge.grounded_providers import CONFIG, MODEL_ID, REVISION, TransformersProvider
from cetra_aml.knowledge.provenance import (
    ROOT,
    file_sha256,
    fingerprint,
    freeze_json,
    read,
    require,
)
from cetra_aml.schema_validation import validate_record

MODEL_PATH = "data/knowledge/phase17-models/Qwen3-1.7B"
RUN_ID = "phase17-provisional-v1-2026-09-09"
MODEL_REGISTRY = "knowledge_registry/phase17_models.yaml"
PLAN = "knowledge_registry/phase17_plan.json"


def artifact(root: Path, path: str, kind: str, payload: Any) -> None:
    """Persist immutable versioned engineering records, without corpus text."""
    value = {"schema_version": "1.0.0", "kind": kind, "payload": payload}
    jsonschema.validate(value, read(root / "src/cetra_aml/schemas/phase17_artifact.schema.json"))
    freeze_json(root / path, value)


def prepare(root: Path = ROOT) -> dict[str, Any]:
    """Freeze parents, deterministic cases, generation config, prompt and official model hashes."""
    if (root / PLAN).exists():
        plan: dict[str, Any] = read(root / PLAN)["payload"]
        return plan
    store = SavedEvidenceStore(root)
    cases = select_cases(store.cases)
    timestamp = datetime.now(UTC).isoformat()
    local = root / MODEL_PATH
    require((local / "model.safetensors.index.json").is_file(), "LOCAL_MODEL_UNAVAILABLE")
    files = {p.name: file_sha256(p) for p in sorted(local.iterdir()) if p.is_file()}
    model_config = read(local / "config.json")
    require(model_config["model_type"] == "qwen3", "official model type mismatch")
    artifact(
        root,
        MODEL_REGISTRY,
        "models",
        {
            "local": {
                "provider_type": "TRANSFORMERS",
                "model_id": MODEL_ID,
                "revision": REVISION,
                "license": "Apache-2.0",
                "parameter_count_model_card": "1.7B",
                "context_window": 32768,
                "official_card": "https://huggingface.co/Qwen/Qwen3-1.7B/blob/"
                + REVISION
                + "/README.md",
                "transformers_minimum": "4.51.0",
                "file_sha256": files,
                "tokenizer_files": [
                    n
                    for n in files
                    if n in ("tokenizer.json", "tokenizer_config.json", "merges.txt", "vocab.json")
                ],
                "runtime_method": "official_transformers_auto",
                "native_schema_enforcement": False,
                "processing_status": "LOCAL_ONLY",
                "downloads": 1,
                "execution_status": "ACQUIRED_EXECUTION_PENDING",
                "configuration": CONFIG,
            },
            "api": {
                "provider_type": "OPENAI_RESPONSES",
                "model_id": "gpt-5.6-luna",
                "availability_documentation": "https://developers.openai.com/api/docs/models/gpt-5.6-luna",
                "availability_verified_date": "2026-09-09",
                "native_schema_enforcement": True,
                "credential_present": bool(os.environ.get("OPENAI_API_KEY")),
                "execution_status": "API_EXECUTION_BLOCKED_NO_CREDENTIAL"
                if not os.environ.get("OPENAI_API_KEY")
                else "NOT_EXECUTED",
                "real_context_status": "API_REAL_CONTEXT_EXECUTION_BLOCKED_RIGHTS",
                "rights_basis": "knowledge_registry/phase12_v2_sources.json; PERMITTED_LOCAL_RESEARCH_ONLY",
                "rights_registry_sha256": file_sha256(
                    root / "knowledge_registry/phase12_v2_sources.json"
                ),
                "fixture_testing": "MOCK_TRANSPORT_ONLY_NOT_PROVIDER_EXECUTION",
                "store": False,
                "tools": [],
                "cost": "UNAVAILABLE_NO_API_EXECUTION",
            },
        },
    )
    artifact(
        root,
        "knowledge_registry/phase17_prompt_registry.yaml",
        "prompt",
        {
            "prompt_id": PROMPT_ID,
            "version": "1.0.0",
            "frozen_timestamp": timestamp,
            "prompt_fingerprint": text_hash(PROMPT),
            "schema_fingerprint": fingerprint(output_schema(root)),
            "prompt": PROMPT,
        },
    )
    # Bind only immutable parent artifacts. Do not touch or hash human judgment files.
    paths = [
        "knowledge_registry/phase15_query_snapshot.json",
        "evaluation_registry/phase15_retrieval_results.json",
        "knowledge_registry/phase13_normalized_snapshot.json",
        "knowledge_registry/phase13_documents.json",
        "knowledge_registry/phase13_chunks.json",
        "knowledge_registry/phase13_anchors.json",
        "knowledge_registry/phase12_v2_sources.json",
    ]
    snapshot = read(root / paths[0])["payload"]
    paths += list(snapshot["bindings"])
    paths += [p["path"] for p in snapshot["parent_checks_before"]]
    plan = {
        "run_id": RUN_ID,
        "case_set_id": CASE_SET,
        "frozen_timestamp": timestamp,
        "selected_case_ids": [c["case_id"] for c in cases],
        "case_datasets": {c["case_id"]: c["dataset"] for c in cases},
        "selection": "sha256(case_set_id + case_id), first two per dataset",
        "primary_query_policy": "frozen Phase15 secondary_baselines: P094 Ethereum/Elliptic2; P095 AMLSim",
        "route_caps": ROUTE_CAPS,
        "ranking": "saved route/rank order; deduplicate chunk IDs",
        "parent_fingerprint": PARENT,
        "retrieval_method": "hybrid_reranked",
        "retriever_label": "HYBRID_RRF_CROSSENCODER",
        "retriever_selection_status": PROVISIONAL,
        "retrieval_role": "PROVISIONAL_ENGINEERING_RETRIEVER",
        "config": CONFIG,
        "parent_bindings": {p: file_sha256(root / p) for p in sorted(set(paths))},
    }
    artifact(root, PLAN, "plan", plan)
    return plan


def check_parents(plan: dict[str, Any], root: Path) -> None:
    """Check frozen dependencies without opening any Phase 16 judgment artifacts."""
    prompt = read(root / "knowledge_registry/phase17_prompt_registry.yaml")["payload"]
    require(prompt["prompt_fingerprint"] == text_hash(PROMPT), "FROZEN_PROMPT_CHANGED")
    require(
        prompt["schema_fingerprint"] == fingerprint(output_schema(root)), "FROZEN_SCHEMA_CHANGED"
    )
    require(
        read(root / MODEL_REGISTRY)["payload"]["local"]["configuration"] == plan["config"],
        "FROZEN_GENERATION_CONFIG_CHANGED",
    )
    for p, checksum in plan["parent_bindings"].items():
        require(file_sha256(root / p) == checksum, "FROZEN_PARENT_CHANGED:" + p)


def selected_registration(root: Path, bundle_path: Path) -> dict[str, Any]:
    """Validate future selected-bundle input. No judgments or quality metrics are read."""
    path = root / "knowledge_registry/phase16_selected_retriever.yaml"
    require(path.is_file(), "FINAL_RETRIEVER_PENDING")
    import yaml

    selection: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8"))
    jsonschema.validate(
        selection, read(root / "src/cetra_aml/schemas/phase17_selection.schema.json")
    )
    require(selection["phase15_snapshot_fingerprint"] == PARENT, "selected parent mismatch")
    require(
        (root / selection["retrieval_bundle_path"]).resolve() == bundle_path.resolve(),
        "selected bundle path mismatch",
    )
    require(
        file_sha256(bundle_path) == selection["retrieval_bundle_sha256"],
        "selected bundle checksum mismatch",
    )
    return selection


def run(
    root: Path = ROOT, *, selected_bundle: Path | None = None, run_id: str = RUN_ID
) -> dict[str, Any]:
    """Exercise one fixture, then six bounded contexts; preserve failed attempts exactly."""
    plan = prepare(root)
    check_parents(plan, root)
    selection = selected_registration(root, selected_bundle) if selected_bundle else None
    require(not selection or run_id != RUN_ID, "REPLAY_REQUIRES_NEW_RUN_VERSION")
    require(bool(__import__("re").fullmatch(r"phase17-[a-zA-Z0-9-]+", run_id)), "unsafe run ID")
    local_run = root / "data/knowledge" / run_id
    # Exclusive reservation stops accidental repeated model batches after an interrupted run.
    local_run.mkdir(parents=True, exist_ok=False)
    store = SavedEvidenceStore(root)
    if selected_bundle:
        store.results = read(selected_bundle)["payload"]
        store.result_hash = file_sha256(selected_bundle)
        require(store.results["snapshot_fingerprint"] == PARENT, "replay parent mismatch")
    records, context_records, verification_records = [], [], []
    model = read(root / MODEL_REGISTRY)["payload"]["local"]
    for name, checksum in model["file_sha256"].items():
        require(file_sha256(root / MODEL_PATH / name) == checksum, "MODEL_FILE_CHANGED")
    provider = TransformersProvider(root / MODEL_PATH, plan["config"])
    fixture = fixture_context()
    fixture_report, fixture_audit = generate(provider, fixture, plan["config"], root)
    freeze_json(local_run / "fixture_audit.json", fixture_audit)
    if fixture_report:
        freeze_json(local_run / "fixture_report.json", fixture_report)
    method = selection["retrieval_method"] if selection else plan["retrieval_method"]
    # Freeze all real contexts BEFORE real model outputs; local fixture success is the only gate.
    contexts = []
    for case in select_cases(store.cases):
        try:
            bundle = store.bundle(case, method, selection)
            context, audit = build_context(
                case,
                store.case_hash,
                bundle,
                lambda c: provider.count_input(c, output_schema(root)),
                plan["config"]["input_cap"],
            )
            jsonschema.validate(
                context, read(root / "src/cetra_aml/schemas/phase17_context.schema.json")
            )
            path = local_run / (case["case_id"] + ".context.json")
            freeze_json(path, context)
            contexts.append((case, context))
            context_records.append(
                {
                    "case_id_hash": case["case_id"],
                    "dataset": case["dataset"],
                    "context_path": path.relative_to(root).as_posix(),
                    "context_file_sha256": file_sha256(path),
                    "retriever_selection_status": context["retriever_selection_status"],
                    **audit,
                }
            )
        except (ValueError, KeyError, StopIteration) as exc:
            context_records.append(
                {"case_id_hash": case["case_id"], "failure": type(exc).__name__ + ": " + str(exc)}
            )
    snapshot = {
        "case_set_id": CASE_SET,
        "run_id": run_id,
        "records": context_records,
        "retriever_selection_status": "CANONICAL_SELECTED" if selection else PROVISIONAL,
        "parent_fingerprint": PARENT,
        "packing_policy": ROUTE_CAPS,
        "config_fingerprint": fingerprint(plan["config"]),
        "token_counter": MODEL_ID + "@" + REVISION,
    }
    freeze_json(local_run / "context_snapshot.json", snapshot)
    if fixture_report:
        for case, context in contexts:
            report, audit = generate(provider, context, plan["config"], root)
            audit["dataset"] = case["dataset"]
            if report:
                result = verify_citations(
                    report["citations"], context, store.chunks, store.sources, store.anchors
                )
                result["case_id_hash"] = case["case_id"]
                verification_records.append(result)
                if result["status"] != "MECHANICALLY_RESOLVED":
                    audit["failure"] = "MECHANICAL_CITATION_FAILURE"
                else:
                    path = local_run / (case["case_id"] + ".report.json")
                    freeze_json(path, report)
                    (local_run / (case["case_id"] + ".md")).write_text(
                        render_report(report), encoding="utf-8"
                    )
                    audit.update(
                        {
                            "report_path": path.relative_to(root).as_posix(),
                            "report_file_sha256": file_sha256(path),
                            "report_hash": report["report_hash"],
                            "citations_generated": len(report["citations"]),
                        }
                    )
            records.append(audit)
            freeze_json(local_run / (case["case_id"] + ".audit.json"), audit)
            print(
                f"Phase17 {case['dataset']} case completed: schema_valid={audit['schema_valid']}, failure={audit['failure']}",
                flush=True,
            )
            if audit["failure"] in ("LOCAL_CUDA_OOM", "LOCAL_ACCELERATOR_FAILURE"):
                break
    check_parents(plan, root)
    latencies = sorted(r["latency_seconds"] for r in records if "latency_seconds" in r)
    completed = sum(r["failure"] is None for r in records)
    evaluation = {
        "run_id": run_id,
        "local": {
            "cases_attempted": len(records),
            "cases_completed": completed,
            "schema_valid_first_pass": sum(r["schema_valid"] for r in records),
            "parse_failures": sum(r["failure"] == "JSONDecodeError" for r in records),
            "failure_count": len(records) - completed,
            "fixture": fixture_audit,
            "latency_mean_seconds": mean(latencies) if latencies else None,
            "latency_median_seconds": median(latencies) if latencies else None,
            "latency_p95_seconds": float(importlib.import_module("numpy").percentile(latencies, 95))
            if latencies
            else None,
            "input_tokens": sum(r.get("input_tokens") or 0 for r in records),
            "output_tokens": sum(r.get("output_tokens") or 0 for r in records),
            "runtime": provider.runtime,
            "execution_status": "LOCAL_REAL_EXECUTED" if records else "LOCAL_FIXTURE_FAILED",
            "oom_count": sum(r["failure"] == "LOCAL_CUDA_OOM" for r in records),
            "fallback_count": 0,
        },
        "api": read(root / MODEL_REGISTRY)["payload"]["api"],
        "scope": "ENGINEERING_ONLY_NO_REPORT_QUALITY_RANKING",
    }
    decision = (
        "GEN-PATH-1"
        if completed == len(contexts) == 6
        else "GEN-PATH-4"
        if len(contexts) != 6
        else "GEN-PATH-3"
    )
    evidence = {
        "run_id": run_id,
        "decision": decision,
        "phase16_state": "PHASE16_HUMAN_JUDGMENTS_REQUIRED",
        "phase18_readiness": "NOT_READY_FINAL_RETRIEVER_PENDING",
        "retriever_selection_status": snapshot["retriever_selection_status"],
        "parent_bindings_checked": len(plan["parent_bindings"]),
        "context_count": len(contexts),
        "compute": {
            "training": 0,
            "predictive_inference": 0,
            "SHAP": 0,
            "retrieval_inference": 0,
            "source_reparse": 0,
            "index_rebuild": 0,
            "local_llm_calls": 1 + len(records),
            "api_calls": 0,
            "model_downloads": 1,
        },
        "canonical_reports_successful": completed,
        "phase17_status": "PARTIAL_PARALLEL_ENGINEERING",
        "task_statuses": dict.fromkeys([f"P{i}" for i in range(109, 116)], "partial"),
    }
    artifacts = [
        ("knowledge_registry/phase17_context_snapshot.json", "contexts", snapshot),
        ("evaluation_registry/phase17_provider_evaluation.json", "provider_evaluation", evaluation),
        (
            "evaluation_registry/phase17_generation_results.json",
            "generation",
            {"run_id": run_id, "records": records},
        ),
        (
            "evaluation_registry/phase17_citation_verification.json",
            "citations",
            {
                "run_id": run_id,
                "records": verification_records,
                "scope": "MECHANICAL_ONLY_NOT_ENTAILMENT",
            },
        ),
        ("evaluation_registry/phase17_evidence.json", "evidence", evidence),
    ]
    for path, kind, payload in artifacts:
        target = (
            f"evaluation_registry/phase17_replays/{run_id}/{Path(path).name}" if selection else path
        )
        artifact(root, target, kind, payload)
    return evidence


def activity(root: Path, mode: str, operation: Any) -> Any:
    """Record actual command success/failure using the existing experiment-result schema."""
    start, timer = datetime.now(UTC), time.perf_counter()
    outcome = None
    failure = None
    try:
        outcome = operation()
        return outcome
    except Exception as exc:
        failure = type(exc).__name__
        raise
    finally:
        record = {
            "schema_version": "1.0.0",
            "experiment_id": "phase17-" + start.strftime("%Y%m%dT%H%M%S%f"),
            "hypothesis": "Provenance-preserving grounded-generation engineering",
            "changed_variable": mode,
            "expected_observation": "Schema-valid bounded generation",
            "stopping_rule": "Fail closed on provenance/provider error; no retry batch",
            "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
            "configuration_checksum": fingerprint(CONFIG),
            "dataset_checksum": PARENT,
            "split_identifier": CASE_SET,
            "feature_manifest_identifier": PLAN,
            "seed": CONFIG["seed"],
            "model": MODEL_ID,
            "loss": "NOT_APPLICABLE",
            "imbalance_strategy": "NOT_APPLICABLE",
            "calibration_method": "SAVED_PHASE11_ONLY",
            "hardware": "See provider runtime; CPU/GPU local",
            "software_environment": "Python " + platform.python_version(),
            "start_time": start.isoformat(),
            "elapsed_time": time.perf_counter() - timer,
            "peak_ram": -1,
            "peak_vram": -1,
            "checkpoint_path": MODEL_PATH,
            "predictions_path": "NOT_APPLICABLE",
            "explanations_path": "NOT_APPLICABLE",
            "retrieval_outputs_path": "evaluation_registry/phase15_retrieval_results.json",
            "metrics": {"outcome": outcome},
            "failure_status": "FAILED" if failure else "SUCCEEDED",
            "artifacts": {
                "failure_type": failure,
                "resource_note": "Per-generation VRAM in provider evidence; process RSS unavailable",
            },
        }
        validate_record(record, "experiment_result")
        freeze_json(
            root / "evaluation_registry/phase17_runs" / (record["experiment_id"] + ".json"), record
        )
