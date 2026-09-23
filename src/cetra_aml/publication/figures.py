"""Deterministic offline SVG/Pillow publication renderer using bound figure data."""

from __future__ import annotations

import html
import io
import textwrap

from PIL import Image, ImageDraw, ImageFont

from .contracts import Asset, Sources, literal
from .tables import EV, SEEDS, projection


def figure_assets(s: Sources, tables: list[Asset]) -> list[Asset]:
    """Select evidence series; no plot contains hand-entered scientific values."""
    lookup = {t.id: t for t in tables}
    figures = []
    for dataset in ["elliptic", "ethereum_fraud"]:
        figures.append(
            Asset(
                "five_seed_" + dataset,
                "Five-seed AP / " + dataset,
                [r for r in lookup["five_seed"].rows if r["dataset"]["value"] == dataset],
                SEEDS,
                "P187",
            )
        )
    for dataset in ["elliptic", "amlsim"]:
        figures.append(
            Asset(
                "temporal_" + dataset,
                "Random / temporal AP: " + dataset,
                [r for r in lookup["temporal"].rows if r["dataset"]["value"] == dataset],
                "Open squares: random split; filled circles: temporal split. Different evaluation populations; descriptive comparison, not causal. "
                + ("CONTROLLED_SYNTHETIC" if dataset == "amlsim" else "REAL_BITCOIN"),
                "P187",
            )
        )
    figures.append(
        Asset(
            "component_deltas",
            "Variant minus parent AP / AMLSim",
            lookup["component_value"].rows,
            "CONTROLLED_SYNTHETIC. Whiskers are seed SD, not CI. " + SEEDS,
            "P187",
        )
    )
    path = EV + "phase22_seed_results.json"
    rows = []
    for i, r in enumerate(s.read(path)["studies"]):
        if r["model"] in {"gcn", "graphsage", "gat", "gin", "skip_gcn"}:
            row = projection(
                s, path, f"/studies/{i}", {"model": "model", "mean_AP": "mean", "SD": "std"}
            )
            row["evidence_class"] = literal("CONTROLLED_SYNTHETIC")
            rows.append(row)
    figures.append(
        Asset(
            "architecture",
            "Architecture benchmark / AMLSim",
            rows,
            "CONTROLLED_SYNTHETIC. Points = mean AP; whiskers = seed SD, not CI. No universal GNN claim. "
            + SEEDS,
            "P187",
        )
    )
    path = EV + "phase22_p173.json"
    rows = []
    for i, _ in enumerate(s.read(path)["results"][0]["pairs"]):
        row = projection(
            s,
            path,
            f"/results/0/pairs/{i}",
            {
                "seed": "seed",
                "parent_AP": "parent_metrics/illicit_pr_auc",
                "variant_AP": "variant_metrics/illicit_pr_auc",
            },
        )
        row["evidence_class"] = literal("CONTROLLED_SYNTHETIC")
        rows.append(row)
    figures.append(
        Asset(
            "imbalance",
            "Weighted BCE off / on: AMLSim",
            rows,
            "CONTROLLED_SYNTHETIC; fixed historical Phase7 backbone, not independently pretrained backbones. Historical test exposure. Open squares: off; filled circles: on.",
            "P187",
        )
    )
    figures.append(
        Asset(
            "calibration",
            "Aggregate Brier / ECE before and after",
            lookup["calibration"].rows,
            "No calibration bins reconstructed. Open squares: raw; filled circles: calibrated. Brier and ECE are distinct metrics; lower is better.",
            "P187",
        )
    )
    figures.append(
        Asset(
            "blocker_map",
            "Scientific prerequisites: current blockers",
            lookup["blocked_studies"].rows,
            "Status diagram; unavailable performance is never a zero bar.",
            "P187",
        )
    )
    rows = []
    stages = [
        (
            "Blockchain / dataset contracts",
            "data_registry/datasets.yaml",
            "/datasets/0/preparation_status",
        ),
        (
            "Detection / frozen predictive evaluation",
            EV + "phase21_predictive_results.json",
            "/results/0/status",
        ),
        ("Governance / frozen policies", EV + "phase21_governance_results.json", "/status"),
        ("Explanation / structural evidence", EV + "phase21_explanation_results.json", "/status"),
        ("Retrieval selection / HUMAN_QRELS_REQUIRED", EV + "phase21_rag_status.json", "/status"),
        ("Grounded reports", EV + "phase17_evidence.json", "/payload/local_execution_status"),
        ("Report safety / human evaluation", EV + "phase21_report_status.json", "/status"),
        ("Investigation package", EV + "phase19_evidence.json", "/scientific_status"),
        (
            "Dashboard presentation / P138",
            EV + "phase20_evidence.json",
            "/payload/task_statuses/P138",
        ),
    ]
    for label, source, pointer in stages:
        rows.append(
            {
                "stage": literal(label),
                "status": s.cell(source, pointer),
                "evidence_class": literal("ENGINEERING_ONLY"),
            }
        )
    figures.append(
        Asset(
            "evidence_flow",
            "System evidence flow and current gates",
            rows,
            "Architecture schematic, not performance. Source-scoped status: dataset row uses Elliptic preparation; dashboard row uses P138 presentation. Retrieval and real reports remain scientifically blocked. No stage certifies downstream scientific completeness.",
            "P187",
        )
    )
    for asset in figures:
        splits = sorted({str(r["split"]["value"]) for r in asset.rows if "split" in r})
        if splits:
            asset.note += " Split: " + ", ".join(splits) + "."
        if asset.id in {"component_deltas", "architecture", "imbalance"}:
            asset.note += (
                " Transaction task; split: " + s.read(EV + "phase22_protocol.yaml")["split"] + "."
            )
    return figures


