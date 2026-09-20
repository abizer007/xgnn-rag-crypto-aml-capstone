"""Separate reproducible dashboard engineering gates from unmet scientific readiness."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from typing import Any

import yaml

from cetra_aml.dashboard.fixtures import fixture_package
from cetra_aml.dashboard.loader import configuration, load_cases, source_metadata
from cetra_aml.dashboard.view_models import build_view
from cetra_aml.knowledge.provenance import file_sha256, require
from cetra_aml.schema_validation import validate_record

BLOCKERS = (
    "Phase16 human retrieval evaluation incomplete",
    "canonical retriever not selected",
    "real Phase17 reports absent",
    "real Phase18 report evaluation absent",
    "human dashboard usability study absent",
)


def validate(
    root: Path, *, real_local: bool = False, engineering: bool = False, scientific: bool = False
) -> dict[str, Any]:
    """Check bound implementation and actual receipts; missing dependencies cannot pass readiness."""
    config = configuration(root)
    for name in (
        "phase20_requirements",
        "phase20_evidence",
        "phase20_usability",
        "phase20_performance",
    ):
        value = json.loads((root / f"evaluation_registry/{name}.json").read_text(encoding="utf-8"))
        validate_record(value, "phase20_dashboard_artifact")
    evidence = json.loads(
        (root / "evaluation_registry/phase20_evidence.json").read_text(encoding="utf-8")
    )["payload"]
    require(evidence["config_fingerprint"] == config["fingerprint"], "STALE_DASHBOARD_EVIDENCE")
    for path, digest in evidence["implementation_bindings"].items():
        require(file_sha256(root / path) == digest, "DASHBOARD_IMPLEMENTATION_CHANGED:" + path)
    ledger = yaml.safe_load(
        (root / "planning/master_work_breakdown.yaml").read_text(encoding="utf-8")
    )
    baseline = json.loads(
        (root / "evaluation_registry/phase20_ledger_baseline.json").read_text(encoding="utf-8")
    )
    for before, after in zip(baseline["tasks"], ledger["tasks"], strict=True):
        if not 138 <= before["canonical_number"] <= 150:
            require(before == after, "OUT_OF_SCOPE_LEDGER_MUTATION")
        else:
            require(
                after["status"] == evidence["task_statuses"][after["id"]],
                "LEDGER_EVIDENCE_MISMATCH",
            )
    firewall = yaml.safe_load(
        (root / "evaluation_registry/phase20_firewall.yaml").read_text(encoding="utf-8")
    )
    validate_record(firewall, "phase20_firewall")
    if "runtime_closure" in firewall:
        environment = json.loads(
            (root / "evaluation_registry/phase20_dashboard_environment.json").read_text(
                encoding="utf-8"
            )
        )
        validate_record(environment, "phase20_environment")
        require(
            environment["scientific_packages_before"] == environment["scientific_packages_after"],
            "SCIENTIFIC_ENVIRONMENT_CHANGED",
        )
    require(
        all(value is False for value in firewall["prohibited_actions"].values()),
        "DASHBOARD_FIREWALL",
    )
    for dataset in ("ethereum", "elliptic2", "amlsim"):
        build_view(fixture_package(dataset))
    real_count = None
    if real_local or engineering:
        sources = source_metadata(root)
        loaded = load_cases(root)
        for package in loaded.packages:
            build_view(json.loads(package), sources)
        real_count = len(loaded.packages)
    missing = [name for name in ("streamlit", "plotly") if importlib.util.find_spec(name) is None]
    if scientific:
        raise ValueError("SCIENTIFIC_DASHBOARD_VALIDATION_PENDING: " + "; ".join(BLOCKERS))
    if engineering:
        require(not missing, "DASHBOARD_DEPENDENCIES_UNAVAILABLE:" + ",".join(missing))
        require(evidence["automated_ui_status"] == "PASSED", "UI_WORKFLOW_NOT_VALIDATED")
        receipt = json.loads(
            (root / "evaluation_registry/phase20_verification.json").read_text(encoding="utf-8")
        )
        require(
            any(
                "test_phase20_app.py" in " ".join(item["command"])
                and item["exit_code"] == 0
                and "skipped" not in item["output"]
                for item in receipt["checks"]
            ),
            "NO_SUCCESSFUL_UI_TEST_RECEIPT",
        )
    return {
        "status": "VALIDATED",
        "scope": "ENGINEERING_ARTIFACTS_ONLY",
        "fixture_views": 3,
        "real_package_count": real_count,
        "missing_dependencies": missing,
        "scientific_ready": False,
    }
