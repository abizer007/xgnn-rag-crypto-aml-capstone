"""Record measured engineering evidence without promoting skipped UI tests or scientific readiness."""

from __future__ import annotations

import importlib.util
import json
import platform
import re
import subprocess
import time
from collections import Counter
from datetime import UTC, datetime
from typing import Any

import yaml

from cetra_aml.dashboard.export import export_json, export_markdown
from cetra_aml.dashboard.fixtures import fixture_package
from cetra_aml.dashboard.loader import configuration, load_cases, source_metadata
from cetra_aml.dashboard.view_models import build_view
from cetra_aml.knowledge.provenance import ROOT, file_sha256
from cetra_aml.schema_validation import validate_record


def write(path: str, value: Any) -> None:
    """Write a reviewable registry JSON artifact."""
    (ROOT / path).write_text(
        json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def artifact(name: str, payload: dict[str, Any]) -> None:
    """Validate every dashboard evidence envelope before publishing."""
    value = {
        "schema_version": "1.0.0",
        "artifact_type": name,
        "scope": "PHASE20_ENGINEERING_ONLY",
        "payload": payload,
    }
    validate_record(value, "phase20_dashboard_artifact")
    write(f"evaluation_registry/phase20_{name}.json", value)


def main() -> None:
    """Measure local package operations and update only the 13 authorized ledger entries."""
    started = time.perf_counter()
    timestamp = datetime.now(UTC).isoformat()
    config = configuration(ROOT)
    missing = [x for x in ("streamlit", "plotly") if importlib.util.find_spec(x) is None]
    receipt_path = ROOT / "evaluation_registry/phase20_verification.json"
    receipts = (
        json.loads(receipt_path.read_text(encoding="utf-8"))["checks"]
        if receipt_path.exists()
        else []
    )
    ui_passed = not missing and any(
        "test_phase20_app.py" in " ".join(c["command"])
        and c["exit_code"] == 0
        and "skipped" not in c["output"]
        for c in receipts
    )
    checks_passed = any(
        "tests/test_phase20.py" in " ".join(c["command"]) and c["exit_code"] == 0 for c in receipts
    )
    measurements: dict[str, Any] = {}
    start = time.perf_counter()
    loaded = load_cases(ROOT)
    measurements["all_18_package_loading_and_validation"] = time.perf_counter() - start
    sources = source_metadata(ROOT)
    packages = [json.loads(p) for p in loaded.packages]
    start = time.perf_counter()
    views = [build_view(p, sources) for p in packages]
    measurements["all_18_view_models"] = time.perf_counter() - start
    start = time.perf_counter()
    build_view(packages[0], sources)
    measurements["single_case_view_data_only"] = time.perf_counter() - start
    start = time.perf_counter()
    export_json(views[0], timestamp)
    export_markdown(views[0], timestamp)
    measurements["one_case_json_and_markdown_export"] = time.perf_counter() - start
    measurements["fixture_graph_figure_setup"] = None
    if "plotly" not in missing:
        from cetra_aml.dashboard.visuals import graph_figure

        graph = build_view(fixture_package()).capability("graph").value
        start = time.perf_counter()
        graph_figure(graph)
        measurements["fixture_graph_figure_setup"] = time.perf_counter() - start
    measurements["streamlit_browser_startup"] = None
    measurements["case_switch_browser_render"] = None
    baseline = json.loads(
        (ROOT / "evaluation_registry/phase20_ledger_baseline.json").read_text(encoding="utf-8")
    )
    tasks = [t for t in baseline["tasks"] if 138 <= t["canonical_number"] <= 150]
    complete = {"P138", "P148"} if checks_passed else {"P138"}
    if ui_passed:
        complete |= {"P143", "P144", "P145", "P146", "P149"}
    statuses = {t["id"]: "complete" if t["id"] in complete else "partial" for t in tasks}
    files = sorted(
        {
            p.relative_to(ROOT).as_posix()
            for pattern in (
                "src/cetra_aml/dashboard/*.py",
                "src/cetra_aml/schemas/phase20*.json",
                "tests/test_phase20*.py",
                "tests/fixtures/phase20/*",
                "scripts/*phase20*.py",
                "dashboard/*.py",
                "configs/dashboard/*.yaml",
                "docs/investigator_dashboard*.md",
                "docs/phase20_usability_protocol.md",
            )
            for p in ROOT.glob(pattern)
        }
        | {".streamlit/config.toml"}
    )
    outcomes = [
        {
            "case_id": v.case_id,
            "dataset": v.dataset,
            "package_id": v.package_id,
            "package_hash": v.package_hash,
            "valid": True,
            "pipeline_status": v.pipeline_status,
            "report_available": v.capability("report").value is not None,
            "capabilities": {
                k: v.capability(k).status
                for k in (
                    "risk",
                    "structure",
                    "motifs",
                    "graph",
                    "transactions",
                    "timeline",
                    "report",
                )
            },
        }
        for v in views
    ]
    rows = []
    mapping = {
        138: ("contracts.py, app.py", "test_persistent_banner_contract"),
        139: ("visuals.py, panels.py", "test_fixture_display_capabilities_and_limits"),
        140: ("panels.py", "test_absence_abstention_and_evidence_presentation"),
        141: ("visuals.py", "test_fixture_display_capabilities_and_limits"),
        142: ("visuals.py, panels.py", "test_absence_abstention_and_evidence_presentation"),
        143: ("view_models.py, panels.py", "test_absence_abstention_and_evidence_presentation"),
        144: ("view_models.py, panels.py", "test_real_packages_no_raw_or_phase16_access"),
        145: ("loader.py, panels.py", "test_registered_evidence_metadata_and_context_references"),
        146: ("panels.py", "test_absence_abstention_and_evidence_presentation"),
        147: ("export.py, panels.py", "test_exports_redact_and_preserve_blocked_report"),
        148: ("feedback.py", "test_feedback_append_resume_and_isolation"),
        149: ("app.py, scripts/run_phase20_dashboard.py", "test_streamlit_workflow"),
        150: ("tests/test_phase20_app.py", "test_streamlit_workflow"),
    }
    for task in tasks:
        component, test = mapping[task["canonical_number"]]
        rows.append(
            {
                "task_id": task["id"],
                "canonical_title": task["canonical_title"],
                "component": component,
                "source_artifact": "Phase19 checksum-bound packages; separate hand-authored fixtures",
                "capability_condition": "Saved evidence only; missing topology/events/reports stay unavailable; UI execution requires optional dependencies",
                "test": test,
                "status": statuses[task["id"]],
            }
        )
    artifact("requirements", {"rows": rows, "human_research_performed": False})
    artifact(
        "performance",
        {
            "measurement_scope": "CPU_LOCAL_DISPLAY_OPERATIONS_NOT_AML_REAL_TIME",
            "measurements_seconds": measurements,
            "environment": platform.platform() + "; Python " + platform.python_version(),
            "generated_at": timestamp,
            "sample_count": 1,
            "null_reason": "NOT_MEASURED_OR_DEPENDENCY_UNAVAILABLE; never zero latency",
            "parent_integration_latencies_reused": False,
        },
    )
    artifact(
        "usability",
        {
            "automated_workflow_tests": "PASSED"
            if ui_passed
            else "BLOCKED_MISSING_OPTIONAL_DEPENDENCIES",
            "view_model_tests": "PASSED" if checks_passed else "NOT_RECORDED",
            "real_human_usability_participants": 0,
            "human_usability_status": "NOT_ASSESSED",
            "protocol": "docs/phase20_usability_protocol.md",
        },
    )
    artifact(
        "evidence",
        {
            "config_fingerprint": config["fingerprint"],
            "phase19_parent": config["phase19_manifest"],
            "task_statuses": statuses,
            "implementation_bindings": {p: file_sha256(ROOT / p) for p in files},
            "real_package_outcomes": outcomes,
            "fixture_cases": 3,
            "automated_ui_status": "PASSED"
            if ui_passed
            else "BLOCKED_MISSING_OPTIONAL_DEPENDENCIES",
            "unit_test_status": "PASSED" if checks_passed else "NOT_RECORDED",
            "scientific_ready": False,
            "engineering_ready": ui_passed,
            "missing_dependencies": missing,
            "decision": "DASHBOARD-PATH-1 — PROVISIONAL_INVESTIGATOR_DASHBOARD_READY"
            if ui_passed
            else "NO_READY_PATH_ASSIGNED_RUNTIME_DEPENDENCY_BLOCKED",
            "scientific_blockers": [
                "Phase16 human judgments pending",
                "No canonical retriever",
                "Zero real Phase17 reports",
                "No real Phase18 quality evaluation",
                "Human usability not assessed",
            ],
        },
    )
    firewall = {
        "schema_version": "1.0.0",
        "scope": "PHASE20_DASHBOARD_RUNTIME_AND_TESTS",
        "prohibited_actions": {
            k: False
            for k in (
                "phase16_human_labels_accessed",
                "phase16_qrels_accessed",
                "predictive_training",
                "predictive_inference",
                "SHAP_recomputation",
                "calibration_refit",
                "retrieval_inference",
                "LLM_generation",
                "external_network_calls",
                "raw_dataset_fallback",
                "ground_truth_labels_displayed",
                "feedback_used_as_ground_truth",
                "Phase21_tasks_executed",
            )
        },
        "evidence": "tests/test_phase20.py; literal display, constrained loader and no network/model clients",
        "ui_rendering_verified": ui_passed,
    }
    (ROOT / "evaluation_registry/phase20_firewall.yaml").write_text(
        yaml.safe_dump(firewall, sort_keys=False), encoding="utf-8"
    )
    claims = [
        "Frozen package content is projected without recomputing scientific evidence",
        "Display types separate saved risk, governance, explanation and source provenance",
        "Unavailable content stays explicit and never becomes a replacement score",
        "Evidence retains source metadata and candidate historical status",
        "Append-only workflow feedback and redacted export preserve scientific packages",
        "Automated view-model contracts are reproducible; actual UI testing is separately gated",
    ]
    (ROOT / "evaluation_registry/research_claims_phase20.yaml").write_text(
        yaml.safe_dump(
            {
                "schema_version": "1.0.0",
                "scope": "ENGINEERING_ONLY",
                "claims": [
                    {
                        "id": f"C20-{i + 1}",
                        "claim": v,
                        "status": "SUPPORTED_IMPLEMENTATION"
                        if checks_passed
                        else "PENDING_VERIFICATION",
                        "evidence": "tests/test_phase20.py",
                    }
                    for i, v in enumerate(claims)
                ],
                "excluded_claims": [
                    "investigator effectiveness",
                    "human usability",
                    "production readiness",
                    "regulatory compliance",
                    "real-world crime detection",
                ],
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    (ROOT / "evaluation_registry/phase20_hypotheses.yaml").write_text(
        yaml.safe_dump(
            {
                "schema_version": "1.0.0",
                "hypotheses": [
                    {
                        "id": f"H20.{i + 1}",
                        "statement": v,
                        "status": "SUPPORTED_IMPLEMENTATION"
                        if i < 4 and checks_passed
                        else "NOT_ASSESSED_HUMAN"
                        if i == 4
                        else "SUPPORTED_IMPLEMENTATION"
                        if ui_passed
                        else "BLOCKED",
                    }
                    for i, v in enumerate(claims)
                ],
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    ledger_path = ROOT / "planning/master_work_breakdown.yaml"
    ledger = ledger_path.read_text(encoding="utf-8")
    for task_id, status in statuses.items():
        pattern = rf"(?ms)^- id: {task_id}\n.*?(?=^- id: |\Z)"
        match = re.search(pattern, ledger)
        assert match, task_id
        block = match.group()
        block = re.sub(r"(?m)^  status: .*", f"  status: {status}", block)
        block = re.sub(
            r"(?m)^  artifacts: \[\]",
            "  artifacts:\n  - evaluation_registry/phase20_evidence.json\n  - evaluation_registry/phase20_requirements.json\n  - docs/phase_20_report.md",
            block,
        )
        ledger = ledger[: match.start()] + block + ledger[match.end() :]
    ledger_path.write_text(ledger, encoding="utf-8", newline="\n")
    counts = Counter(t["status"].lower() for t in yaml.safe_load(ledger)["tasks"])
    # Record this profiling run under the repository's experiment-result contract.
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    peak = None
    try:
        import psutil

        memory = psutil.Process().memory_info()
        peak = getattr(memory, "peak_wset", memory.rss)
    except ImportError:
        pass
    run = {
        "schema_version": "1.0.0",
        "experiment_id": "phase20-display-profile-" + datetime.now(UTC).strftime("%Y%m%dT%H%M%S%f"),
        "hypothesis": "CPU display projection preserves saved evidence",
        "changed_variable": "Dashboard display implementation",
        "expected_observation": "Deterministic capability-aware projection",
        "stopping_rule": "One local measurement per operation; no scientific experiment",
        "git_commit": commit,
        "configuration_checksum": config["fingerprint"],
        "dataset_checksum": config["phase19_manifest_sha256"],
        "split_identifier": "NOT_APPLICABLE_READ_ONLY_SAVED_PACKAGES",
        "feature_manifest_identifier": "NOT_APPLICABLE_NO_FEATURE_COMPUTATION",
        "seed": 0,
        "model": "NONE_EXECUTED",
        "loss": "NOT_APPLICABLE",
        "imbalance_strategy": "NOT_APPLICABLE",
        "calibration_method": "NONE_REFIT",
        "hardware": platform.machine() + " CPU only",
        "software_environment": platform.platform() + " Python " + platform.python_version(),
        "start_time": timestamp,
        "elapsed_time": time.perf_counter() - started,
        "peak_ram": peak,
        "peak_vram": 0,
        "checkpoint_path": "NOT_CREATED",
        "predictions_path": "NOT_CREATED",
        "explanations_path": "NOT_CREATED",
        "retrieval_outputs_path": "NOT_CREATED",
        "metrics": {
            "dashboard_operation_seconds": measurements,
            "resource_peak_scope": "PROCESS_LIFETIME_BYTES",
            "artifact": "evaluation_registry/phase20_performance.json",
        },
        "failure_status": "SUCCEEDED",
    }
    validate_record(run, "experiment_result")
    write("evaluation_registry/phase20_profile_run.json", run)
    print(
        json.dumps(
            {
                "packages": len(views),
                "normalized_ledger": dict(counts),
                "ui_passed": ui_passed,
                "missing_dependencies": missing,
            }
        )
    )


if __name__ == "__main__":
    main()
