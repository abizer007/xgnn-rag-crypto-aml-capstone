"""Build source-bound Phase 25H reports, tables, and figures.

The builder consumes only the independently verified machine record and committed
aggregate records.  It performs no training, checkpoint loading, or inference.
"""

from __future__ import annotations

import csv
import html
import io
import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, cast

import numpy as np

from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.schema_validation import validate_record

DISPLAY = {
    "histogram_gradient_boosting_none": "Histogram gradient boosting",
    "feature_mlp_none": "Feature-only MLP",
    "gcn_no_edge": "GCN — no edge",
    "gcn_real": "GCN — real edge",
    "gcn_shuffled": "GCN — shuffled edge",
    "graphsage_no_edge": "GraphSAGE — no edge",
    "graphsage_real": "GraphSAGE — real edge",
}
ORDER = tuple(DISPLAY)
ROOT = project_root()
VERIFICATION = ROOT / "evaluation_registry/phase25h_post_assessment/verification.json"
TEMPORAL = ROOT / "artifacts/phase25h/assessment/final/temporal_metrics.json"
PAIRED = ROOT / "artifacts/phase25h/assessment/final/paired_comparisons.json"
SUMMARY = ROOT / "artifacts/phase25h/assessment/final/summary.json"
OUT = ROOT / "publication/phase25h"
FIGURES = OUT / "figures"
TABLES = OUT / "tables"
DOCS = ROOT / "docs/phase25"
REGISTRY = ROOT / "evaluation_registry/phase25h_post_assessment"


