"""Build the preparation-only Phase 25G publication addendum.

The builder reads registered development evidence and references the immutable
Phase 25F figures.  It has no code path to split indices, raw labels, or test
predictions and cannot create a final-assessment artifact.
"""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import Any, cast

from cetra_aml.schema_validation import validate_record

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "evaluation_registry" / "phase25g"
PUBLICATION = ROOT / "publication" / "phase25g"
TABLES = PUBLICATION / "tables"
PHASE25F_MANUSCRIPT_SHA256 = "20f79ae53ed3ea549c12b20836a978e88bab1ad9a67b54a9fab8adca63a91902"


def _read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return cast(dict[str, Any], value)


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def _write_json(path: Path, value: object) -> None:
    _write(path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _file_entry(path: Path) -> dict[str, Any]:
    return {
        "path": path.relative_to(ROOT).as_posix(),
        "sha256": _sha256(path),
        "bytes": path.stat().st_size,
    }


def _format(value: float | None) -> str:
    return "not applicable" if value is None else f"{value:.3f}"


def _build_tables(development: dict[str, Any], explanation: dict[str, Any]) -> list[Path]:
    TABLES.mkdir(parents=True, exist_ok=True)
    tables: list[Path] = []

    path = TABLES / "table1_dataset_and_split.md"
    _write(
        path,
        """# Dataset and split contract

| Partition | Native time steps | Labeled rows | Positives | Role |
|---|---:|---:|---:|---|
| Training | 1-34 | 29,894 | 3,462 | Fitting and train-only preprocessing |
| Validation | 35-41 | 7,829 | 675 | Development, checkpoint and threshold selection |
| Frozen retrospective assessment | 42-49 | registered, not opened in Phase 25G | registered, not opened in Phase 25G | NOT EXECUTED |

Feature view: `STRICT_SOURCE_LOCAL_93`. Transaction identity, native time, and 72 source-provided aggregate fields are excluded from model input. Unknown labels remain context only and are excluded from supervision and metrics.
""",
    )
    tables.append(path)

    path = TABLES / "table2_model_configurations.md"
    _write(
        path,
        """# Model configurations

| Family | Graph condition | Repetitions | Hidden width | Layers | Dropout | Selection |
|---|---|---:|---:|---:|---:|---|
| Histogram gradient boosting | none | one deterministic fit | not applicable | not applicable | not applicable | validation AP; fixed 0.5 threshold |
| Feature-only MLP | none | 5 matched seeds | 64 | 2 | 0.2 | validation AP; validation-selected F1 threshold |
| GCN | real / literal no-edge / shuffled | 5 matched seeds per arm | 64 | 2 | 0.2 | validation AP; validation-selected F1 threshold |
| GraphSAGE | real / literal no-edge | 5 matched seeds per arm | 64 | 2 | 0.2 | validation AP; validation-selected F1 threshold |

All neural arms use weighted BCE, AdamW, learning rate 0.003, weight decay 0.0001, maximum 200 epochs, minimum diagnostic budget 100 epochs, patience 20, gradient clipping at 5.0, and no AMP. The GCN and Phase 25C families differ in tensor-scope implementation; see the independent review.
""",
    )
    tables.append(path)

    runs = cast(list[dict[str, Any]], development["runs"])
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for run in runs:
        if run["seed"] is not None:
            grouped[str(run["display_name"])].append(run)
    convergence_lines = [
        "# Convergence summary",
        "",
        "| Family | Runs | Best epoch range | Stopping epoch range | Best at epoch 200 |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, family in grouped.items():
        best = [int(run["best_epoch"]) for run in family]
        stopped = [int(run["stopped_epoch"]) for run in family]
        maximum = [int(run["maximum_epochs"]) for run in family]
        convergence_lines.append(
            f"| {name} | {len(family)} | {min(best)}-{max(best)} | "
            f"{min(stopped)}-{max(stopped)} | {sum(a == b for a, b in zip(best, maximum, strict=True))} |"
        )
    convergence_lines.extend(
        [
            "",
            "These traces document stopping behavior; they do not prove that every family reached its best attainable solution.",
            "",
        ]
    )
    path = TABLES / "table3_convergence.md"
    _write(path, "\n".join(convergence_lines))
    tables.append(path)

    validation_lines = [
        "# Development-validation results",
        "",
        "| Family | Runs | Mean AP | Sample SD | Mean ROC-AUC |",
        "|---|---:|---:|---:|---:|",
    ]
    for aggregate in cast(list[dict[str, Any]], development["aggregates"]):
        validation_lines.append(
            f"| {aggregate['display_name']} | {aggregate['run_count']} | "
            f"{_format(float(aggregate['validation_average_precision_mean']))} | "
            f"{_format(None if aggregate['validation_average_precision_sample_sd'] is None else float(aggregate['validation_average_precision_sample_sd']))} | "
            f"{_format(float(aggregate['validation_roc_auc_mean']))} |"
        )
    validation_lines.extend(
        [
            "",
            "AP values are development-validation evidence from steps 35-41, not final assessment results.",
            "",
        ]
    )
    path = TABLES / "table4_validation_results.md"
    _write(path, "\n".join(validation_lines))
    tables.append(path)

    paired_lines = [
        "# Matched topology effects on development validation",
        "",
        "| Contrast (left minus right) | Seed 13 | Seed 29 | Seed 42 | Seed 71 | Seed 101 | Mean | Sample SD |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for effect in cast(list[dict[str, Any]], development["paired_effects"]):
        per_seed = cast(dict[str, float], effect["per_seed"])
        paired_lines.append(
            f"| {effect['label']} | {per_seed['13']:.3f} | {per_seed['29']:.3f} | "
            f"{per_seed['42']:.3f} | {per_seed['71']:.3f} | {per_seed['101']:.3f} | "
            f"{float(effect['mean']):.3f} | {float(effect['sample_sd']):.3f} |"
        )
    paired_lines.extend(
        [
            "",
            "The five seeds share one graph and split. These are descriptive matched-seed effects, not independent dataset-level inference.",
            "",
        ]
    )
    path = TABLES / "table5_paired_topology.md"
    _write(path, "\n".join(paired_lines))
    tables.append(path)

    path = TABLES / "table6_final_assessment_status.md"
    _write(
        path,
        """# Frozen retrospective assessment status

| Item | Status |
|---|---|
| Owner authorization receipt | ABSENT |
| Independent protocol review | BLOCKING FINDINGS CONFIRMED |
| Steps 42-49 assessment | NOT EXECUTED |
| `evaluation_registry/phase25g/final_assessment.json` | NOT CREATED |
| H1-H4 assessment classifications | NOT_EXECUTED |
| Final readiness | NOT_READY_FOR_SUBMISSION |

No numeric final-result row is emitted because no authorized, protocol-consistent assessment evidence exists.
""",
    )
    tables.append(path)

    path = TABLES / "table7_temporal_robustness_status.md"
    _write(
        path,
        """# Temporal robustness status

| Required analysis | Status |
|---|---|
| Pooled steps 42-49 AP and ROC-AUC | NOT_EXECUTED |
| Per-step AP, prevalence, precision, and recall | NOT_EXECUTED |
| Step 42 versus steps 43-49 | NOT_EXECUTED |
| Lift over prevalence | NOT_EXECUTED |
| Ranking stability | NOT_EXECUTED |

The step-43 historical boundary remains contextual, not a proven causal intervention. No performance drop is inferred or fabricated.
""",
    )
    tables.append(path)

    path = TABLES / "table8_operational_decision_status.md"
    _write(
        path,
        """# Operational decision metrics

| Metric | Frozen retrospective assessment status |
|---|---|
| Threshold precision / recall / F1 / F2 | NOT_EXECUTED |
| Confusion matrix | NOT_EXECUTED |
| Precision@100 / Recall@100 | NOT_EXECUTED |
| Precision@500 / Recall@500 | NOT_EXECUTED |
| Runtime and resource peaks | NOT_EXECUTED |

Validation-selected thresholds remain frozen. They have not been optimized or evaluated on steps 42-49 in Phase 25G.
""",
    )
    tables.append(path)

    payload = cast(dict[str, Any], explanation["payload"])
    recomputed = cast(dict[str, Any], payload["recomputed"])
    case_level = cast(dict[str, Any], payload["case_level_deletion_advantage"])
    path = TABLES / "table9_explanation_diagnostics.md"
    _write(
        path,
        "\n".join(
            [
                "# Explanation sensitivity diagnostics",
                "",
                "| Diagnostic | Value |",
                "|---|---:|",
                f"| Selected validation cases | {payload['case_count']} |",
                f"| Mean deletion fidelity | {float(recomputed['deletion_fidelity_mean']):.3f} |",
                f"| Mean random-deletion fidelity | {float(recomputed['random_deletion_fidelity_mean']):.3f} |",
                f"| Mean deletion advantage | {float(recomputed['deletion_fidelity_advantage_over_random']):.3f} |",
                f"| Positive case-level advantage | {case_level['positive_case_count']}/{payload['case_count']} |",
                f"| Exactly zero case-level advantage | {case_level['zero_case_count']}/{payload['case_count']} |",
                "",
                "Occlusion is model-sensitivity evidence, not a causal laundering explanation.",
                "",
            ]
        ),
    )
    tables.append(path)
    return tables


def build() -> dict[str, Any]:
    """Generate the Phase 25G publication addendum and its evidence manifest."""
    preparation_path = REGISTRY / "preparation_status.json"
    development_path = ROOT / "evaluation_registry/phase25f/development_evidence.json"
    explanation_path = ROOT / "evaluation_registry/phase25e/explainability_evidence.json"
    phase25f_manifest_path = ROOT / "evaluation_registry/phase25f/publication_manifest.json"
    graph_audit_path = ROOT / "evaluation_registry/phase25c/elliptic_graph_audit.json"
    protocol_path = ROOT / "configs/models/phase25f/final_evaluation_protocol.yaml"
    freeze_path = ROOT / "evaluation_registry/phase25f/freeze_receipt.json"
    archive_path = ROOT / "paper/archive/manuscript_pre_phase25g.md"
    manuscript_path = ROOT / "paper/manuscript.md"
    preparation = _read_json(preparation_path)
    if preparation["test_partition_accessed"] is not False:
        raise ValueError("Phase 25G preparation record claims locked-partition access")
    if preparation["assessment_status"] != "NOT_EXECUTED":
        raise ValueError("preparation-only builder rejects assessment results")
    if _sha256(archive_path) != PHASE25F_MANUSCRIPT_SHA256:
        raise ValueError("pre-Phase25G manuscript archive is not byte-identical")

    development = _read_json(development_path)
    explanation = _read_json(explanation_path)
    tables = _build_tables(development, explanation)

    readme = PUBLICATION / "README.md"
    _write(
        readme,
        """# Phase 25G publication addendum

This is a preparation-only, development-evidence package. The locked steps 42-49 retrospective assessment was not executed. Independent verification restored all 31 frozen checkpoints and reproduced all 30 stored neural validation prediction records, but it identified blocking protocol/output-contract inconsistencies. Final readiness is `NOT_READY_FOR_SUBMISSION`.

Figures 1-4 and 6 remain the checksum-bound Phase 25F development figures. Figure 5 remains the pending temporal-scope figure. They are referenced by the Phase 25G publication manifest rather than duplicated. Tables in this directory distinguish measured validation evidence from `NOT_EXECUTED` assessment fields.

Rebuild:

```powershell
.venv\\Scripts\\python.exe scripts\\prepare_phase25g.py
.venv\\Scripts\\python.exe scripts\\build_phase25g_publication.py
.venv\\Scripts\\python.exe scripts\\validate_phase25g.py
```

Do not run the Phase 25F assessment command unless an owner authorization exists *and* the blocking Phase 25G findings have been resolved through a separately versioned protocol and freeze receipt.
""",
    )
    supplement = PUBLICATION / "supplement.md"
    _write(
        supplement,
        """# Phase 25G supplementary audit

## S1. Evidence boundary

The package uses development-validation evidence only. No owner authorization receipt exists, no steps 42-49 prediction vector was read or generated, and no Phase 25G final-assessment record exists.

## S2. Freeze verification

All 31 checkpoints exist, match the frozen SHA-256 values, restore on CPU, and produce a finite three-row synthetic output with the registered 93-feature dimensionality. All 30 stored neural validation-prediction artifacts match their hashes and reproduce AP, ROC-AUC, F1-selected thresholds, positive score orientation, row count, label support, and transaction-identity alignment. The HGB checkpoint restores, but its validation probability vector was not preserved, so independent 31-of-31 validation reproduction is unavailable.

## S3. Blocking findings

Fifteen frozen GCN checkpoints used Phase 25A/B full-graph tensorization, including 36,824 post-validation rows. The existing graph audit found zero future-to-training and zero future-to-development directed message paths; the Phase 25G degree audit also found no visible source whose normalization depended on a future outgoing edge. This does not demonstrate functional prediction leakage, but it still conflicts with the frozen protocol's strict no-future-access wording and differs from the Phase 25C tensor scope. The frozen runner also omits prespecified aggregate files, omits frozen-policy precision and recall from time-step rows, and lacks safe recovery from a partial write.

The freeze receipt binds only three evaluator files and omits nine transitive code/schema dependencies. Its recorded commit does not capture the dirty working-tree state from which the evaluator was frozen. In addition, authorization timestamp format is declared but not enforced, and the assessment schema does not require a complete result/provenance structure. These defects require a separately versioned protocol, schemas, runner, and receipt.

## S4. Topology qualification

The GCN shuffle preserves exact directed in-degree, out-degree, and destination-time strata, with zero temporal-order violations. It introduces 53 artificial self-edges per registered run. Real-versus-shuffled therefore does not isolate every possible structural factor.

Ten GraphSAGE run audits contain GCN self-loop wording even though the registered model uses an explicit GraphSAGE root transform without added self-loops. The defect is explanatory metadata, not checkpoint computation.

## S5. Statistical boundary

Matched effects use all five seeds. The seeds quantify optimization variability on one graph and one split; they are not independent dataset replications and do not justify population-level significance claims.

## S6. Temporal and hypothesis status

H1-H4 are `NOT_EXECUTED` for retrospective assessment. No step-42 or step-43-49 performance claim is made. Any later temporal report must show positive prevalence with AP, distinguish pooled AP from descriptive per-step summaries, and avoid causal attribution to the historical shutdown.
""",
    )

    outputs = {path.stem: _file_entry(path) for path in [readme, supplement, *tables]}
    inputs = {
        "preparation_status": _file_entry(preparation_path),
        "development_evidence": _file_entry(development_path),
        "explanation_evidence": _file_entry(explanation_path),
        "phase25f_publication_manifest": _file_entry(phase25f_manifest_path),
        "phase25c_graph_audit": _file_entry(graph_audit_path),
        "frozen_protocol": _file_entry(protocol_path),
        "freeze_receipt": _file_entry(freeze_path),
    }
    figures = sorted((ROOT / "publication/phase25f/figures").glob("figure*.*"))
    if len(figures) != 12:
        raise ValueError(f"expected 12 Phase 25F figure files, found {len(figures)}")
    referenced_figures = {path.name: _file_entry(path) for path in figures}
    supporting_paths = [
        ROOT / "docs/phase25/phase25g_freeze_integrity.md",
        ROOT / "docs/phase25/phase25g_temporal_robustness.md",
        ROOT / "docs/phase25/phase25g_topology_conclusions.md",
        ROOT / "docs/phase25/phase25g_independent_review.md",
        ROOT / "docs/phase25/phase25g_completion_report.md",
    ]
    supporting_documents = {path.stem: _file_entry(path) for path in supporting_paths}
    manifest = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25G",
        "status": "PREPARATION_ONLY_PROTOCOL_REVIEW_REQUIRED",
        "final_readiness_classification": "NOT_READY_FOR_SUBMISSION",
        "assessment_status": "NOT_EXECUTED",
        "test_partition_accessed": False,
        "builder": _file_entry(Path(__file__).resolve()),
        "inputs": inputs,
        "outputs": outputs,
        "referenced_figures": referenced_figures,
        "supporting_documents": supporting_documents,
        "manuscript_archive": {
            "phase25f_source_sha256": PHASE25F_MANUSCRIPT_SHA256,
            "archive": _file_entry(archive_path),
            "live_manuscript": _file_entry(manuscript_path),
        },
    }
    validate_record(manifest, "phase25g_publication_manifest")
    _write_json(REGISTRY / "publication_manifest.json", manifest)
    return manifest


def main() -> int:
    """Build the addendum and print the source-bound manifest."""
    print(json.dumps(build(), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
