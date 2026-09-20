"""Phase 17 tracked validation and optional exact local context/report replay."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import jsonschema  # type: ignore[import-untyped]

from cetra_aml.knowledge.grounded_context import PROVISIONAL, SavedEvidenceStore, select_cases
from cetra_aml.knowledge.grounded_generation import (
    PROMPT,
    output_schema,
    validate_content,
    verify_citations,
)
from cetra_aml.knowledge.grounded_run import PLAN, check_parents
from cetra_aml.knowledge.provenance import ROOT, file_sha256, fingerprint, read, require
from cetra_aml.schema_validation import validate_record


def validate(root: Path = ROOT, *, real_local: bool = False) -> dict[str, Any]:
    """Check artifacts, identities, frozen state and arithmetic without inference or labels."""
    schema = read(root / "src/cetra_aml/schemas/phase17_artifact.schema.json")
    paths = [
        *sorted((root / "knowledge_registry").glob("phase17_*.json")),
        *sorted((root / "knowledge_registry").glob("phase17_*.yaml")),
        *sorted((root / "evaluation_registry").glob("phase17_*.json")),
        *sorted((root / "evaluation_registry").glob("phase17_*.yaml")),
        root / "evaluation_registry/research_claims_phase17.yaml",
    ]
    for path in paths:
        if path.exists():
            jsonschema.validate(read(path), schema)
    plan = read(root / PLAN)["payload"]
    for path, checksum in plan["parent_bindings"].items():
        if not path.startswith("data/") or real_local:
            require(file_sha256(root / path) == checksum, "frozen parent changed: " + path)
    cases = select_cases(read(root / "knowledge_registry/phase15_cases.json")["payload"]["records"])
    require([c["case_id"] for c in cases] == plan["selected_case_ids"], "case set changed")
    require(plan["retriever_selection_status"] == PROVISIONAL, "provisional selection changed")
    prompt = read(root / "knowledge_registry/phase17_prompt_registry.yaml")["payload"]
    from cetra_aml.knowledge.grounded_context import text_hash

    require(prompt["prompt_fingerprint"] == text_hash(PROMPT), "prompt changed")
    require(prompt["schema_fingerprint"] == fingerprint(output_schema(root)), "schema changed")
    snapshot = read(root / "knowledge_registry/phase17_context_snapshot.json")["payload"]
    generation = read(root / "evaluation_registry/phase17_generation_results.json")["payload"][
        "records"
    ]
    evidence = read(root / "evaluation_registry/phase17_evidence.json")["payload"]
    provider = read(root / "evaluation_registry/phase17_provider_evaluation.json")["payload"][
        "local"
    ]
    require(
        evidence["phase18_readiness"] == "NOT_READY_FINAL_RETRIEVER_PENDING", "phase18 boundary"
    )
    require(
        evidence["compute"]["local_llm_calls"]
        == 1 + len(generation) + evidence["compute"].get("diagnostic_local_llm_calls", 0),
        "call arithmetic",
    )
    require(provider["cases_attempted"] == len(generation), "attempt arithmetic")
    require(
        provider["cases_completed"] == sum(r["failure"] is None for r in generation),
        "completion arithmetic",
    )
    require(
        all(r["retriever_selection_status"] == PROVISIONAL for r in generation), "report status"
    )
    firewall = read(root / "evaluation_registry/phase17_firewall.yaml")["payload"]
    for key in (
        "phase16_human_labels_accessed",
        "phase16_qrels_accessed",
        "final_retriever_selected",
        "predictive_ground_truth_used",
        "LLM_used_for_retrieval",
        "LLM_used_for_context_construction",
        "external_web_search_used_by_generation",
        "Phase18_tasks_executed",
        "remote_real_context_allowed",
    ):
        require(firewall[key] is False, "firewall violation: " + key)
    for path in (root / "evaluation_registry/phase17_runs").glob("*.json"):
        validate_record(read(path), "experiment_result")
    local_reports = 0
    if real_local:
        store = SavedEvidenceStore(root)
        check_parents(plan, root)
        contexts = {}
        for row in snapshot["records"]:
            require("failure" not in row, "context construction failed")
            context = read(root / row["context_path"])
            require(
                file_sha256(root / row["context_path"]) == row["context_file_sha256"],
                "context file changed",
            )
            require(fingerprint(context) == row["context_fingerprint"], "context changed")
            jsonschema.validate(
                context, read(root / "src/cetra_aml/schemas/phase17_context.schema.json")
            )
            contexts[row["case_id_hash"]] = context
        for row in generation:
            if row["failure"]:
                continue
            report = read(root / row["report_path"])
            require(
                file_sha256(root / row["report_path"]) == row["report_file_sha256"],
                "report file changed",
            )
            require(
                fingerprint({k: v for k, v in report.items() if k != "report_hash"})
                == report["report_hash"],
                "report hash",
            )
            jsonschema.validate(
                report,
                read(root / "src/cetra_aml/schemas/phase17_investigation_report.schema.json"),
            )
            context = contexts[row["case_id_hash"]]
            validate_content(report["content"], context, output_schema(root))
            result = verify_citations(
                report["citations"], context, store.chunks, store.sources, store.anchors
            )
            require(result["status"] == "MECHANICALLY_RESOLVED", "citation failure")
            require(
                report["provenance"]["context_fingerprint"] == fingerprint(context),
                "report binding",
            )
            local_reports += 1
    return {
        "status": "VALID_PARTIAL_PARALLEL_ENGINEERING",
        "artifacts_checked": len(paths),
        "real_local_reports_verified": local_reports,
        "phase18": "NOT_READY_FINAL_RETRIEVER_PENDING",
    }
