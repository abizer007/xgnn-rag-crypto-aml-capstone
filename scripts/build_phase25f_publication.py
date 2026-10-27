"""Build the Phase 25F validation-evidence publication package.

The builder is intentionally incapable of loading split indices, labels, or test
predictions.  It projects frozen development records, learning curves, and the
Phase 25F freeze receipt into machine-readable evidence, tables, and figures.
"""

from __future__ import annotations

import hashlib
import html
import json
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any, cast

import yaml
from PIL import Image, ImageDraw, ImageFont

from cetra_aml.schema_validation import validate_record

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "evaluation_registry" / "phase25f"
PUBLICATION = ROOT / "publication" / "phase25f"
FIGURES = PUBLICATION / "figures"
TABLES = PUBLICATION / "tables"

SOURCES = {
    "freeze_receipt": REGISTRY / "freeze_receipt.json",
    "phase25b_summary": ROOT / "evaluation_registry" / "phase25b" / "benchmark_summary.json",
    "model_selection": ROOT / "evaluation_registry" / "phase25d" / "model_selection.json",
    "explainability": ROOT / "evaluation_registry" / "phase25e" / "explainability_evidence.json",
    "hgb_trials": ROOT / "evaluation_registry" / "mda_b_development_trials.yaml",
    "split_manifest": ROOT
    / "data_registry"
    / "split_indices"
    / "elliptic"
    / "elliptic_temporal_v1.json",
}

DISPLAY_NAMES = {
    "histogram_gradient_boosting_none": "Histogram gradient boosting",
    "feature_mlp_none": "Feature-only MLP",
    "gcn_real": "GCN — real edges",
    "gcn_no_edge": "GCN — no edges",
    "gcn_shuffled": "GCN — shuffled edges",
    "graphsage_real": "GraphSAGE — real edges",
    "graphsage_no_edge": "GraphSAGE — no edges",
}