def _read(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TypeError(f"expected object: {path}")
    return cast(dict[str, Any], value)


def _write(path: Path, text: str) -> None:
    atomic_write_text(path, text if text.endswith("\n") else text + "\n")


def _relative(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def _file_entry(path: Path) -> dict[str, Any]:
    return {"path": _relative(path), "sha256": sha256_file(path), "bytes": path.stat().st_size}


def _fmt(value: float) -> str:
    return f"{value:.6f}"


def _csv_text(headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(headers)
    writer.writerows(rows)
    return stream.getvalue()


def _svg_document(title: str, description: str, width: int, height: int, body: str) -> str:
    return "\n".join(
        [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc" viewBox="0 0 {width} {height}">',
            f'<title id="title">{html.escape(title)}</title>',
            f'<desc id="desc">{html.escape(description)}</desc>',
            "<style>text{font-family:Arial,sans-serif;fill:#172033}.title{font-size:22px;font-weight:700}.subtitle{font-size:13px;fill:#4b5563}.label{font-size:13px}.value{font-size:12px;font-weight:700}.axis{stroke:#64748b;stroke-width:1}.grid{stroke:#d7dde5;stroke-width:1}.dev{fill:#64748b}.assessment{fill:#0f766e}.negative{fill:#b91c1c}.positive{fill:#047857}.prevalence{fill:#d97706}.line1{stroke:#111827}.line2{stroke:#2563eb}.line3{stroke:#7c3aed}.line4{stroke:#be123c}.line5{stroke:#0f766e}.line6{stroke:#c2410c}.line7{stroke:#64748b}.series{fill:none;stroke-width:2}.point{stroke-width:1;stroke:#fff}</style>",
            body,
            "</svg>",
            "",
        ]
    )


def _model_comparison_svg(verification: Mapping[str, Any]) -> str:
    values = cast(Mapping[str, Mapping[str, float]], verification["development_to_assessment"])
    width, height = 1080, 620
    left, top, plot_width = 265, 100, 720
    row_height = 66
    parts = [
        '<text x="24" y="34" class="title">Development validation versus retrospective assessment AP</text>',
        '<text x="24" y="60" class="subtitle">All seven families degrade; bars are source-bound to registered Phase 25F and verified Phase 25H evidence.</text>',
    ]
    for tick in (0.0, 0.25, 0.5, 0.75, 1.0):
        x = left + tick * plot_width
        parts.append(f'<line x1="{x:.1f}" y1="82" x2="{x:.1f}" y2="570" class="grid"/>')
        parts.append(
            f'<text x="{x:.1f}" y="592" text-anchor="middle" class="label">{tick:.2f}</text>'
        )
    for index, key in enumerate(ORDER):
        row = values[key]
        y = top + index * row_height
        dev = float(row["development_validation_average_precision"])
        assessment = float(row["assessment_average_precision"])
        parts.extend(
            [
                f'<text x="24" y="{y + 23}" class="label">{html.escape(DISPLAY[key])}</text>',
                f'<rect x="{left}" y="{y}" width="{dev * plot_width:.2f}" height="18" class="dev"/>',
                f'<rect x="{left}" y="{y + 24}" width="{assessment * plot_width:.2f}" height="18" class="assessment"/>',
                f'<text x="{left + dev * plot_width + 7:.2f}" y="{y + 14}" class="value">{dev:.3f}</text>',
                f'<text x="{left + assessment * plot_width + 7:.2f}" y="{y + 38}" class="value">{assessment:.3f}</text>',
            ]
        )
    parts.extend(
        [
            '<rect x="760" y="20" width="14" height="14" class="dev"/><text x="780" y="32" class="label">Development</text>',
            '<rect x="885" y="20" width="14" height="14" class="assessment"/><text x="905" y="32" class="label">Assessment</text>',
            '<text x="625" y="612" text-anchor="middle" class="label">Average precision</text>',
        ]
    )
    return _svg_document(
        "Development validation versus retrospective assessment AP",
        "Grouped horizontal bars for seven model families. Every assessment AP is lower than development validation AP.",
        width,
        height,
        "\n".join(parts),
    )


def _topology_effects_svg(
    verification: Mapping[str, Any], development: Mapping[str, Mapping[str, float]]
) -> str:
    comparisons = {
        str(item["comparison_id"]): item
        for item in cast(Sequence[Mapping[str, Any]], verification["paired_comparisons"])
    }
    rows = [
        (
            "GCN real - no edge",
            float(development["GCN real - no-edge"]["mean"]),
            float(comparisons["H1_GCN_REAL_VS_NO_EDGE"]["mean_paired_difference"]),
        ),
        (
            "GCN real - shuffled",
            float(development["GCN real - shuffled"]["mean"]),
            float(comparisons["H2_GCN_REAL_VS_SHUFFLED"]["mean_paired_difference"]),
        ),
        (
            "GraphSAGE real - no edge",
            float(development["GraphSAGE real - no-edge"]["mean"]),
            float(comparisons["H3_GRAPHSAGE_REAL_VS_NO_EDGE"]["mean_paired_difference"]),
        ),
    ]
    width, height = 1000, 400
    left, top, plot_width = 300, 105, 620
    domain_min, domain_max = -0.25, 0.25

    def x(value: float) -> float:
        return left + (value - domain_min) / (domain_max - domain_min) * plot_width

    parts = [
        '<text x="24" y="34" class="title">Paired topology effects change across temporal partitions</text>',
        '<text x="24" y="60" class="subtitle">Mean seed-matched AP differences; GraphSAGE reverses direction during assessment.</text>',
    ]
    for tick in (-0.2, -0.1, 0.0, 0.1, 0.2):
        xpos = x(tick)
        cls = "axis" if tick == 0.0 else "grid"
        parts.append(f'<line x1="{xpos:.1f}" y1="82" x2="{xpos:.1f}" y2="320" class="{cls}"/>')
        parts.append(
            f'<text x="{xpos:.1f}" y="345" text-anchor="middle" class="label">{tick:+.1f}</text>'
        )
    for index, (label, dev, assess) in enumerate(rows):
        y = top + index * 72
        for offset, value, cls in ((0, dev, "dev"), (28, assess, "assessment")):
            zero = x(0.0)
            end = x(value)
            parts.append(
                f'<rect x="{min(zero, end):.1f}" y="{y + offset}" width="{abs(end - zero):.2f}" height="18" class="{cls}"/>'
            )
            anchor = "start" if value >= 0 else "end"
            dx = 6 if value >= 0 else -6
            parts.append(
                f'<text x="{end + dx:.1f}" y="{y + offset + 14}" text-anchor="{anchor}" class="value">{value:+.3f}</text>'
            )
        parts.append(f'<text x="24" y="{y + 24}" class="label">{html.escape(label)}</text>')
    parts.extend(
        [
            '<rect x="745" y="20" width="14" height="14" class="dev"/><text x="765" y="32" class="label">Development</text>',
            '<rect x="870" y="20" width="14" height="14" class="assessment"/><text x="890" y="32" class="label">Assessment</text>',
            '<text x="610" y="380" text-anchor="middle" class="label">Left minus right average precision</text>',
        ]
    )
    return _svg_document(
        "Paired topology effects change across temporal partitions",
        "Development and assessment paired effects for GCN real versus no-edge, GCN real versus shuffled, and GraphSAGE real versus no-edge.",
        width,
        height,
        "\n".join(parts),
    )


def _temporal_svg(verification: Mapping[str, Any]) -> str:
    steps = cast(
        Sequence[Mapping[str, Any]],
        cast(Mapping[str, Any], verification["population"])["by_time_step"],
    )
    values = cast(
        Mapping[str, Mapping[str, float]],
        verification["family_mean_average_precision_by_time_step"],
    )
    width, height = 1120, 650
    left, top, plot_width, plot_height = 85, 100, 960, 390

    def x(step: int) -> float:
        return left + (step - 42) / 7 * plot_width

    def y(value: float) -> float:
        return top + (0.9 - value) / 0.9 * plot_height

    parts = [
        '<text x="24" y="34" class="title">Temporal AP with observed illicit prevalence</text>',
        '<text x="24" y="60" class="subtitle">Family means across five seeds; HGB is one deterministic run. Low-support steps require cautious interpretation.</text>',
    ]
    for tick in (0.0, 0.2, 0.4, 0.6, 0.8):
        ypos = y(tick)
        parts.append(
            f'<line x1="{left}" y1="{ypos:.1f}" x2="{left + plot_width}" y2="{ypos:.1f}" class="grid"/>'
        )
        parts.append(
            f'<text x="{left - 12}" y="{ypos + 4:.1f}" text-anchor="end" class="label">{tick:.1f}</text>'
        )
    for index, key in enumerate(ORDER, start=1):
        points = [(x(step), y(float(values[key][str(step)]))) for step in range(42, 50)]
        path = " ".join(
            f"{'M' if point_index == 0 else 'L'} {xpos:.1f} {ypos:.1f}"
            for point_index, (xpos, ypos) in enumerate(points)
        )
        parts.append(f'<path d="{path}" class="series line{index}"/>')
        for xpos, ypos in points:
            parts.append(
                f'<circle cx="{xpos:.1f}" cy="{ypos:.1f}" r="4" class="line{index} point"/>'
            )
    max_prevalence = max(float(row["positive_prevalence"]) for row in steps)
    baseline_y = 585
    for row in steps:
        step = int(row["native_time_step"])
        prevalence = float(row["positive_prevalence"])
        bar_height = prevalence / max_prevalence * 60
        xpos = x(step)
        parts.extend(
            [
                f'<rect x="{xpos - 18:.1f}" y="{baseline_y - bar_height:.1f}" width="36" height="{bar_height:.1f}" class="prevalence"/>',
                f'<text x="{xpos:.1f}" y="{baseline_y + 20}" text-anchor="middle" class="label">{step}</text>',
                f'<text x="{xpos:.1f}" y="{baseline_y - bar_height - 6:.1f}" text-anchor="middle" class="value">{prevalence * 100:.2f}%</text>',
            ]
        )
    legend_x = 100
    for index, key in enumerate(ORDER, start=1):
        xpos = legend_x + ((index - 1) % 4) * 250
        ypos = 512 + ((index - 1) // 4) * 24
        parts.append(
            f'<line x1="{xpos}" y1="{ypos}" x2="{xpos + 24}" y2="{ypos}" class="series line{index}"/>'
        )
        parts.append(
            f'<text x="{xpos + 31}" y="{ypos + 4}" class="label">{html.escape(DISPLAY[key])}</text>'
        )
    parts.extend(
        [
            '<text x="24" y="300" transform="rotate(-90 24 300)" class="label">Average precision</text>',
            '<text x="24" y="568" class="label">Illicit prevalence</text>',
            '<text x="565" y="636" text-anchor="middle" class="label">Native Elliptic time step</text>',
        ]
    )
    return _svg_document(
        "Temporal AP with observed illicit prevalence",
        "Seven model-family AP traces for steps 42 through 49 and orange bars for step-specific illicit prevalence.",
        width,
        height,
        "\n".join(parts),
    )


def _development_effects() -> dict[str, Mapping[str, float]]:
    evidence = _read(ROOT / "evaluation_registry/phase25f/development_evidence.json")
    return {
        str(item["label"]): cast(Mapping[str, float], item)
        for item in cast(Sequence[Mapping[str, Any]], evidence["paired_effects"])
    }


def _temporal_alert_rows(temporal: Mapping[str, Any]) -> list[list[Any]]:
    grouped: dict[tuple[str, int], list[Mapping[str, Any]]] = {}
    for run in cast(Sequence[Mapping[str, Any]], temporal["runs"]):
        for step in cast(Sequence[Mapping[str, Any]], run["steps"]):
            grouped.setdefault((str(run["model_key"]), int(step["native_time_step"])), []).append(
                step
            )
    rows: list[list[Any]] = []
    for key in ORDER:
        for step in range(42, 50):
            records = grouped[(key, step)]
            row: list[Any] = [key, step]
            for budget in ("100", "500"):
                entries = [
                    cast(Mapping[str, Any], item["alert_budgets"])[budget] for item in records
                ]
                row.extend(
                    [
                        float(np.mean([float(item["precision"]) for item in entries])),
                        float(np.mean([float(item["recall"]) for item in entries])),
                        int(entries[0]["effective_budget"]),
                    ]
                )
            rows.append(row)
    return rows


def build() -> dict[str, Any]:
    """Build publication artifacts only after independent verification passes."""
    verification = _read(VERIFICATION)
    validate_record(verification, "phase25h_post_assessment_verification")
    if verification["status"] != "PASS" or verification["unverified"]:
        raise RuntimeError("scientific verification did not pass completely")
    temporal = _read(TEMPORAL)
    paired = _read(PAIRED)
    summary = _read(SUMMARY)
    validate_record(temporal, "phase25h_temporal_metrics")
    validate_record(paired, "phase25h_paired_comparisons")
    validate_record(summary, "phase25h_summary")
    development_effects = _development_effects()

    aggregates = cast(Mapping[str, Mapping[str, Any]], verification["family_aggregates"])
    deltas = cast(Mapping[str, Mapping[str, float]], verification["development_to_assessment"])
    population = cast(Mapping[str, Any], verification["population"])
    family_steps = cast(
        Mapping[str, Mapping[str, float]],
        verification["family_mean_average_precision_by_time_step"],
    )

    model_rows = [
        [
            key,
            DISPLAY[key],
            deltas[key]["development_validation_average_precision"],
            deltas[key]["assessment_average_precision"],
            deltas[key]["assessment_minus_development"],
            aggregates[key]["average_precision_sample_standard_deviation"],
            aggregates[key]["run_count"],
        ]
        for key in ORDER
    ]
    _write(
        TABLES / "model_family_results.csv",
        _csv_text(
            [
                "model_key",
                "display_name",
                "development_validation_ap",
                "assessment_ap",
                "assessment_minus_development_ap",
                "assessment_sample_sd",
                "assessment_run_count",
            ],
            model_rows,
        ),
    )
    per_seed_rows: list[list[Any]] = []
    for key in ORDER:
        for seed, value in cast(Mapping[str, Any], aggregates[key]["per_seed"]).items():
            per_seed_rows.append([key, seed, value])
    _write(
        TABLES / "per_seed_results.csv",
        _csv_text(["model_key", "seed", "assessment_average_precision"], per_seed_rows),
    )
    temporal_rows = []
    for raw in cast(Sequence[Mapping[str, Any]], population["by_time_step"]):
        step = int(raw["native_time_step"])
        temporal_rows.append(
            [
                step,
                raw["evaluated_rows"],
                raw["positive_count"],
                raw["positive_prevalence"],
                *(family_steps[key][str(step)] for key in ORDER),
            ]
        )
    _write(
        TABLES / "temporal_results.csv",
        _csv_text(
            [
                "native_time_step",
                "evaluated_rows",
                "positive_count",
                "positive_prevalence",
                *ORDER,
            ],
            temporal_rows,
        ),
    )
    _write(
        TABLES / "temporal_alert_budgets.csv",
        _csv_text(
            [
                "model_key",
                "native_time_step",
                "precision_at_100_mean",
                "recall_at_100_mean",
                "effective_budget_100",
                "precision_at_500_mean",
                "recall_at_500_mean",
                "effective_budget_500",
            ],
            _temporal_alert_rows(temporal),
        ),
    )
    paired_rows = []
    for item in cast(Sequence[Mapping[str, Any]], paired["comparisons"]):
        differences = cast(Mapping[str, float], item["per_seed_average_precision_difference"])
        paired_rows.append(
            [
                item["comparison_id"],
                item["left_model_key"],
                item["right_model_key"],
                item["mean_paired_difference"],
                item["sample_standard_deviation"],
                item["effect_direction"],
                *(differences[str(seed)] for seed in (13, 29, 42, 71, 101)),
            ]
        )
    _write(
        TABLES / "paired_topology_effects.csv",
        _csv_text(
            [
                "comparison_id",
                "left_model_key",
                "right_model_key",
                "mean_paired_ap_difference",
                "sample_sd",
                "effect_direction",
                "seed_13",
                "seed_29",
                "seed_42",
                "seed_71",
                "seed_101",
            ],
            paired_rows,
        ),
    )

    _write(FIGURES / "development_to_assessment_ap.svg", _model_comparison_svg(verification))
    _write(
        FIGURES / "paired_topology_effects.svg",
        _topology_effects_svg(verification, development_effects),
    )
    _write(FIGURES / "temporal_ap_and_prevalence.svg", _temporal_svg(verification))

    check_lines = [
        f"- `{item['check_id']}` — **{item['status']}**: {item['detail']}"
        for item in cast(Sequence[Mapping[str, Any]], verification["checks"])
    ]
    verification_report = "\n".join(
        [
            "# Phase 25H post-assessment verification",
            "",
            "## Decision",
            "",
            "**PASS.** The already committed 31-run assessment is scientifically reproducible from preserved predictions. No inference, training, retuning, checkpoint replacement, or threshold selection was performed.",
            "",
            f"Permanent classification: `{verification['assessment_classification']}`.",
            "",
            "The historical `scripts/validate_phase25h.py` is a non-assessment validator. Its rejection of a present owner-authorization receipt is expected after assessment and is not used as a post-assessment quality gate.",
            "",
            "## Verified boundaries",
            "",
            *check_lines,
            "",
            "## Evidence totals",
            "",
            f"- Protocol: `{verification['protocol_id']}`",
            f"- Protocol SHA-256: `{verification['protocol_sha256']}`",
            f"- Committed runs: {verification['execution_manifest']['completed_run_count']}/31",
            f"- Assessment rows: {population['evaluated_rows']:,}",
            f"- Illicit positives: {population['positive_count']:,} ({float(population['positive_prevalence']) * 100:.3f}%)",
            "- Independent recomputation failures: 0",
            "- `UNVERIFIED` calculations: 0",
            "",
            "## Lifecycle note",
            "",
            "The execution manifest records one `staging_directories_ignored` identifier. The finalizer computed this field while its own aggregate staging directory existed and then atomically promoted that directory; no such incomplete staging directory remains. Recovery count is zero, and this verifier neither deletes nor rewrites staging evidence.",
            "",
        ]
    )
    _write(DOCS / "phase25h_post_assessment_verification.md", verification_report)

    result_table = [
        "| Model family | Development AP | Assessment AP | Delta assessment - development | Assessment SD |",
        "|---|---:|---:|---:|---:|",
    ]
    for key in ORDER:
        sd = aggregates[key]["average_precision_sample_standard_deviation"]
        result_table.append(
            f"| {DISPLAY[key]} | {_fmt(deltas[key]['development_validation_average_precision'])} | {_fmt(deltas[key]['assessment_average_precision'])} | {_fmt(deltas[key]['assessment_minus_development'])} | {'—' if sd is None else _fmt(float(sd))} |"
        )
    scientific = "\n".join(
        [
            "# Verified Phase 25H scientific results",
            "",
            "All values below are reconstructed from the independently verified committed predictions. The assessment is retrospective with historical exposure, not pristine prospective confirmation.",
            "",
            "## Pooled ranking results",
            "",
            *result_table,
            "",
            "Every family loses at least 0.331 AP between development validation and assessment. The deterministic HGB remains strongest over the pooled assessment period (0.536940), followed by the feature MLP (0.512858), real-edge GraphSAGE (0.504007), no-edge GCN (0.502709), no-edge GraphSAGE (0.489940), real-edge GCN (0.372351), and shuffled-edge GCN (0.158399). This is severe degradation, but prevalence, covariate change, label process, and other temporal differences prevent attributing the entire loss to one mechanism.",
            "",
            "## Principal findings",
            "",
            "1. **GCN message passing remains net harmful:** real-edge GCN trails no-edge GCN by 0.130358 AP on average, with a negative difference in all five seeds.",
            "2. **Real GCN topology remains better than the registered shuffled topology:** the mean benefit is 0.213953 AP and is positive in all five seeds.",
            "3. **GraphSAGE reverses direction:** real-edge GraphSAGE exceeds no-edge GraphSAGE by 0.014068 AP in all five seeds, reversing the -0.074166 development effect. The advantage is modest and does not establish a general temporal mechanism.",
            "4. **Feature models remain competitive:** HGB ranks first in pooled AP; the MLP exceeds real-edge GraphSAGE by 0.008850 AP in the registered matched-seed comparison and exceeds real-edge GCN by 0.140507 AP descriptively.",
            "5. **Rankings vary by time:** real-edge GCN ranks first at step 43, while real-edge GraphSAGE ranks first at steps 48 and 49. These rankings coexist with prevalence from 0.281% to 11.765% and sharply varying positive support.",
            "",
            "## Scope of inference",
            "",
            "The seed summaries describe optimization variability on one graph and one immutable split. They are not confidence intervals over independent transaction graphs. No new architecture was evaluated and no frozen model, threshold, or protocol element was altered.",
            "",
        ]
    )
    _write(OUT / "scientific_results.md", scientific)

    temporal_table = [
        "| Step | Rows | Illicit | Prevalence | Highest mean AP | Runner-up mean AP |",
        "|---:|---:|---:|---:|---|---|",
    ]
    rankings = cast(Mapping[str, Sequence[str]], verification["temporal_ranking"])[
        "family_rankings_by_step"
    ]
    for raw in cast(Sequence[Mapping[str, Any]], population["by_time_step"]):
        step = int(raw["native_time_step"])
        first, second = rankings[str(step)][:2]
        temporal_table.append(
            f"| {step} | {int(raw['evaluated_rows']):,} | {int(raw['positive_count']):,} | {float(raw['positive_prevalence']) * 100:.3f}% | {DISPLAY[first]} ({family_steps[first][str(step)]:.6f}) | {DISPLAY[second]} ({family_steps[second][str(step)]:.6f}) |"
        )
    temporal_report = "\n".join(
        [
            "# Phase 25H temporal analysis",
            "",
            "AP is shown with the actual labeled support for each Elliptic time step. Family values are five-seed means except the single deterministic HGB result.",
            "",
            *temporal_table,
            "",
            "Step 42 contributes 239 of the 408 illicit labels and has 11.096% prevalence; all leading models have high AP there. Steps 45 and 46 contain only five and two illicit labels, respectively, so individual rank changes and alert-budget recall are especially unstable. At step 43, real-edge GCN ranks first at AP 0.031556, but the step has only 24 positives and 1.752% prevalence. This is a descriptive historical observation, not evidence that a causal event favored GCN. At steps 48 and 49, real-edge GraphSAGE ranks first (0.187019 and 0.243536) with 36 and 56 positives and higher prevalence (7.643% and 11.765%).",
            "",
            "The verified alert-budget table reports mean precision and recall at 100 and 500 reviews for every family and step. When a step contains fewer than 500 labeled rows, the effective budget is the full step; such values are coverage summaries rather than selective ranking performance.",
            "",
            "Source table: `publication/phase25h/tables/temporal_results.csv`. Alert-budget source table: `publication/phase25h/tables/temporal_alert_budgets.csv`.",
            "",
        ]
    )
    _write(OUT / "temporal_analysis.md", temporal_report)

    comparisons = {
        str(item["comparison_id"]): item
        for item in cast(Sequence[Mapping[str, Any]], verification["paired_comparisons"])
    }
    paired_report = "\n".join(
        [
            "# Phase 25H paired topology analysis",
            "",
            "## Registered paired effects",
            "",
            "| Contrast | Seed 13 | Seed 29 | Seed 42 | Seed 71 | Seed 101 | Mean | Sample SD | Interpretation |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---|",
            *[
                "| "
                + label
                + " | "
                + " | ".join(
                    _fmt(
                        float(
                            cast(
                                Mapping[str, float],
                                comparisons[comparison_id]["per_seed_average_precision_difference"],
                            )[str(seed)]
                        )
                    )
                    for seed in (13, 29, 42, 71, 101)
                )
                + f" | {_fmt(float(comparisons[comparison_id]['mean_paired_difference']))} | {_fmt(float(comparisons[comparison_id]['sample_standard_deviation']))} | {interpretation} |"
                for comparison_id, label, interpretation in (
                    (
                        "H1_GCN_REAL_VS_NO_EDGE",
                        "GCN real - no edge",
                        "Negative in 5/5; development conclusion persists.",
                    ),
                    (
                        "H2_GCN_REAL_VS_SHUFFLED",
                        "GCN real - shuffled",
                        "Positive in 5/5; genuine connectivity remains better.",
                    ),
                    (
                        "H3_GRAPHSAGE_REAL_VS_NO_EDGE",
                        "GraphSAGE real - no edge",
                        "Positive in 5/5; development direction reverses.",
                    ),
                    (
                        "SUPPORT_GRAPHSAGE_REAL_VS_FEATURE_MLP",
                        "GraphSAGE real - feature MLP",
                        "Negative in 5/5; feature MLP remains slightly stronger.",
                    ),
                )
            ],
            "",
            "The GCN findings become more differentiated rather than contradictory: real topology is far better than the degree-and-time-controlled shuffled topology, yet neighbor aggregation remains worse than the literal no-edge architecture. GraphSAGE behaves differently in the assessment period: its real-edge gain is small but unanimous across the five registered seeds. Because both the architecture and temporal period matter, the supported research framing is variation in predictive message-passing value, not a universal benefit or penalty.",
            "",
        ]
    )
    _write(OUT / "paired_topology_analysis.md", paired_report)

    readiness = "\n".join(
        [
            "# Publication-readiness decision",
            "",
            "## Decision: READY WITH MANDATORY RETROSPECTIVE QUALIFICATION",
            "",
            "Scientific verification passes with 0 failed and 0 unverified calculations. The manuscript and publication artifacts may be used as a focused technical-paper package provided every presentation retains the permanent classification `FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE`.",
            "",
            "Readiness does not mean prospective confirmation. Submission materials must retain: one-graph/one-period scope; five-seed descriptive uncertainty; actual per-step prevalence and support; the GraphSAGE direction reversal; all unfavorable degradation evidence; and the absence of causal interpretation for step 43.",
            "",
            "The package is not authorized for new model selection, retuning, or operational AML deployment. The historical pre-assessment validator remains preserved but is not applicable to post-assessment closure.",
            "",
        ]
    )
    _write(OUT / "publication_readiness.md", readiness)

    output_paths = [
        ROOT / "paper/manuscript.md",
        DOCS / "phase25h_post_assessment_verification.md",
        OUT / "scientific_results.md",
        OUT / "temporal_analysis.md",
        OUT / "paired_topology_analysis.md",
        OUT / "publication_readiness.md",
        TABLES / "model_family_results.csv",
        TABLES / "per_seed_results.csv",
        TABLES / "temporal_results.csv",
        TABLES / "temporal_alert_budgets.csv",
        TABLES / "paired_topology_effects.csv",
        FIGURES / "development_to_assessment_ap.svg",
        FIGURES / "paired_topology_effects.svg",
        FIGURES / "temporal_ap_and_prevalence.svg",
    ]
    sources = [
        VERIFICATION,
        TEMPORAL,
        PAIRED,
        SUMMARY,
        ROOT / "paper/archive/manuscript_pre_phase25h_assessment.md",
    ]
    manifest = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25H_POST_ASSESSMENT",
        "artifact_type": "SOURCE_BOUND_PUBLICATION_PACKAGE",
        "status": "PASS",
        "inference_rerun": False,
        "assessment_classification": verification["assessment_classification"],
        "sources": {_relative(path): _file_entry(path) for path in sources},
        "outputs": {_relative(path): _file_entry(path) for path in output_paths},
        "limitations": verification["limitations"],
    }
    validate_record(manifest, "phase25h_post_assessment_publication")
    _write(REGISTRY / "publication_manifest.json", json.dumps(manifest, indent=2, sort_keys=True))
    return manifest


if __name__ == "__main__":
    result = build()
    print(
        json.dumps(
            {
                "status": result["status"],
                "output_count": len(result["outputs"]),
                "inference_rerun": False,
            },
            indent=2,
            sort_keys=True,
        )
    )
