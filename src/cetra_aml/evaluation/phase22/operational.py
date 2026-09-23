"""Frozen governance comparisons and read-only dashboard package identity."""

from __future__ import annotations

import json
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from cetra_aml.evaluation.phase21.contracts import ROOT, binding, digest, read, write
from cetra_aml.evaluation.phase21.predictive import resources


def _receipt(
    p: dict[str, Any], value: dict[str, Any], started: float, timestamp: str, root: Path
) -> None:
    from .execution import receipt

    path = root / f"evaluation_registry/phase22_{value['task_id'].lower()}.json"
    row = {
        "run_id": "phase22-operation-" + value["task_id"].lower(),
        "model_id": value["task_id"],
        "configuration": {
            "protocol": p["fingerprint"],
            "operation": value["task_id"],
            "randomness": "none; experiment-schema seed 0 is an unused sentinel",
        },
        "seed": 0,
        "dataset_fingerprint": digest(value.get("bindings", value.get("before"))),
        "feature_fingerprint": "FROZEN_UPSTREAM_PACKAGE_OR_GOVERNANCE",
        "device": "cpu",
        "start_time": timestamp,
        "elapsed_seconds": time.perf_counter() - started,
        "resources": resources(),
        "checkpoint": binding(path, root),
        "prediction": binding(path, root),
        "metrics": {},
        "status": "VALID",
    }
    receipt({**p, "split": "FROZEN_UPSTREAM_MODEL_SPECIFIC_SPLITS_OR_CASE_SET"}, row, root)


def calibration(p: dict[str, Any], root: Path = ROOT) -> dict[str, Any]:
    """Reuse each Phase11 selected mapping and all frozen operational scenarios."""
    started, timestamp = time.perf_counter(), datetime.now(UTC).isoformat()
    names = ["calibration_results", "abstention", "alert_capacity", "artifact_audit"]
    paths = [
        root / f"evaluation_registry/phase11_{n}.{'yaml' if n == 'artifact_audit' else 'json'}"
        for n in names
    ]
    cal, abstain, capacity, audit = [read(path) for path in paths]
    rows = []
    for key, r in cal["models"].items():
        selected = r["selected"]
        raw, calibrated = r["test"]["identity"], r["test"][selected]
        model = next(x for x in audit["models"] if x["key"] == key)
        rows.append(
            {
                "model": key,
                "dataset": model["dataset"],
                "target_unit": model["target_unit"],
                "model_fingerprint": model["model_fingerprint"],
                "split_fingerprint": model["split_fingerprint"],
                "test_binding": model["test"],
                "selected_calibrator": selected,
                "raw_uncalibrated": raw,
                "calibrated_no_abstention": calibrated,
                "delta": {k: calibrated[k] - raw[k] for k in ("brier", "ece", "pr_auc", "roc_auc")},
                "calibrated_with_abstention": abstain["models"][key],
                "review_capacity": capacity["models"][key],
                "limitations": [
                    "historical Phase11 test assessment, no refit or retuning",
                    "isotonic ties may change AP; probability quality is distinct from ranking",
                    "abstained/deprioritized never means benign",
                ],
            }
        )
    value = {
        "schema_version": "1.0.0",
        "task_id": "P179",
        "protocol_fingerprint": p["fingerprint"],
        "status": "VALID",
        "provenance": "FROZEN_PHASE11_MATCHED_REPLAY",
        "results": rows,
        "bindings": [binding(path, root) for path in paths],
        "new_fits": 0,
        "statistics": "descriptive historical deltas; no new independence assumption",
    }
    write(root / "evaluation_registry/phase22_p179.json", value)
    _receipt(p, value, started, timestamp, root)
    return value


def systems(p: dict[str, Any], root: Path = ROOT) -> dict[str, Any]:
    """Measure package loading and view construction, requiring identical source bytes."""
    from cetra_aml.dashboard.loader import configuration, load_cases, source_metadata
    from cetra_aml.dashboard.view_models import build_view
    from cetra_aml.integration.package import validate_package

    operation_started, timestamp = time.perf_counter(), datetime.now(UTC).isoformat()
    config = configuration(root)
    manifest = read(root / config["phase19_manifest"])
    paths = [
        root / config["data_root"] / r["case_id"] / "package.json" for r in manifest["records"]
    ]
    before = [binding(path, root) for path in paths]
    started = time.perf_counter()
    packages = [read(path) for path in paths]
    for package in packages:
        validate_package(package)
    backend = time.perf_counter() - started
    started = time.perf_counter()
    loaded = load_cases(root)
    sources = source_metadata(root)
    for text in loaded.packages:
        build_view(json.loads(text), sources)
    view = time.perf_counter() - started
    after = [binding(path, root) for path in paths]
    if before != after or len(paths) != 18 or loaded.errors:
        raise ValueError("P185_PACKAGE_IDENTITY_FAILURE")
    value = {
        "schema_version": "1.0.0",
        "task_id": "P185",
        "protocol_fingerprint": p["fingerprint"],
        "status": "VALID",
        "package_count": len(paths),
        "before": before,
        "after": after,
        "package_identity": True,
        "backend_loading_seconds": backend,
        "dashboard_loading_and_view_seconds": view,
        "overhead_seconds": view - backend,
        "resources": resources(),
        "model_calls": 0,
        "retrieval_calls": 0,
        "scope": "single-sample package access versus view-model construction in scientific environment",
        "browser_render_seconds": None,
        "startup_seconds": None,
        "limitations": [
            "saved provisional packages; no new complete end-to-end inference",
            "Streamlit server/browser startup not remeasured; Phase20 historical startup retained separately",
            "process-lifetime memory, not incremental dashboard RAM",
            "human usability unassessed; real reports remain absent",
        ],
    }
    write(root / "evaluation_registry/phase22_p185.json", value)
    _receipt(p, value, operation_started, timestamp, root)
    return value