COLOURS = {
    "histogram_gradient_boosting_none": "#6b7280",
    "feature_mlp_none": "#0f766e",
    "gcn_real": "#2563eb",
    "gcn_no_edge": "#16a34a",
    "gcn_shuffled": "#dc2626",
    "graphsage_real": "#7c3aed",
    "graphsage_no_edge": "#d97706",
}


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _read_yaml(path: Path) -> Any:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def _write_json(path: Path, value: object) -> None:
    _write(path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def _file_entry(path: Path) -> dict[str, Any]:
    return {"path": _rel(path), "sha256": _sha256(path), "bytes": path.stat().st_size}


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    try:
        return ImageFont.truetype("arial.ttf", size=size)
    except OSError:
        return ImageFont.load_default(size=size)


def _svg(title: str, description: str, body: str, *, height: int = 720) -> str:
    return "\n".join(
        [
            '<?xml version="1.0" encoding="UTF-8"?>',
            (
                '<svg xmlns="http://www.w3.org/2000/svg" role="img" '
                f'aria-labelledby="title desc" viewBox="0 0 1200 {height}">'
            ),
            f'<title id="title">{html.escape(title)}</title>',
            f'<desc id="desc">{html.escape(description)}</desc>',
            "<style>",
            "text{font-family:Arial,sans-serif;fill:#172033}",
            ".title{font-size:30px;font-weight:700}.sub{font-size:17px;fill:#4b5563}",
            ".label{font-size:16px}.small{font-size:14px;fill:#4b5563}",
            ".value{font-size:16px;font-weight:700}.grid{stroke:#d1d5db;stroke-width:1}",
            "</style>",
            f'<rect width="1200" height="{height}" fill="#ffffff"/>',
            f'<text x="55" y="48" class="title">{html.escape(title)}</text>',
            f'<text x="55" y="78" class="sub">{html.escape(description)}</text>',
            body,
            "</svg>",
            "",
        ]
    )


def _png_canvas(
    title: str, subtitle: str, *, height: int = 900
) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    image = Image.new("RGB", (1600, height), "white")
    draw = ImageDraw.Draw(image)
    draw.text((55, 35), title, fill="#172033", font=_font(34))
    draw.text((55, 83), subtitle, fill="#4b5563", font=_font(21))
    return image, draw


def _save_png(image: Image.Image, name: str) -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    image.save(FIGURES / f"{name}.png", optimize=True)


def _mean_sd(values: list[float]) -> tuple[float, float | None]:
    return statistics.mean(values), statistics.stdev(values) if len(values) > 1 else None


def _neural_runs(receipt: dict[str, Any]) -> list[dict[str, Any]]:
    runs: list[dict[str, Any]] = []
    for selected in receipt["selected_models"]:
        if selected["architecture"] == "histogram_gradient_boosting":
            continue
        source = ROOT / selected["source_record"]["path"]
        if _sha256(source) != selected["source_record"]["sha256"]:
            raise ValueError(f"source record drift: {source}")
        record = cast(dict[str, Any], _read_json(source))
        if record.get("test_partition_accessed") is not False:
            raise ValueError(f"non-development record rejected: {source}")
        validation = record["metrics"]["validation"]
        learning_curve = ROOT / record["artifacts"]["learning_curve"]["path"]
        if _sha256(learning_curve) != record["artifacts"]["learning_curve"]["sha256"]:
            raise ValueError(f"learning curve drift: {learning_curve}")
        runs.append(
            {
                "model_key": selected["model_key"],
                "display_name": DISPLAY_NAMES[selected["model_key"]],
                "seed": selected["seed"],
                "experiment_id": selected["experiment_id"],
                "validation_average_precision": validation["average_precision"],
                "validation_roc_auc": validation["roc_auc"],
                "best_epoch": record["training"]["best_epoch"],
                "stopped_epoch": record["training"]["stopped_epoch"],
                "maximum_epochs": record["training"]["maximum_epochs"],
                "training_seconds": record["training"]["training_seconds"],
                "parameter_count": record["model"].get("parameter_count"),
                "source_record": _file_entry(source),
                "learning_curve": _file_entry(learning_curve),
            }
        )
    if len(runs) != 30:
        raise ValueError(f"expected 30 neural development records, found {len(runs)}")
    return runs


def _hgb_run(receipt: dict[str, Any]) -> dict[str, Any]:
    selected = next(
        item
        for item in receipt["selected_models"]
        if item["architecture"] == "histogram_gradient_boosting"
    )
    registry = cast(dict[str, Any], _read_yaml(SOURCES["hgb_trials"]))
    trials = cast(list[dict[str, Any]], registry["trials"])
    trial_id = "mda-b-dev-elliptic-feature_baseline-elliptic_temporal_v1-c1-s42-4a49d2ca99"
    matches = [item for item in trials if item.get("trial_id") == trial_id]
    if len(matches) != 1:
        raise ValueError("frozen HGB development trial is unavailable or ambiguous")
    metrics = matches[0]["validation_metrics"]
    return {
        "model_key": selected["model_key"],
        "display_name": DISPLAY_NAMES[selected["model_key"]],
        "seed": None,
        "experiment_id": selected["experiment_id"],
        "validation_average_precision": metrics["illicit_pr_auc"],
        "validation_roc_auc": metrics["roc_auc"],
        "best_epoch": None,
        "stopped_epoch": None,
        "maximum_epochs": None,
        "training_seconds": None,
        "parameter_count": None,
        "source_record": _file_entry(SOURCES["hgb_trials"]),
        "learning_curve": None,
    }


def _aggregate(runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for run in runs:
        grouped[run["model_key"]].append(run)
    output: list[dict[str, Any]] = []
    for key in DISPLAY_NAMES:
        group = grouped[key]
        ap_mean, ap_sd = _mean_sd([float(item["validation_average_precision"]) for item in group])
        roc_mean, roc_sd = _mean_sd([float(item["validation_roc_auc"]) for item in group])
        output.append(
            {
                "model_key": key,
                "display_name": DISPLAY_NAMES[key],
                "run_count": len(group),
                "seeds": [item["seed"] for item in group],
                "validation_average_precision_mean": ap_mean,
                "validation_average_precision_sample_sd": ap_sd,
                "validation_roc_auc_mean": roc_mean,
                "validation_roc_auc_sample_sd": roc_sd,
            }
        )
    return output


def _paired(runs: list[dict[str, Any]], left: str, right: str) -> dict[str, Any]:
    by_key_seed = {(run["model_key"], run["seed"]): run for run in runs}
    seeds = [13, 29, 42, 71, 101]
    per_seed = {
        str(seed): (
            by_key_seed[(left, seed)]["validation_average_precision"]
            - by_key_seed[(right, seed)]["validation_average_precision"]
        )
        for seed in seeds
    }
    mean, sd = _mean_sd(list(per_seed.values()))
    return {
        "left": left,
        "right": right,
        "direction": "left_minus_right",
        "per_seed": per_seed,
        "mean": mean,
        "sample_sd": sd,
        "limitation": "five_seed_descriptive_effect_not_independent_dataset_inference",
    }


def _framework_figure() -> None:
    boxes = [
        (55, 160, 240, 120, "Immutable split", "Train 1-34\nValidation 35-41"),
        (355, 160, 240, 120, "Frozen models", "1 HGB + 30 neural\n31 checkpoints"),
        (655, 160, 240, 120, "Controls", "real / no-edge /\nshuffled topology"),
        (955, 160, 190, 120, "Evidence", "ranking, temporal,\nexplanations"),
    ]
    parts: list[str] = []
    for x, y, width, height, heading, detail in boxes:
        parts.append(
            f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="14" '
            'fill="#eef2ff" stroke="#4338ca" stroke-width="2"/>'
        )
        parts.append(f'<text x="{x + 18}" y="{y + 36}" class="value">{heading}</text>')
        for index, line in enumerate(detail.split("\n")):
            parts.append(
                f'<text x="{x + 18}" y="{y + 70 + 24 * index}" class="small">{line}</text>'
            )
    for x in (295, 595, 895):
        parts.append(f'<path d="M{x} 220 H{x + 45}" stroke="#4338ca" stroke-width="3"/>')
        parts.append(f'<path d="M{x + 45} 220 l-10 -7 v14 z" fill="#4338ca"/>')
    parts.extend(
        [
            '<rect x="220" y="390" width="760" height="120" rx="14" fill="#fff7ed" stroke="#c2410c" stroke-width="2"/>',
            '<text x="250" y="430" class="value">Authorization gate</text>',
            '<text x="250" y="465" class="label">Steps 42-49 remain locked; no Phase 25F result exists until owner authorization.</text>',
            '<text x="250" y="492" class="small">Historical exposure is disclosed, so any later assessment is retrospective—not pristine prospective evidence.</text>',
        ]
    )
    name = "figure1_framework"
    _write(
        FIGURES / f"{name}.svg",
        _svg(
            "Evaluation framework and evidence boundary",
            "A frozen development-evidence pipeline terminates at an authorization gate before the retrospective test partition.",
            "\n".join(parts),
        ),
    )
    image, draw = _png_canvas(
        "Evaluation framework and evidence boundary",
        "Frozen development evidence; locked assessment requires explicit owner authorization",
    )
    for x, heading, detail in [
        (55, "Immutable split", "Train 1-34\nValidation 35-41"),
        (430, "Frozen models", "1 HGB + 30 neural"),
        (805, "Topology controls", "real / no-edge / shuffled"),
        (1180, "Evidence", "ranking / time / XAI"),
    ]:
        draw.rounded_rectangle(
            (x, 190, x + 310, 360), 14, fill="#eef2ff", outline="#4338ca", width=3
        )
        draw.text((x + 20, 215), heading, fill="#172033", font=_font(24))
        draw.multiline_text((x + 20, 270), detail, fill="#4b5563", font=_font(20), spacing=8)
    draw.rounded_rectangle((220, 515, 1380, 700), 14, fill="#fff7ed", outline="#c2410c", width=3)
    draw.text((250, 545), "Authorization gate", fill="#9a3412", font=_font(28))
    draw.text(
        (250, 605),
        "Steps 42-49 remain locked. Any later assessment is retrospectively classified.",
        fill="#172033",
        font=_font(22),
    )
    _save_png(image, name)


def _bar_figure(aggregates: list[dict[str, Any]]) -> None:
    left, top, width = 370, 135, 700
    minimum, maximum = 0.50, 0.95
    parts: list[str] = []
    for tick in [0.5, 0.6, 0.7, 0.8, 0.9]:
        x = left + (tick - minimum) / (maximum - minimum) * width
        parts.append(f'<line x1="{x}" y1="115" x2="{x}" y2="650" class="grid"/>')
        parts.append(f'<text x="{x - 15}" y="680" class="small">{tick:.1f}</text>')
    for index, item in enumerate(aggregates):
        y = top + index * 70
        value = float(item["validation_average_precision_mean"])
        bar = (value - minimum) / (maximum - minimum) * width
        parts.append(
            f'<text x="55" y="{y + 26}" class="label">{html.escape(item["display_name"])}</text>'
        )
        parts.append(
            f'<rect x="{left}" y="{y}" width="{bar:.2f}" height="36" rx="5" '
            f'fill="{COLOURS[item["model_key"]]}"/>'
        )
        parts.append(f'<text x="{left + bar + 10}" y="{y + 25}" class="value">{value:.4f}</text>')
    name = "figure3_validation_model_comparison"
    subtitle = "Mean validation average precision; HGB is one deterministic fit and neural families use five seeds."
    _write(
        FIGURES / f"{name}.svg", _svg("Development model comparison", subtitle, "\n".join(parts))
    )
    image, draw = _png_canvas("Development model comparison", subtitle)
    p_left, p_width = 500, 870
    for index, item in enumerate(aggregates):
        y = 160 + index * 90
        value = float(item["validation_average_precision_mean"])
        draw.text((55, y + 10), item["display_name"], fill="#172033", font=_font(20))
        draw.rounded_rectangle(
            (p_left, y, p_left + (value - minimum) / (maximum - minimum) * p_width, y + 48),
            5,
            fill=COLOURS[item["model_key"]],
        )
        draw.text(
            (p_left + (value - minimum) / (maximum - minimum) * p_width + 10, y + 10),
            f"{value:.4f}",
            fill="#172033",
            font=_font(20),
        )
    _save_png(image, name)


def _paired_figure(paired: list[dict[str, Any]]) -> None:
    parts: list[str] = [
        '<line x1="600" y1="120" x2="600" y2="610" stroke="#111827" stroke-width="2"/>'
    ]
    scale = 1500.0
    for index, item in enumerate(paired):
        y = 155 + index * 130
        mean = float(item["mean"])
        x = 600 + mean * scale
        colour = "#15803d" if mean > 0 else "#b91c1c"
        parts.extend(
            [
                f'<text x="55" y="{y}" class="label">{html.escape(item["label"])}</text>',
                f'<line x1="600" y1="{y + 26}" x2="{x}" y2="{y + 26}" stroke="{colour}" stroke-width="10"/>',
                f'<circle cx="{x}" cy="{y + 26}" r="10" fill="{colour}"/>',
                f'<text x="{x + (14 if mean >= 0 else -100)}" y="{y + 32}" class="value">{mean:+.4f}</text>',
            ]
        )
    name = "figure4_paired_topology_effects"
    subtitle = "Matched-seed validation AP differences; positive values favor the real-edge model."
    _write(FIGURES / f"{name}.svg", _svg("Paired topology effects", subtitle, "\n".join(parts)))
    image, draw = _png_canvas("Paired topology effects", subtitle)
    center, scale_png = 800, 1900
    draw.line((center, 145, center, 730), fill="#111827", width=3)
    for index, item in enumerate(paired):
        y = 185 + index * 155
        mean = float(item["mean"])
        x = center + int(mean * scale_png)
        colour = "#15803d" if mean > 0 else "#b91c1c"
        draw.text((55, y - 16), item["label"], fill="#172033", font=_font(20))
        draw.line((center, y + 35, x, y + 35), fill=colour, width=14)
        draw.ellipse((x - 10, y + 25, x + 10, y + 45), fill=colour)
        draw.text(
            (x + 18 if mean >= 0 else x - 120, y + 20), f"{mean:+.4f}", fill=colour, font=_font(21)
        )
    _save_png(image, name)


def _convergence_figure(runs: list[dict[str, Any]]) -> None:
    chosen: dict[str, dict[str, Any]] = {}
    for run in runs:
        if run["seed"] == 42 and run["model_key"] in {
            "feature_mlp_none",
            "gcn_real",
            "gcn_no_edge",
            "graphsage_real",
            "graphsage_no_edge",
        }:
            chosen[run["model_key"]] = run
    parts: list[str] = []
    series: dict[str, list[tuple[int, float]]] = {}
    for key, run in chosen.items():
        curve = cast(list[dict[str, Any]], _read_json(ROOT / run["learning_curve"]["path"]))
        points = [
            (int(item["epoch"]), float(item["validation_average_precision"])) for item in curve
        ]
        series[key] = points
        coords = []
        for epoch, value in points:
            x = 90 + epoch / 200 * 1020
            y = 620 - (value - 0.45) / 0.50 * 480
            coords.append(f"{x:.1f},{y:.1f}")
        parts.append(
            f'<polyline points="{" ".join(coords)}" fill="none" stroke="{COLOURS[key]}" stroke-width="3" opacity="0.9"/>'
        )
    for tick in range(0, 201, 50):
        x = 90 + tick / 200 * 1020
        parts.append(f'<line x1="{x}" y1="130" x2="{x}" y2="620" class="grid"/>')
        parts.append(f'<text x="{x - 10}" y="650" class="small">{tick}</text>')
    for index, key in enumerate(series):
        parts.append(
            f'<rect x="{90 + index * 215}" y="675" width="20" height="5" fill="{COLOURS[key]}"/>'
        )
        parts.append(
            f'<text x="{118 + index * 215}" y="682" class="small">{html.escape(DISPLAY_NAMES[key])}</text>'
        )
    name = "figure2_convergence_curves"
    subtitle = (
        "Registered seed-42 validation AP traces; curves end at each run's recorded stopping epoch."
    )
    _write(
        FIGURES / f"{name}.svg",
        _svg("Convergence-controlled comparison", subtitle, "\n".join(parts), height=730),
    )
    image, draw = _png_canvas("Convergence-controlled comparison", subtitle)
    plot = (110, 150, 1490, 720)
    draw.rectangle(plot, outline="#d1d5db", width=2)
    for key, points in series.items():
        coords = [
            (
                110 + int(epoch / 200 * 1380),
                720 - int((value - 0.45) / 0.50 * 570),
            )
            for epoch, value in points
        ]
        if len(coords) > 1:
            draw.line(coords, fill=COLOURS[key], width=4)
    for index, key in enumerate(series):
        x = 110 + index * 290
        draw.line((x, 785, x + 35, 785), fill=COLOURS[key], width=6)
        draw.text((x + 45, 770), DISPLAY_NAMES[key], fill="#172033", font=_font(16))
    _save_png(image, name)


def _temporal_figure(split: dict[str, Any]) -> None:
    spans = [
        (1, 34, "Training", split["counts"]["train"]["rows"], "#0f766e"),
        (35, 41, "Validation", split["counts"]["validation"]["rows"], "#d97706"),
        (42, 49, "Locked assessment", split["counts"]["test"]["rows"], "#9ca3af"),
    ]
    parts: list[str] = []
    for start, end, label, rows, colour in spans:
        x = 75 + (start - 1) / 49 * 1050
        width = (end - start + 1) / 49 * 1050
        parts.append(
            f'<rect x="{x}" y="210" width="{width}" height="150" rx="8" fill="{colour}" opacity="0.88"/>'
        )
        parts.append(
            f'<text x="{x + 14}" y="255" fill="#ffffff" style="font-size:19px;font-weight:700">{label}</text>'
        )
        parts.append(
            f'<text x="{x + 14}" y="292" fill="#ffffff" style="font-size:16px">steps {start}-{end}</text>'
        )
        parts.append(
            f'<text x="{x + 14}" y="325" fill="#ffffff" style="font-size:16px">{rows:,} labeled rows</text>'
        )
    parts.extend(
        [
            '<text x="75" y="430" class="label">Final temporal AP/ROC-AUC: PENDING OWNER AUTHORIZATION</text>',
            '<text x="75" y="470" class="small">No step-42-49 Phase 25F predictions, metrics, or per-step performance values are present.</text>',
            '<text x="75" y="515" class="small">Step 43 is a historically motivated analysis boundary, not a proven causal regime change.</text>',
        ]
    )
    name = "figure5_temporal_scope_pending"
    subtitle = "Partition boundaries and aggregate label counts from the immutable manifest; performance is intentionally absent for steps 42-49."
    _write(FIGURES / f"{name}.svg", _svg("Temporal evaluation scope", subtitle, "\n".join(parts)))
    image, draw = _png_canvas("Temporal evaluation scope", subtitle)
    for start, end, label, rows, colour in spans:
        x = 70 + int((start - 1) / 49 * 1460)
        width = int((end - start + 1) / 49 * 1460)
        draw.rounded_rectangle((x, 220, x + width, 450), 10, fill=colour)
        draw.text((x + 15, 255), label, fill="white", font=_font(23))
        draw.text((x + 15, 310), f"steps {start}-{end}", fill="white", font=_font(19))
        draw.text((x + 15, 355), f"{rows:,} labeled rows", fill="white", font=_font(18))
    draw.text(
        (70, 540),
        "Final temporal metrics: PENDING OWNER AUTHORIZATION",
        fill="#9a3412",
        font=_font(28),
    )
    draw.text(
        (70, 610),
        "No Phase 25F predictions or performance values exist for steps 42-49.",
        fill="#172033",
        font=_font(22),
    )
    _save_png(image, name)


def _explanation_figure(explanation: dict[str, Any]) -> None:
    payload = explanation["payload"]
    values = [
        ("Deletion fidelity", payload["recomputed"]["deletion_fidelity_mean"], "#7c3aed"),
        ("Random deletion", payload["recomputed"]["random_deletion_fidelity_mean"], "#9ca3af"),
        ("Advantage", payload["recomputed"]["deletion_fidelity_advantage_over_random"], "#0f766e"),
    ]
    parts: list[str] = []
    for index, (label, value, colour) in enumerate(values):
        y = 160 + index * 105
        parts.append(f'<text x="55" y="{y + 27}" class="label">{label}</text>')
        parts.append(
            f'<rect x="310" y="{y}" width="{value * 7000:.1f}" height="42" rx="5" fill="{colour}"/>'
        )
        parts.append(
            f'<text x="{330 + value * 7000:.1f}" y="{y + 28}" class="value">{value:.4f}</text>'
        )
    parts.extend(
        [
            '<text x="55" y="525" class="label">Positive case-level advantage: 2 / 20; exactly zero: 18 / 20</text>',
            '<text x="55" y="565" class="small">Interpretation: checkpoint sensitivity, not a causal or investigator-validated laundering explanation.</text>',
        ]
    )
    name = "figure6_explanation_sensitivity"
    subtitle = "Registered 20-case GraphSAGE occlusion evidence; aggregate advantage is concentrated in two cases."
    _write(
        FIGURES / f"{name}.svg", _svg("Bounded explanation evidence", subtitle, "\n".join(parts))
    )
    image, draw = _png_canvas("Bounded explanation evidence", subtitle)
    for index, (label, value, colour) in enumerate(values):
        y = 185 + index * 120
        draw.text((55, y + 10), label, fill="#172033", font=_font(21))
        draw.rounded_rectangle((410, y, 410 + int(value * 9500), y + 55), 6, fill=colour)
        draw.text((430 + int(value * 9500), y + 12), f"{value:.4f}", fill="#172033", font=_font(20))
    draw.text(
        (55, 610),
        "Positive advantage: 2/20 cases; zero: 18/20 cases",
        fill="#172033",
        font=_font(25),
    )
    draw.text(
        (55, 675),
        "Model sensitivity—not causal or investigator-validated explanation.",
        fill="#9a3412",
        font=_font(22),
    )
    _save_png(image, name)


def _tables(evidence: dict[str, Any]) -> None:
    split = evidence["protocol_scope"]["split"]
    _write(
        TABLES / "table1_dataset_protocol.md",
        "# Dataset and protocol\n\n"
        "| Item | Frozen value |\n"
        "|---|---|\n"
        "| Dataset/view | Elliptic transaction nodes |\n"
        "| Features | 93 source-local features; ID, time, and aggregate features excluded |\n"
        f"| Train | steps 1-34; {split['train']['rows']:,} labeled, "
        f"{split['train']['positive']:,} illicit |\n"
        f"| Validation | steps 35-41; {split['validation']['rows']:,} labeled, "
        f"{split['validation']['positive']:,} illicit |\n"
        f"| Locked assessment | steps 42-49; {split['test']['rows']:,} labeled, "
        f"{split['test']['positive']:,} illicit |\n"
        "| Primary metric | Average precision |\n"
        "| Test status | Not accessed by Phase 25F; owner authorization required |\n",
    )
    rows = [
        "# Validation model comparison\n",
        "| Model | Fits | AP mean | AP sample SD | ROC-AUC mean | ROC-AUC sample SD |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for item in evidence["aggregates"]:
        ap_sd = (
            "—"
            if item["validation_average_precision_sample_sd"] is None
            else f"{item['validation_average_precision_sample_sd']:.6f}"
        )
        roc_sd = (
            "—"
            if item["validation_roc_auc_sample_sd"] is None
            else f"{item['validation_roc_auc_sample_sd']:.6f}"
        )
        rows.append(
            f"| {item['display_name']} | {item['run_count']} | {item['validation_average_precision_mean']:.6f} | {ap_sd} | {item['validation_roc_auc_mean']:.6f} | {roc_sd} |"
        )
    rows.append(
        "\nHGB is one deterministic frozen fit; its dash is not zero variance. Neural summaries use matched seeds 13, 29, 42, 71, and 101.\n"
    )
    _write(TABLES / "table2_validation_model_comparison.md", "\n".join(rows))
    rows = [
        "# Paired topology interventions\n",
        "| Contrast (left - right) | Mean AP difference | Sample SD | Interpretation |",
        "|---|---:|---:|---|",
    ]
    for item in evidence["paired_effects"]:
        interpretation = "real edges higher" if item["mean"] > 0 else "real edges lower"
        rows.append(
            f"| {item['label']} | {item['mean']:+.6f} | {item['sample_sd']:.6f} | {interpretation} |"
        )
    rows.append(
        "\nThese are descriptive five-seed matched effects, not independent-dataset confidence statements.\n"
    )
    _write(TABLES / "table3_topology_interventions.md", "\n".join(rows))
    rows = [
        "# Convergence audit\n",
        "| Model | Seed | Best epoch | Stopped epoch | Ceiling |",
        "|---|---:|---:|---:|---:|",
    ]
    for run in evidence["runs"]:
        if run["seed"] is not None:
            rows.append(
                f"| {run['display_name']} | {run['seed']} | {run['best_epoch']} | {run['stopped_epoch']} | {run['maximum_epochs']} |"
            )
    _write(TABLES / "table4_convergence.md", "\n".join(rows) + "\n")
    _write(
        TABLES / "table5_final_assessment_status.md",
        "# Final assessment status\n\n"
        "| Field | Status |\n"
        "|---|---|\n"
        "| Assessment class | `FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE` |\n"
        "| Owner authorization | PENDING |\n"
        "| Phase 25F test partition access | NO |\n"
        "| Test predictions | NOT GENERATED |\n"
        "| Test metrics | NOT AVAILABLE |\n"
        "| Temporal step 42-49 performance | NOT AVAILABLE |\n"
        "| Permitted claim | Development validation evidence only |\n",
    )


def _bibliography() -> list[dict[str, str]]:
    return [
        {
            "id": "weber2019",
            "citation": "Weber et al. (2019). Anti-Money Laundering in Bitcoin: Experimenting with Graph Convolutional Networks for Financial Forensics.",
            "url": "https://arxiv.org/abs/1908.02591",
            "role": "Elliptic benchmark and temporal evaluation precedent",
        },
        {
            "id": "bellei2024",
            "citation": "Bellei et al. (2024). The Shape of Money Laundering: Subgraph Representation Learning on the Blockchain with the Elliptic2 Dataset.",
            "url": "https://arxiv.org/abs/2404.19109",
            "role": "Elliptic2 subgraph task and laundering-shape motivation",
        },
        {
            "id": "errica2020",
            "citation": "Errica et al. (2020). A Fair Comparison of Graph Neural Networks for Graph Classification.",
            "url": "https://openreview.net/forum?id=HygDF6NFPB",
            "role": "Controlled model comparison",
        },
        {
            "id": "grinsztajn2022",
            "citation": "Grinsztajn, Oyallon, and Varoquaux (2022). Why do tree-based models still outperform deep learning on typical tabular data?",
            "url": "https://proceedings.neurips.cc/paper_files/paper/2022/hash/0378c7692da36807bdec87ab043cdadc-Abstract-Datasets_and_Benchmarks.html",
            "role": "Strong tabular-baseline motivation",
        },
        {
            "id": "kipf2017",
            "citation": "Kipf and Welling (2017). Semi-Supervised Classification with Graph Convolutional Networks.",
            "url": "https://openreview.net/forum?id=SJU4ayYgl",
            "role": "GCN architecture",
        },
        {
            "id": "hamilton2017",
            "citation": "Hamilton, Ying, and Leskovec (2017). Inductive Representation Learning on Large Graphs.",
            "url": "https://proceedings.neurips.cc/paper/2017/hash/5dd9db5e033da9c6fb5ba837a7ebea9-Abstract.html",
            "role": "GraphSAGE architecture",
        },
        {
            "id": "ying2019",
            "citation": "Ying et al. (2019). GNNExplainer: Generating Explanations for Graph Neural Networks.",
            "url": "https://proceedings.neurips.cc/paper/2019/hash/d80b7040b773199015de6d3b4293c8ff-Abstract.html",
            "role": "Graph explanation precedent",
        },
        {
            "id": "rossi2020",
            "citation": "Rossi et al. (2020). Temporal Graph Networks for Deep Learning on Dynamic Graphs.",
            "url": "https://arxiv.org/abs/2006.10637",
            "role": "Temporal graph learning",
        },
        {
            "id": "xu2020",
            "citation": "Xu et al. (2020). Inductive Representation Learning on Temporal Graphs.",
            "url": "https://openreview.net/forum?id=rJeW1yHYwH",
            "role": "Temporal graph attention",
        },
        {
            "id": "hu2020",
            "citation": "Hu et al. (2020). Open Graph Benchmark: Datasets for Machine Learning on Graphs.",
            "url": "https://proceedings.neurips.cc/paper/2020/hash/fb60d411a5c5b72b2e7d3527cfc84fd0-Abstract.html",
            "role": "Reproducible graph evaluation",
        },
        {
            "id": "davis2006",
            "citation": "Davis and Goadrich (2006). The Relationship Between Precision-Recall and ROC Curves.",
            "url": "https://dl.acm.org/doi/10.1145/1143844.1143874",
            "role": "Imbalanced ranking metrics",
        },
        {
            "id": "guo2017",
            "citation": "Guo et al. (2017). On Calibration of Modern Neural Networks.",
            "url": "https://proceedings.mlr.press/v70/guo17a.html",
            "role": "Probability calibration",
        },
        {
            "id": "demsar2006",
            "citation": "Demšar (2006). Statistical Comparisons of Classifiers over Multiple Data Sets.",
            "url": "https://www.jmlr.org/papers/v7/demsar06a.html",
            "role": "Limits of classifier comparison on one dataset",
        },
        {
            "id": "lin2017",
            "citation": "Lin et al. (2017). Focal Loss for Dense Object Detection.",
            "url": "https://openaccess.thecvf.com/content_ICCV_2017/html/Lin_Focal_Loss_for_ICCV_2017_paper.html",
            "role": "Imbalance-aware loss precedent",
        },
        {
            "id": "cui2019",
            "citation": "Cui et al. (2019). Class-Balanced Loss Based on Effective Number of Samples.",
            "url": "https://openaccess.thecvf.com/content_CVPR_2019/html/Cui_Class-Balanced_Loss_Based_on_Effective_Number_of_Samples_CVPR_2019_paper.html",
            "role": "Effective-number weighting",
        },
    ]


def build() -> dict[str, Any]:
    """Build Phase 25F development evidence without touching the test partition."""
    receipt = cast(dict[str, Any], _read_json(SOURCES["freeze_receipt"]))
    if receipt["authorization"]["test_partition_opened_by_phase25f"] is not False:
        raise ValueError("Phase 25F test-access invariant violated")
    neural = _neural_runs(receipt)
    runs = [_hgb_run(receipt), *neural]
    aggregates = _aggregate(runs)
    p25b = cast(dict[str, Any], _read_json(SOURCES["phase25b_summary"]))
    paired = [
        {
            "label": "GCN real - no-edge",
            **p25b["paired_effects"]["real_minus_no_edge"],
        },
        {
            "label": "GCN real - shuffled",
            **p25b["paired_effects"]["real_minus_shuffled"],
        },
        {
            "label": "GraphSAGE real - no-edge",
            **_paired(neural, "graphsage_real", "graphsage_no_edge"),
        },
        {
            "label": "GraphSAGE real - feature MLP",
            **_paired(neural, "graphsage_real", "feature_mlp_none"),
        },
    ]
    split = cast(dict[str, Any], _read_json(SOURCES["split_manifest"]))
    evidence = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25F",
        "evidence_classification": "DEVELOPMENT_VALIDATION_ONLY_FINAL_ASSESSMENT_PENDING_AUTHORIZATION",
        "assessment_classification": receipt["assessment_classification"],
        "test_partition_accessed": False,
        "owner_authorization_present": False,
        "protocol_scope": {
            "feature_view": "STRICT_SOURCE_LOCAL_93",
            "primary_metric": "average_precision",
            "split": split["counts"],
            "time_steps": {"train": [1, 34], "validation": [35, 41], "locked_test": [42, 49]},
        },
        "runs": runs,
        "aggregates": aggregates,
        "paired_effects": paired,
        "limitations": [
            "one public transaction graph and one temporal split",
            "five neural seeds are not independent dataset replications",
            "validation was used for checkpoint and threshold selection",
            "historical test exposure prevents a pristine prospective claim",
            "Phase 25F has not accessed the locked assessment partition",
        ],
    }
    validate_record(evidence, "phase25f_development_evidence")
    _write_json(REGISTRY / "development_evidence.json", evidence)
    claims = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25F",
        "test_partition_accessed": False,
        "claims": [
            {
                "claim_id": "P25F-VALIDATION-FEATURE-RANKING",
                "classification": "SUPPORTED_ON_FROZEN_DEVELOPMENT_VALIDATION",
                "statement": "The evaluated feature-only families rank above both real-edge GNN families in mean validation AP.",
                "evidence": ["development_evidence.json#/aggregates"],
                "limitations": ["not final test evidence", "architecture and dataset specific"],
            },
            {
                "claim_id": "P25F-GCN-TOPOLOGY-MIXED",
                "classification": "SUPPORTED_MIXED_TOPOLOGY_EFFECT",
                "statement": "Real GCN edges improve on shuffled edges but reduce AP relative to literal no-edge GCN under matched seeds.",
                "evidence": [
                    "development_evidence.json#/paired_effects/0",
                    "development_evidence.json#/paired_effects/1",
                ],
                "limitations": ["descriptive five-seed effects"],
            },
            {
                "claim_id": "P25F-GRAPHSAGE-TOPOLOGY-HARM",
                "classification": "SUPPORTED_ON_FROZEN_DEVELOPMENT_VALIDATION",
                "statement": "Real-edge GraphSAGE underperforms its matched no-edge control in mean validation AP.",
                "evidence": ["development_evidence.json#/paired_effects/2"],
                "limitations": ["one graph and one split"],
            },
            {
                "claim_id": "P25F-CONVERGENCE",
                "classification": "AUDITED_NOT_UNIFORMLY_FULLY_CONVERGED",
                "statement": "All neural runs used a 200-epoch ceiling and patience policy; several best epochs occur near the ceiling, so convergence remains a limitation rather than an assumed fact.",
                "evidence": ["development_evidence.json#/runs"],
                "limitations": ["early stopping is validation coupled"],
            },
            {
                "claim_id": "P25F-EXPLANATION",
                "classification": "BOUNDED_MODEL_SENSITIVITY_EVIDENCE",
                "statement": "The registered graph occlusion advantage is small and concentrated in two of twenty cases.",
                "evidence": ["../phase25e/explainability_evidence.json#/payload"],
                "limitations": ["not causal", "not investigator validated"],
            },
            {
                "claim_id": "P25F-FINAL-ASSESSMENT",
                "classification": "PENDING_PROJECT_OWNER_AUTHORIZATION",
                "statement": "No Phase 25F test metrics or final temporal results exist.",
                "evidence": ["freeze_receipt.json#/authorization"],
                "limitations": ["historical test exposure disclosed"],
            },
        ],
    }
    validate_record(claims, "phase25f_claims")
    _write_json(REGISTRY / "claim_to_evidence.json", claims)
    _write_json(
        REGISTRY / "bibliography.json", {"schema_version": "1.0.0", "references": _bibliography()}
    )

    _framework_figure()
    _convergence_figure(neural)
    _bar_figure(aggregates)
    _paired_figure(paired)
    _temporal_figure(split)
    explanation = cast(dict[str, Any], _read_json(SOURCES["explainability"]))
    _explanation_figure(explanation)
    _tables(evidence)

    output_paths = [
        REGISTRY / "development_evidence.json",
        REGISTRY / "claim_to_evidence.json",
        REGISTRY / "bibliography.json",
        PUBLICATION / "README.md",
        PUBLICATION / "references.bib",
        PUBLICATION / "supplement.md",
        *sorted(FIGURES.glob("figure*.svg")),
        *sorted(FIGURES.glob("figure*.png")),
        *sorted(TABLES.glob("table*.md")),
    ]
    inputs = {_rel(path): _file_entry(path) for path in SOURCES.values()}
    for run in neural:
        source = ROOT / run["source_record"]["path"]
        curve = ROOT / run["learning_curve"]["path"]
        inputs[f"run:{run['experiment_id']}"] = _file_entry(source)
        inputs[f"curve:{run['experiment_id']}"] = _file_entry(curve)
    manifest = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25F",
        "builder": _file_entry(Path(__file__).resolve()),
        "test_partition_accessed": False,
        "inputs": inputs,
        "outputs": {_rel(path): _file_entry(path) for path in output_paths},
    }
    validate_record(manifest, "phase25f_publication_manifest")
    _write_json(REGISTRY / "publication_manifest.json", manifest)
    return manifest


if __name__ == "__main__":
    result = build()
    print(
        json.dumps(
            {
                "status": "PASS",
                "test_partition_accessed": False,
                "output_count": len(result["outputs"]),
            },
            indent=2,
            sort_keys=True,
        )
    )
