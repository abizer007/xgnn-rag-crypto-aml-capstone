"""Reconcile frozen development and assessment predictions without model execution."""

from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path
from typing import Any

import jsonschema
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "paper/springer_final"


def read_json(path: Path) -> dict[str, Any]:
    """Read a structured source record."""
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    """Hash the exact local byte stream."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source(path: Path) -> dict[str, str]:
    """Describe an existing repository source by relative path and checksum."""
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": sha256(path)}


def average_precision(labels: Any, scores: Any) -> float:
    """Compute noninterpolated AP at distinct score thresholds, including ties."""
    y = np.asarray(labels, dtype=np.int64)
    p = np.asarray(scores, dtype=np.float64)
    if y.ndim != 1 or y.shape != p.shape or not len(y):
        raise ValueError("incompatible vectors")
    if not np.isin(y, [0, 1]).all() or not np.isfinite(p).all():
        raise ValueError("unknown labels or nonfinite scores")
    positives = int(y.sum())
    if positives == 0:
        raise ValueError("AP undefined without positives")
    order = np.argsort(-p, kind="stable")
    ordered_y, ordered_p = y[order], p[order]
    ends = np.r_[np.flatnonzero(np.diff(ordered_p)), len(y) - 1]
    tp = np.cumsum(ordered_y)[ends]
    recall = tp / positives
    precision = tp / (ends + 1)
    return float(np.sum(np.diff(np.r_[0.0, recall]) * precision))


def verify_predictions(path: Path, expected_hash: str, expected_ap: float) -> dict[str, Any]:
    """Verify stored arrays and independently recompute their AP."""
    if sha256(path) != expected_hash:
        raise ValueError(f"prediction checksum mismatch: {path}")
    with np.load(path, allow_pickle=False) as arrays:
        y, p = arrays["label"], arrays["probability"]
        actual = average_precision(y, p)
        if abs(actual - expected_ap) > 1e-12:
            raise ValueError(f"AP mismatch: {path}: {actual} != {expected_ap}")
        return {
            "source": source(path),
            "recomputed_ap": actual,
            "rows": len(y),
            "positives": int(y.sum()),
            "status": "PASS",
        }


def main() -> None:
    """Create source-bound reconciliation and historical-manuscript audit artifacts."""
    freeze_path = ROOT / "evaluation_registry/phase25h/freeze_receipt.json"
    freeze = read_json(freeze_path)
    hgb_path = ROOT / "evaluation_registry/phase25h/hgb_validation_reproduction.json"
    hgb = read_json(hgb_path)
    records: list[dict[str, Any]] = []
    for entry in freeze["selected_models"]:
        key, seed = entry["model_key"], entry["seed"]
        checkpoint = ROOT / entry["checkpoint"]["path"]
        if sha256(checkpoint) != entry["checkpoint"]["sha256"]:
            raise ValueError(f"checkpoint byte drift: {checkpoint}")
        source_record_path = ROOT / entry["source_record"]["path"]
        if sha256(source_record_path) != entry["source_record"]["sha256"]:
            raise ValueError(f"frozen source drift: {source_record_path}")
        if key == "histogram_gradient_boosting_none":
            dev, dev_path = hgb, hgb_path
            dev_ap = float(dev["average_precision"])
            dev_prediction = dev["validation_predictions"]
            generation = "MDA_B_FROZEN_HGB_WITH_PHASE25H_VALIDATION_REPRODUCTION"
            training = None
        else:
            dev, dev_path = read_json(source_record_path), source_record_path
            dev_ap = float(dev["metrics"]["validation"]["average_precision"])
            dev_prediction = dev["artifacts"]["validation_predictions"]
            generation = (
                "PHASE25H_CORRECTED_STRICT_GCN"
                if key.startswith("gcn_")
                else "PHASE25C_STRICT_TENSOR_SCOPE"
            )
            training = dev["training"]
        assessment_id = f"phase25h-{key}-s{seed if seed is not None else 'deterministic'}"
        assessment_path = ROOT / f"artifacts/phase25h/assessment/runs/{assessment_id}/record.json"
        assessment = read_json(assessment_path)
        if assessment["checkpoint"]["sha256"] != entry["checkpoint"]["sha256"]:
            raise ValueError("development/assessment checkpoint identity mismatch")
        dev_verified = verify_predictions(
            ROOT / dev_prediction["path"], dev_prediction["sha256"], dev_ap
        )
        assess_ap = float(assessment["metrics"]["average_precision"])
        apred = assessment["artifacts"]["predictions"]
        assess_verified = verify_predictions(ROOT / apred["path"], apred["sha256"], assess_ap)
        records.append(
            {
                "model_family": key,
                "seed": seed,
                "development_experiment_id": entry["experiment_id"],
                "assessment_experiment_id": assessment_id,
                "checkpoint_generation": generation,
                "checkpoint": source(checkpoint),
                "configuration_fingerprint": entry["configuration_fingerprint"],
                "dataset_id": assessment["dataset"]["dataset_id"],
                "feature_view_id": "STRICT_SOURCE_LOCAL_93",
                "assessment_feature_fingerprint": assessment["dataset"]["feature_view_fingerprint"],
                "split_id": assessment["split"]["split_id"],
                "split_fingerprint": assessment["split"]["split_fingerprint"],
                "classification": "CORRECTED_PRIMARY"
                if key.startswith("gcn_")
                else "REGISTERED_PRIMARY",
                "development_metric_source": source(dev_path),
                "assessment_metric_source": source(assessment_path),
                "development_ap": dev_ap,
                "assessment_ap": assess_ap,
                "assessment_minus_development": assess_ap - dev_ap,
                "development_prediction_verification": dev_verified,
                "assessment_prediction_verification": assess_verified,
                "training": training,
                "threshold": assessment["threshold"],
                "interpretation": "Descriptive change for the identical frozen checkpoint; prevalence and period differ; not a causal drift estimate.",
                "verification": "PASS",
            }
        )
    if len(records) != 31:
        raise ValueError("expected exactly 31 frozen models")
    aggregates: dict[str, Any] = {}
    for key in sorted({row["model_family"] for row in records}):
        members = [r for r in records if r["model_family"] == key]
        da, aa = [r["development_ap"] for r in members], [r["assessment_ap"] for r in members]
        aggregates[key] = {
            "development_mean": float(np.mean(da)),
            "development_sd": float(np.std(da, ddof=1)) if len(da) > 1 else None,
            "assessment_mean": float(np.mean(aa)),
            "assessment_sd": float(np.std(aa, ddof=1)) if len(aa) > 1 else None,
            "assessment_minus_development": float(np.mean(aa) - np.mean(da)),
            "seeds": [r["seed"] for r in members],
            "run_count": len(members),
        }
    contrasts = []
    for left, right in [
        ("gcn_real", "gcn_no_edge"),
        ("gcn_real", "gcn_shuffled"),
        ("graphsage_real", "graphsage_no_edge"),
        ("graphsage_real", "feature_mlp_none"),
    ]:
        ls = {r["seed"]: r for r in records if r["model_family"] == left}
        rs = {r["seed"]: r for r in records if r["model_family"] == right}
        paired: dict[str, Any] = {}
        for partition in ["development", "assessment"]:
            vals = {str(s): ls[s][f"{partition}_ap"] - rs[s][f"{partition}_ap"] for s in sorted(ls)}
            a = list(vals.values())
            paired[partition] = {
                "per_seed": vals,
                "mean": float(np.mean(a)),
                "sample_sd": float(np.std(a, ddof=1)),
                "positive_count": sum(v > 0 for v in a),
                "negative_count": sum(v < 0 for v in a),
            }
        contrasts.append(
            {
                "left": left,
                "right": right,
                **paired,
                "interpretation": "Matched optimization seeds on one graph and split; no population confidence interval or causal effect.",
            }
        )
    report = {
        "schema_version": "1.0.0",
        "status": "PASS",
        "mode": "READ_ONLY_PRESERVED_PREDICTION_RECOMPUTATION_NO_INFERENCE",
        "freeze_receipt": source(freeze_path),
        "assessment_classification": "FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE",
        "run_count": 31,
        "prediction_archives_recomputed": 62,
        "records": records,
        "aggregates": aggregates,
        "contrasts": contrasts,
    }
    schema = read_json(OUT / "schemas/reconciliation.schema.json")
    jsonschema.validate(report, schema)
    (OUT / "audits/reconciliation.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    fields = [
        "model_family",
        "seed",
        "development_experiment_id",
        "assessment_experiment_id",
        "checkpoint_generation",
        "dataset_id",
        "feature_view_id",
        "split_id",
        "classification",
        "development_ap",
        "assessment_ap",
        "assessment_minus_development",
        "verification",
    ]
    with (OUT / "audits/reconciliation.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows({k: r[k] for k in fields} for r in records)
    manuscript = ROOT / "paper/manuscript.md"
    sections = ""
    numeric = []
    for number, line in enumerate(manuscript.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("#"):
            sections = line.lstrip("# ")
        tokens = re.findall(r"(?<![A-Za-z])[-+−]?\d[\d,.]*(?:%|/\d+)?", line)  # noqa: RUF001
        if not tokens:
            continue
        status = "REVIEWED_PROTOCOL_OR_ASSESSMENT_CONTEXT"
        disposition = "Preserve evidence meaning; reconstruct fresh prose and citations; source-specific verification required for transfer."
        if any(
            v in line
            for v in ["0.909782", "0.709006", "0.560324", "-0.407073", "-0.336655", "-0.401926"]
        ):
            status = "HISTORICAL_GCN_NOT_MATCHED_PRIMARY"
            disposition = "Replace development GCN AP and deltas by corrected Phase25H same-checkpoint results in reconciliation.json; retain original historical manuscript unchanged."
        elif "Every family loses at least" in line:
            status = "NUMERICAL_ROUNDING_OVERSTATEMENT"
            disposition = "Corrected GCN real has smallest exact decline 0.3235354317606623; use 'declines range from 0.323535 to 0.419017 AP', not old at-least 0.331 claim."
        elif (
            line.startswith("#")
            or re.match(r"^\[\d+\]", line.strip())
            or line.strip().startswith("![")
        ):
            status = "STRUCTURE_REFERENCE_OR_FIGURE_LINK"
            disposition = "Rebuild section/reference/figure numbering in LaTeX; no metric transfer."
        elif (
            "0.074902" in line or "0.060955" in line or ("20" in line and "explan" in line.lower())
        ):
            status = "BOUNDED_SECONDARY_EXPLANATION_EVIDENCE"
            disposition = "Use only as historical validation sensitivity evidence, explicitly separate from primary assessment."
        numeric.append(
            {
                "line": number,
                "section": sections,
                "exact_text": line,
                "numeric_tokens": tokens,
                "classification": status,
                "disposition": disposition,
            }
        )
    legacy = {
        "schema_version": "1.0.0",
        "source": source(manuscript),
        "scope": "Every original manuscript line containing numeric tokens; structural numbering distinguished from scientific quantities.",
        "numeric_line_count": len(numeric),
        "records": numeric,
        "review_findings": [
            "Historical Phase25B GCN development values are mixed with Phase25H corrected assessment checkpoints in Results 5.1.",
            "Literal 'at least 0.331 AP' fails under corrected GCN comparison; minimum corrected decline is 0.3235354317606623.",
            "Generic causal or all-family raw-decoding firewall language would exceed actual inherited Phase25C training implementation.",
            "Step42 contains 239/408 positives; pooled AP is not mean step AP.",
            "Historical numbered references must be rebuilt as verified BibTeX keys; introduction cites [11] but only references 1-7 exist.",
        ],
    }
    jsonschema.validate(
        legacy, read_json(OUT / "schemas/legacy_manuscript_numeric_audit.schema.json")
    )
    (OUT / "audits/legacy_manuscript_numeric_audit.json").write_text(
        json.dumps(legacy, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "status": "PASS",
                "runs": 31,
                "prediction_archives_recomputed": 62,
                "aggregates": aggregates,
                "contrasts": contrasts,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
