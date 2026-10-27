"""Read-only verification of the committed Phase 25H assessment.

This module is intentionally outside the frozen Phase 25H dependency closure.  It
never restores a model or runs inference.  It verifies the committed byte streams,
binds them to the genuine authorization and freeze receipt, and recomputes all
scientific summaries from preserved predictions and authorized labels.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any, cast

import numpy as np
import numpy.typing as npt

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.local import project_root, sha256_file
from cetra_aml.evaluation.phase25h import (
    ASSESSMENT_CLASSIFICATION,
    AUTHORIZATION_ACKNOWLEDGMENT,
    AUTHORIZATION_SCOPE,
    NO_RETUNING_ACKNOWLEDGMENT,
    PROTOCOL_ID,
    SEEDS,
    validate_owner_authorization,
)
from cetra_aml.evaluation.phase25h_metrics import (
    aggregate_run_metrics,
    complete_metrics,
    paired_comparison,
    temporal_metrics,
    temporal_ranking_disposition,
)
from cetra_aml.schema_validation import validate_record

PROTOCOL_SHA256 = "1f6ae3a1f558cf1f7d7541c843baa5f171a721fa6ab6537cc7d4aa1cbbd0cfbc"
AUTHORIZATION_PATH = Path("evaluation_registry/phase25h/owner_authorization.json")
FREEZE_PATH = Path("evaluation_registry/phase25h/freeze_receipt.json")
ASSESSMENT_PATH = Path("artifacts/phase25h/assessment")
DEVELOPMENT_EVIDENCE_PATH = Path("evaluation_registry/phase25f/development_evidence.json")

EXPECTED_FAMILY_COUNTS = {
    "feature_mlp_none": 5,
    "gcn_no_edge": 5,
    "gcn_real": 5,
    "gcn_shuffled": 5,
    "graphsage_no_edge": 5,
    "graphsage_real": 5,
    "histogram_gradient_boosting_none": 1,
}
COMPARISONS = (
    ("H1_GCN_REAL_VS_NO_EDGE", "gcn_real", "gcn_no_edge"),
    ("H2_GCN_REAL_VS_SHUFFLED", "gcn_real", "gcn_shuffled"),
    ("H3_GRAPHSAGE_REAL_VS_NO_EDGE", "graphsage_real", "graphsage_no_edge"),
    ("SUPPORT_GRAPHSAGE_REAL_VS_FEATURE_MLP", "graphsage_real", "feature_mlp_none"),
)


def _read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TypeError(f"expected JSON object: {path}")
    return cast(dict[str, Any], value)


def _check_file_entry(root: Path, entry: Mapping[str, Any]) -> None:
    path = root / str(entry["path"])
    if not path.is_file():
        raise FileNotFoundError(path)
    if path.stat().st_size != int(entry["bytes"]):
        raise ValueError(f"byte-size drift: {entry['path']}")
    if sha256_file(path) != str(entry["sha256"]):
        raise ValueError(f"SHA-256 drift: {entry['path']}")


def _assert_close(actual: Any, expected: Any, location: str) -> None:
    """Recursively compare scientific records with strict numeric tolerance."""
    if isinstance(actual, Mapping) and isinstance(expected, Mapping):
        if set(actual) != set(expected):
            raise ValueError(f"mapping keys differ at {location}")
        for key in actual:
            _assert_close(actual[key], expected[key], f"{location}/{key}")
        return
    if isinstance(actual, list) and isinstance(expected, list):
        if len(actual) != len(expected):
            raise ValueError(f"sequence length differs at {location}")
        for index, (left, right) in enumerate(zip(actual, expected, strict=True)):
            _assert_close(left, right, f"{location}/{index}")
        return
    if isinstance(actual, (int, float)) and isinstance(expected, (int, float)):
        if isinstance(actual, bool) or isinstance(expected, bool):
            if actual != expected:
                raise ValueError(f"value differs at {location}: {actual!r} != {expected!r}")
            return
        if not math.isclose(float(actual), float(expected), rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError(f"numeric value differs at {location}: {actual!r} != {expected!r}")
        return
    if actual != expected:
        raise ValueError(f"value differs at {location}: {actual!r} != {expected!r}")


def _expected_assessment_id(entry: Mapping[str, Any]) -> str:
    seed = entry["seed"] if entry["seed"] is not None else "deterministic"
    return f"phase25h-{entry['model_key']}-s{seed}"


def _inventory_by_assessment_id(freeze: Mapping[str, Any]) -> dict[str, Mapping[str, Any]]:
    inventory = cast(Sequence[Mapping[str, Any]], freeze["selected_models"])
    by_id = {_expected_assessment_id(entry): entry for entry in inventory}
    if len(by_id) != 31:
        raise ValueError("frozen model inventory does not resolve to 31 unique assessment IDs")
    counts: dict[str, int] = {}
    for entry in inventory:
        key = str(entry["model_key"])
        counts[key] = counts.get(key, 0) + 1
    if counts != EXPECTED_FAMILY_COUNTS:
        raise ValueError(f"unexpected frozen model-family counts: {counts}")
    return by_id


def _load_prediction_arrays(path: Path) -> dict[str, npt.NDArray[Any]]:
    with np.load(path, allow_pickle=False) as archive:
        expected = {"global_row", "transaction_id", "time_step", "label", "probability"}
        if set(archive.files) != expected:
            raise ValueError(f"unexpected prediction arrays in {path}: {archive.files}")
        arrays = {name: np.asarray(archive[name]) for name in expected}
    shape = arrays["label"].shape
    if len(shape) != 1 or not shape[0]:
        raise ValueError(f"prediction population must be a non-empty vector: {path}")
    if any(array.shape != shape for array in arrays.values()):
        raise ValueError(f"prediction arrays are not aligned: {path}")
    if not np.isfinite(arrays["probability"]).all():
        raise ValueError(f"prediction probabilities are not finite: {path}")
    if np.any((arrays["probability"] < 0.0) | (arrays["probability"] > 1.0)):
        raise ValueError(f"prediction probabilities leave [0, 1]: {path}")
    if np.any(~np.isin(arrays["label"], [0, 1])):
        raise ValueError(f"prediction archive contains unknown labels: {path}")
    return arrays


def _development_values(root: Path) -> dict[str, dict[str, float | None]]:
    development = _read_json(root / DEVELOPMENT_EVIDENCE_PATH)
    result: dict[str, dict[str, float | None]] = {}
    for raw in cast(Sequence[Mapping[str, Any]], development["aggregates"]):
        key = str(raw["model_key"])
        result[key] = {
            "average_precision_mean": float(raw["validation_average_precision_mean"]),
            "average_precision_sample_standard_deviation": (
                None
                if raw["validation_average_precision_sample_sd"] is None
                else float(raw["validation_average_precision_sample_sd"])
            ),
        }
    return result


def _append_check(
    checks: list[dict[str, Any]], check_id: str, detail: str, *, status: str = "PASS"
) -> None:
    checks.append({"check_id": check_id, "status": status, "detail": detail})


def verify_committed_assessment(root: Path | None = None) -> dict[str, Any]:
    """Verify committed evidence and recompute metrics without model inference.

    The function is read-only.  Any unsupported calculation is represented as
    ``UNVERIFIED`` with a reason; evidence drift raises instead of being softened.
    """
    base = project_root() if root is None else root
    checks: list[dict[str, Any]] = []

    protocol_path = base / "configs/models/phase25h/final_evaluation_protocol.yaml"
    if sha256_file(protocol_path) != PROTOCOL_SHA256:
        raise ValueError("frozen Phase 25H protocol SHA-256 mismatch")
    freeze = _read_json(base / FREEZE_PATH)
    validate_record(freeze, "phase25h_freeze_receipt")
    protocol_entry = cast(Mapping[str, Any], freeze["protocol"])
    _check_file_entry(base, protocol_entry)
    if protocol_entry["sha256"] != PROTOCOL_SHA256 or freeze["protocol_id"] != PROTOCOL_ID:
        raise ValueError("freeze receipt is not bound to the authorized protocol")
    dependencies = cast(
        Sequence[Mapping[str, Any]], cast(Mapping[str, Any], freeze["source_state"])["dependencies"]
    )
    for entry in dependencies:
        _check_file_entry(base, entry)
    if len(dependencies) != 47:
        raise ValueError(f"expected 47 frozen dependencies, found {len(dependencies)}")
    closure_sha = stable_sha256(cast(Any, list(dependencies)))
    if closure_sha != cast(Mapping[str, Any], freeze["source_state"])["dependency_closure_sha256"]:
        raise ValueError("frozen dependency-closure fingerprint mismatch")
    _append_check(
        checks,
        "P25H-POST-001",
        "Protocol and all 47 frozen dependency byte streams match the freeze receipt.",
    )

    authorization_path = base / AUTHORIZATION_PATH
    authorization = validate_owner_authorization(authorization_path, base)
    validate_record(authorization, "phase25h_authorization")
    if authorization["authorized_by_project_owner"] is not True:
        raise PermissionError("owner authorization flag is not true")
    if authorization["historical_test_exposure_acknowledgment"] != AUTHORIZATION_ACKNOWLEDGMENT:
        raise PermissionError("historical-exposure acknowledgment mismatch")
    if authorization["assessment_scope"] != AUTHORIZATION_SCOPE:
        raise PermissionError("authorization scope mismatch")
    if authorization["no_retuning_acknowledgment"] != NO_RETUNING_ACKNOWLEDGMENT:
        raise PermissionError("no-retuning acknowledgment mismatch")
    authorized_at = datetime.fromisoformat(
        str(authorization["authorized_at"]).replace("Z", "+00:00")
    )
    if authorized_at.tzinfo is None or authorized_at.utcoffset() is None:
        raise PermissionError("authorization timestamp is not timezone-aware")
    authorization_sha = sha256_file(authorization_path)
    _append_check(
        checks,
        "P25H-POST-002",
        "Owner authorization is schema-valid, timezone-aware, scope-bound, and protocol-bound.",
    )

    final = base / ASSESSMENT_PATH / "final"
    manifest = _read_json(final / "execution_manifest.json")
    validate_record(manifest, "phase25h_execution_manifest")
    required_manifest = {
        "protocol_id": PROTOCOL_ID,
        "protocol_sha256": PROTOCOL_SHA256,
        "status": "COMMITTED",
        "authorization_receipt_sha256": authorization_sha,
        "recovery_count": 0,
        "synthetic": False,
        "test_partition_accessed": True,
    }
    for key, expected in required_manifest.items():
        if manifest.get(key) != expected:
            raise ValueError(f"execution manifest field mismatch: {key}")
    completed_manifest = {
        str(entry["experiment_id"]): entry
        for entry in cast(Sequence[Mapping[str, Any]], manifest["completed_runs"])
    }
    if len(completed_manifest) != 31:
        raise ValueError("execution manifest does not contain 31 unique completed runs")
    _append_check(
        checks,
        "P25H-POST-003",
        "Execution manifest is COMMITTED with 31/31 runs, no recovery, genuine data, and authorized test access.",
    )

    inventory = _inventory_by_assessment_id(freeze)
    if set(inventory) != set(completed_manifest):
        raise ValueError("committed run identities differ from the frozen selected-model inventory")
    records: list[dict[str, Any]] = []
    reference_arrays: dict[str, npt.NDArray[Any]] | None = None
    run_verifications: list[dict[str, Any]] = []
    feature_fingerprints: set[str] = set()
    source_state = cast(Mapping[str, Any], freeze["source_state"])
    frozen_inputs = cast(Mapping[str, Any], freeze["frozen_inputs"])
    frozen_dataset = cast(Mapping[str, Any], frozen_inputs["dataset"])
    frozen_split = cast(Mapping[str, Any], frozen_inputs["split"])
    prepared_artifact = cast(Mapping[str, Any], frozen_dataset["prepared_artifact"])
    run_root = base / ASSESSMENT_PATH / "runs"
    for experiment_id in sorted(inventory):
        expected_model = inventory[experiment_id]
        directory = run_root / experiment_id
        record_path = directory / "record.json"
        prediction_path = directory / "predictions.npz"
        completion_path = directory / "completion.json"
        manifest_entry = completed_manifest[experiment_id]
        for field, path in (
            ("record_sha256", record_path),
            ("predictions_sha256", prediction_path),
            ("completion_sha256", completion_path),
        ):
            if sha256_file(path) != manifest_entry[field]:
                raise ValueError(f"manifest {field} mismatch: {experiment_id}")
        completion = _read_json(completion_path)
        if completion.get("status") != "COMMITTED":
            raise ValueError(f"completion marker is not committed: {experiment_id}")
        if completion.get("experiment_id") != experiment_id:
            raise ValueError(f"completion identity mismatch: {experiment_id}")
        if completion.get("protocol_sha256") != PROTOCOL_SHA256:
            raise ValueError(f"completion protocol mismatch: {experiment_id}")
        if completion.get("record_sha256") != manifest_entry["record_sha256"]:
            raise ValueError(f"completion record hash mismatch: {experiment_id}")
        if completion.get("predictions_sha256") != manifest_entry["predictions_sha256"]:
            raise ValueError(f"completion prediction hash mismatch: {experiment_id}")

        record = _read_json(record_path)
        validate_record(record, "phase25h_assessment_run")
        if record["assessment_classification"] != ASSESSMENT_CLASSIFICATION:
            raise ValueError(f"assessment classification mismatch: {experiment_id}")
        identity_fields = ("model_key", "architecture", "topology", "seed", "checkpoint")
        for field in identity_fields:
            if record[field] != expected_model[field]:
                raise ValueError(f"frozen model identity mismatch for {experiment_id}: {field}")
        if not math.isclose(
            float(record["threshold"]), float(expected_model["threshold"]), rel_tol=0.0, abs_tol=0.0
        ):
            raise ValueError(f"frozen threshold mismatch: {experiment_id}")
        if record["protocol_id"] != PROTOCOL_ID or record["protocol_sha256"] != PROTOCOL_SHA256:
            raise ValueError(f"run protocol binding mismatch: {experiment_id}")
        run_authorization = cast(Mapping[str, Any], record["authorization"])
        if run_authorization["receipt_sha256"] != authorization_sha:
            raise ValueError(f"run authorization binding mismatch: {experiment_id}")
        if run_authorization["authorized_at"] != authorization["authorized_at"]:
            raise ValueError(f"run authorization timestamp mismatch: {experiment_id}")
        if (
            run_authorization["project_owner_identifier"]
            != authorization["project_owner_identifier"]
        ):
            raise ValueError(f"run owner identity mismatch: {experiment_id}")
        if record["status"] != "SUCCEEDED" or record["failure_state"] is not None:
            raise ValueError(f"run success/failure state mismatch: {experiment_id}")
        if record["synthetic"] is not False or record["test_partition_accessed"] is not True:
            raise ValueError(f"run assessment-access classification mismatch: {experiment_id}")
        if record["score_kind"] != "positive_class_probability":
            raise ValueError(f"run score-kind mismatch: {experiment_id}")
        run_dataset = cast(Mapping[str, Any], record["dataset"])
        if run_dataset["prepared_artifact_sha256"] != prepared_artifact["sha256"]:
            raise ValueError(f"prepared-dataset provenance mismatch: {experiment_id}")
        feature_fingerprints.add(str(run_dataset["feature_view_fingerprint"]))
        run_split = cast(Mapping[str, Any], record["split"])
        if run_split["split_fingerprint"] != frozen_split["fingerprint"]:
            raise ValueError(f"split provenance mismatch: {experiment_id}")
        if run_split["evaluation_time_steps"] != [42, 49]:
            raise ValueError(f"evaluation-step provenance mismatch: {experiment_id}")
        provenance = cast(Mapping[str, Any], record["provenance"])
        if provenance["dependency_closure_sha256"] != source_state["dependency_closure_sha256"]:
            raise ValueError(f"dependency provenance mismatch: {experiment_id}")
        if provenance["source_revision"] != source_state["git_revision"]:
            raise ValueError(f"source-revision provenance mismatch: {experiment_id}")
        prediction_entry = cast(
            Mapping[str, Any], cast(Mapping[str, Any], record["artifacts"])["predictions"]
        )
        _check_file_entry(base, prediction_entry)
        arrays = _load_prediction_arrays(prediction_path)
        if reference_arrays is None:
            reference_arrays = arrays
        else:
            for name in ("global_row", "transaction_id", "time_step", "label"):
                if not np.array_equal(reference_arrays[name], arrays[name]):
                    raise ValueError(f"prediction alignment mismatch for {experiment_id}: {name}")
        if not np.array_equal(arrays["global_row"], np.sort(arrays["global_row"], kind="stable")):
            raise ValueError(f"prediction rows are not in stable global-row order: {experiment_id}")
        transaction_sha = hashlib.sha256(
            np.ascontiguousarray(arrays["transaction_id"]).tobytes()
        ).hexdigest()
        if (
            transaction_sha
            != cast(Mapping[str, Any], record["population"])["transaction_identity_sha256"]
        ):
            raise ValueError(f"transaction identity digest mismatch: {experiment_id}")
        threshold = float(record["threshold"])
        recomputed = complete_metrics(arrays["label"], arrays["probability"], threshold=threshold)
        _assert_close(record["metrics"], recomputed, f"{experiment_id}/metrics")
        recomputed_temporal = temporal_metrics(
            arrays["label"], arrays["probability"], arrays["time_step"], threshold=threshold
        )
        _assert_close(
            record["temporal_metrics"], recomputed_temporal, f"{experiment_id}/temporal_metrics"
        )
        records.append(record)
        run_verifications.append(
            {
                "experiment_id": experiment_id,
                "model_key": record["model_key"],
                "seed": record["seed"],
                "threshold": threshold,
                "prediction_sha256": manifest_entry["predictions_sha256"],
                "record_sha256": manifest_entry["record_sha256"],
                "completion_sha256": manifest_entry["completion_sha256"],
                "status": "PASS",
            }
        )
    if reference_arrays is None:
        raise ValueError("no committed prediction arrays were found")
    if len(feature_fingerprints) != 1:
        raise ValueError(
            f"committed runs disagree on feature-view fingerprint: {feature_fingerprints}"
        )
    _append_check(
        checks,
        "P25H-POST-004",
        "All 31 model identities, thresholds, prediction hashes, completion receipts, schemas, and per-run metrics verify.",
    )

    split_entry = cast(Mapping[str, Any], cast(Mapping[str, Any], freeze["frozen_inputs"])["split"])
    split_indices_entry = cast(Mapping[str, Any], split_entry["indices"])
    prepared_entry = cast(
        Mapping[str, Any],
        cast(Mapping[str, Any], cast(Mapping[str, Any], freeze["frozen_inputs"])["dataset"])[
            "prepared_artifact"
        ],
    )
    with np.load(base / str(split_indices_entry["path"]), allow_pickle=False) as split_archive:
        registered_rows = np.asarray(split_archive["test"], dtype=np.int64)
    with np.load(base / str(prepared_entry["path"]), allow_pickle=False) as prepared:
        registered_ids = np.asarray(prepared["transaction_ids"])[registered_rows]
        registered_times = np.asarray(prepared["time_step"])[registered_rows]
        registered_labels = np.asarray(prepared["label"])[registered_rows]
        registered_known = np.asarray(prepared["label_known"])[registered_rows]
    if not np.all(registered_known):
        raise ValueError("immutable assessment split includes unknown labels")
    for name, expected in (
        ("global_row", registered_rows),
        ("transaction_id", registered_ids),
        ("time_step", registered_times),
        ("label", registered_labels),
    ):
        if not np.array_equal(reference_arrays[name], expected):
            raise ValueError(f"preserved predictions disagree with authorized assessment {name}")
    unique_steps = [int(value) for value in np.unique(reference_arrays["time_step"])]
    if unique_steps != list(range(42, 50)):
        raise ValueError(f"unexpected temporal groups: {unique_steps}")
    if len(registered_rows) != 8841 or int(registered_labels.sum()) != 408:
        raise ValueError("authorized assessment population totals mismatch")
    step_population = []
    for step in unique_steps:
        mask = reference_arrays["time_step"] == step
        rows = int(mask.sum())
        positives = int(reference_arrays["label"][mask].sum())
        step_population.append(
            {
                "native_time_step": step,
                "evaluated_rows": rows,
                "positive_count": positives,
                "positive_prevalence": float(positives / rows),
            }
        )
    _append_check(
        checks,
        "P25H-POST-005",
        "All predictions align to the immutable authorized split: 8,841 rows, 408 positives, native steps 42-49.",
    )

    for raw in cast(Mapping[str, Mapping[str, Any]], manifest["aggregate_outputs"]).values():
        _check_file_entry(base, raw)
    summary = _read_json(final / "summary.json")
    paired = _read_json(final / "paired_comparisons.json")
    temporal = _read_json(final / "temporal_metrics.json")
    validate_record(summary, "phase25h_summary")
    validate_record(paired, "phase25h_paired_comparisons")
    validate_record(temporal, "phase25h_temporal_metrics")
    expected_aggregates = aggregate_run_metrics(records)
    _assert_close(summary["aggregates"], expected_aggregates, "summary/aggregates")
    expected_comparisons = [
        paired_comparison(
            records,
            comparison_id=comparison_id,
            left_model_key=left,
            right_model_key=right,
        )
        for comparison_id, left, right in COMPARISONS
    ]
    _assert_close(
        cast(Sequence[Any], paired["comparisons"]),
        expected_comparisons,
        "paired_comparisons/comparisons",
    )
    temporal_runs = {
        str(record["experiment_id"]): {
            "experiment_id": record["experiment_id"],
            "model_key": record["model_key"],
            "seed": record["seed"],
            "threshold": record["threshold"],
            "steps": record["temporal_metrics"],
        }
        for record in records
    }
    committed_temporal_runs = {
        str(run["experiment_id"]): run
        for run in cast(Sequence[Mapping[str, Any]], temporal["runs"])
    }
    _assert_close(committed_temporal_runs, temporal_runs, "temporal_metrics/runs")
    h4 = temporal_ranking_disposition(records)
    _assert_close(
        cast(Mapping[str, Any], cast(Mapping[str, Any], summary["hypotheses"])["H4"])["evidence"],
        h4,
        "summary/hypotheses/H4/evidence",
    )
    _append_check(
        checks,
        "P25H-POST-006",
        "All aggregate checksums, family summaries, temporal records, rankings, and paired comparisons reproduce.",
    )

    family_steps: dict[str, dict[str, float]] = {}
    for model_key in sorted(EXPECTED_FAMILY_COUNTS):
        family_records = [record for record in records if record["model_key"] == model_key]
        family_steps[model_key] = {}
        for step in unique_steps:
            values = [
                float(row["average_precision"])
                for record in family_records
                for row in cast(Sequence[Mapping[str, Any]], record["temporal_metrics"])
                if int(row["native_time_step"]) == step and row["average_precision"] is not None
            ]
            family_steps[model_key][str(step)] = float(np.mean(values))

    hgb = [
        record for record in records if record["model_key"] == "histogram_gradient_boosting_none"
    ]
    if len(hgb) != 1 or hgb[0]["seed"] is not None or hgb[0]["threshold"] != 0.5:
        raise ValueError("deterministic HGB identity or fixed threshold drift")
    for family, count in EXPECTED_FAMILY_COUNTS.items():
        seeds = sorted(
            int(record["seed"])
            for record in records
            if record["model_key"] == family and record["seed"] is not None
        )
        if count == 5 and seeds != list(SEEDS):
            raise ValueError(f"five-seed coverage mismatch: {family}")
    _append_check(
        checks,
        "P25H-POST-007",
        "Six neural families contain all five registered seeds; the HGB result is the one deterministic fixed-threshold run.",
    )

    development = _development_values(base)
    development_to_assessment: dict[str, Any] = {}
    for model_key, assessment in cast(
        Mapping[str, Mapping[str, Any]], summary["aggregates"]
    ).items():
        development_raw = development[model_key]["average_precision_mean"]
        if development_raw is None:
            raise ValueError(f"development average precision is undefined: {model_key}")
        development_value = float(development_raw)
        assessment_value = float(assessment["average_precision_mean"])
        development_to_assessment[model_key] = {
            "development_validation_average_precision": development_value,
            "assessment_average_precision": assessment_value,
            "assessment_minus_development": assessment_value - development_value,
        }
    _append_check(
        checks,
        "P25H-POST-008",
        "Development-to-assessment deltas are source-bound to the Phase 25F development record and verified Phase 25H aggregates.",
    )

    _append_check(
        checks,
        "P25H-POST-009",
        "Alert budgets, class prevalence, threshold reuse, temporal membership, and topology effects were recomputed from preserved predictions.",
    )
    _append_check(
        checks,
        "P25H-POST-010",
        "The historical scripts/validate_phase25h.py remains a non-assessment validator and is intentionally not used for lifecycle closure.",
    )

    record = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25H_POST_ASSESSMENT",
        "verification_mode": "READ_ONLY_PRESERVED_PREDICTION_RECOMPUTATION_NO_INFERENCE",
        "status": "PASS",
        "publication_readiness": "READY_WITH_MANDATORY_RETROSPECTIVE_QUALIFICATION",
        "assessment_classification": ASSESSMENT_CLASSIFICATION,
        "protocol_id": PROTOCOL_ID,
        "protocol_sha256": PROTOCOL_SHA256,
        "authorization": {
            "path": AUTHORIZATION_PATH.as_posix(),
            "sha256": authorization_sha,
            "authorized_at": authorization["authorized_at"],
            "project_owner_identifier": authorization["project_owner_identifier"],
            "scope": authorization["assessment_scope"],
            "status": "PASS",
        },
        "execution_manifest": {
            "path": (ASSESSMENT_PATH / "final/execution_manifest.json").as_posix(),
            "sha256": sha256_file(final / "execution_manifest.json"),
            "status": manifest["status"],
            "completed_run_count": len(completed_manifest),
            "recovery_count": manifest["recovery_count"],
            "synthetic": manifest["synthetic"],
            "test_partition_accessed": manifest["test_partition_accessed"],
            "staging_directories_ignored": manifest["staging_directories_ignored"],
        },
        "population": {
            "evaluated_rows": len(registered_rows),
            "positive_count": int(registered_labels.sum()),
            "positive_prevalence": float(registered_labels.mean()),
            "native_time_steps": unique_steps,
            "by_time_step": step_population,
        },
        "family_aggregates": expected_aggregates,
        "family_mean_average_precision_by_time_step": family_steps,
        "paired_comparisons": expected_comparisons,
        "temporal_ranking": h4,
        "development_to_assessment": development_to_assessment,
        "run_verifications": run_verifications,
        "checks": checks,
        "unverified": [],
        "limitations": [
            "One public transaction graph and one retrospective assessment period.",
            "Five seeds measure initialization variability, not dataset-level uncertainty.",
            "Historical test exposure prevents a pristine prospective-confirmation claim.",
            "No model inference, retraining, retuning, or checkpoint replacement was performed.",
            "Step-level AP is interpreted with step-specific prevalence and support; no causal claim is made for step 43.",
        ],
    }
    validate_record(record, "phase25h_post_assessment_verification")
    return record