class Canvas:
    """Draw shared primitives into vector and raster backends without remote services."""

    def __init__(self, width: int, height: int) -> None:
        self.width, self.height = width, height
        self.svg = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
            '<rect width="100%" height="100%" fill="white"/>',
        ]
        self.image = Image.new("RGB", (width * 2, height * 2), "white")
        self.draw = ImageDraw.Draw(self.image)

    def text(self, x: float, y: float, value: str, size: int = 15, color: str = "#172b4d") -> None:
        """Render escaped text with a portable generic SVG font and Pillow default."""
        self.svg.append(
            f'<text x="{x:.3f}" y="{y:.3f}" font-family="sans-serif" font-size="{size}" fill="{color}">{html.escape(value)}</text>'
        )
        self.draw.text(
            (x * 2, (y - size) * 2), value, font=ImageFont.load_default(size=size * 2), fill=color
        )

    def line(self, x: float, y: float, x2: float, y2: float, color: str = "#64748b") -> None:
        """Draw an accessible solid reference or connection line."""
        self.svg.append(
            f'<line x1="{x:.3f}" y1="{y:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" stroke="{color}" stroke-width="1.5"/>'
        )
        self.draw.line((x * 2, y * 2, x2 * 2, y2 * 2), fill=color, width=3)

    def point(self, x: float, y: float, square: bool = False) -> None:
        """Distinguish series by shape and fill as well as color."""
        box = ((x - 4) * 2, (y - 4) * 2, (x + 4) * 2, (y + 4) * 2)
        if square:
            self.svg.append(
                f'<rect x="{x - 4:.3f}" y="{y - 4:.3f}" width="8" height="8" fill="white" stroke="#a65300" stroke-width="2"/>'
            )
            self.draw.rectangle(box, fill="white", outline="#a65300", width=3)
        else:
            self.svg.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="4" fill="#006b8f"/>')
            self.draw.ellipse(box, fill="#006b8f")

    def outputs(self) -> dict[str, bytes]:
        """Return deterministic SVG and high-resolution PNG without timestamps."""
        stream = io.BytesIO()
        self.image.save(stream, format="PNG", optimize=False)
        return {"svg": ("\n".join([*self.svg, "</svg>"]) + "\n").encode(), "png": stream.getvalue()}


def render_figure(asset: Asset) -> dict[str, bytes]:
    """Render source-derived points or a status diagram with explicit evidence scope."""
    data = asset.payload()["rows"]
    figure_id = asset.id.removeprefix("fig_")
    diagram = figure_id in {"blocker_map", "evidence_flow"}
    series: list[tuple[str, float, float | None, float | None]] = []
    if not diagram:
        for r in data:
            label = str(r.get("model", r.get("variant", "seed " + str(r.get("seed", "")))))
            if "mean_AP" in r:
                series.append((label, r["mean_AP"], None, r["SD"]))
            elif "AP_delta" in r:
                series.append((str(r["task"]) + ": " + label, r["AP_delta"], None, r["SD"]))
            elif "random_AP" in r:
                if isinstance(r["random_AP"], (int, float)) and isinstance(
                    r["temporal_AP"], (int, float)
                ):
                    series.append((label, r["temporal_AP"], r["random_AP"], None))
            elif "parent_AP" in r:
                series.append((label, r["variant_AP"], r["parent_AP"], None))
            elif "Brier_before" in r:
                for metric in ["Brier", "ECE"]:
                    series.append(
                        (label + " / " + metric, r[metric + "_after"], r[metric + "_before"], None)
                    )
    count = len(data) if diagram else len(series)
    notes = textwrap.wrap(asset.note, width=112)
    height = 155 + count * 42 + len(notes) * 18
    c = Canvas(1000, height)
    c.text(28, 32, asset.title, 23)
    classes = sorted({str(r.get("evidence_class", "")) for r in data} - {""})
    c.text(28, 59, " / ".join(classes), 14)
    if diagram:
        for i, r in enumerate(data):
            y = 99 + i * 42
            c.text(32, y, str(r.get("stage", r.get("task", ""))), 16)
            c.text(550, y, str(r["status"]), 14)
            if figure_id == "evidence_flow" and i < len(data) - 1:
                c.line(40, y + 6, 40, y + 23)
                c.line(36, y + 19, 40, y + 23)
                c.line(44, y + 19, 40, y + 23)
    else:
        values = [
            v
            for _, a, b, sd in series
            for v in [a - (sd or 0), a + (sd or 0), b if b is not None else a]
        ]
        low = min([0.0, *values])
        high = max([0.0, *values])
        if high == low:
            high = low + 1.0
        span = high - low
        high += span * 0.06
        if low < 0:
            low -= span * 0.06

        def x(v: float) -> float:
            return 425 + (v - low) / (high - low) * 535

        bottom = 90 + count * 42
        for i in range(6):
            v = low + (high - low) * i / 5
            c.line(x(v), 78, x(v), bottom, "#e2e8f0")
            c.text(x(v) - 17, bottom + 23, f"{v:.3g}", 13)
        c.line(x(0), 78, x(0), bottom, "#172b4d")
        for i, (label, a, b, sd) in enumerate(series):
            y = 99 + i * 42
            for j, part in enumerate(textwrap.wrap(label, width=43)[:2]):
                c.text(28, y - 5 + j * 16, part, 14)
            if b is not None:
                c.line(x(a), y, x(b), y)
                c.point(x(b), y, square=True)
            if sd is not None:
                c.line(x(a - sd), y, x(a + sd), y)
                for v in [a - sd, a + sd]:
                    c.line(x(v), y - 4, x(v), y + 4)
            c.point(x(a), y)
    for i, note in enumerate(notes):
        c.text(28, height - len(notes) * 18 + i * 18 - 5, note, 13)
    return c.outputs()
