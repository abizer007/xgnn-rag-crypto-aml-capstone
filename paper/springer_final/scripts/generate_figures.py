"""Generate source-bound CETRA-AML scientific figures without model inference.

Use Python with numpy 1.26, matplotlib 3.10, sklearn, and jsonschema.
All figures derive from frozen records or preserved prediction archives.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, Rectangle
from sklearn.metrics import average_precision_score, precision_recall_curve

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "paper/springer_final"
FIG = OUT / "source/figures"
SEEDS = (13, 29, 42, 71, 101)
ORDER = (
    "histogram_gradient_boosting_none",
    "feature_mlp_none",
    "gcn_no_edge",
    "gcn_real",
    "gcn_shuffled",
    "graphsage_no_edge",
    "graphsage_real",
)
LABELS = {
    "histogram_gradient_boosting_none": "HGB",
    "feature_mlp_none": "Feature MLP",
    "gcn_no_edge": "GCN no-edge",
    "gcn_real": "GCN real-edge",
    "gcn_shuffled": "GCN shuffled-edge",
    "graphsage_no_edge": "GraphSAGE no-edge",
    "graphsage_real": "GraphSAGE real-edge",
}
COLORS = dict(
    zip(
        ORDER,
        ("#333333", "#E69F00", "#56B4E9", "#0072B2", "#CC79A7", "#009E73", "#D55E00"),
        strict=True,
    )
)
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 8,
        "axes.labelsize": 8,
        "axes.titlesize": 9,
        "xtick.labelsize": 7.5,
        "ytick.labelsize": 7.5,
        "legend.fontsize": 7,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.6,
        "lines.linewidth": 1.5,
        "pdf.fonttype": 42,
        "savefig.dpi": 220,
        "axes.axisbelow": True,
    }
)
PROVENANCE: list[dict[str, Any]] = []


def checksum(path: Path) -> str:
    """Hash exact source or output bytes in streaming mode."""
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read(path: str) -> Any:
    """Read an authoritative JSON record relative to repository root."""
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


def source(path: str) -> dict[str, str]:
    """Bind a repository-relative scientific source to its SHA-256."""
    return {"path": path, "sha256": checksum(ROOT / path)}


def table(name: str, rows: list[dict[str, Any]]) -> str:
    """Write the exact numeric plotting table outside the Overleaf project."""
    path = OUT / "tables" / f"{name}.csv"
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return path.relative_to(ROOT).as_posix()


def save(
    fig: Any, name: str, caption: str, sources: list[str], numeric_table: str | None = None
) -> None:
    """Export vector PDF and PNG preview with an auditable source manifest."""
    paths = []
    for extension in ("pdf", "png"):
        p = FIG / f"{name}.{extension}"
        kwargs = {"metadata": {"CreationDate": None, "ModDate": None}} if extension == "pdf" else {}
        fig.savefig(p, bbox_inches="tight", pad_inches=0.05, **kwargs)
        paths.append({"path": p.relative_to(ROOT).as_posix(), "sha256": checksum(p)})
    plt.close(fig)
    PROVENANCE.append(
        {
            "figure_id": name,
            "caption": caption,
            "sources": [source(p) for p in sorted(set(sources))],
            "generation_script": source(Path(__file__).relative_to(ROOT).as_posix()),
            "numeric_table": source(numeric_table) if numeric_table else None,
            "outputs": paths,
            "verification": "SOURCE_BOUND_GENERATED_NO_INFERENCE",
            "uncertainty": "Optimization seeds on one graph; no population confidence interval.",
        }
    )


def development() -> tuple[dict[str, dict[str, float]], list[str], dict[str, dict[str, Any]]]:
    """Use corrected strict-scope GCN runs and matched frozen non-GCN records."""
    values: dict[str, dict[str, float]] = {key: {} for key in ORDER}
    paths = ["evaluation_registry/phase25f/development_evidence.json"]
    records: dict[str, dict[str, Any]] = {}
    for run in read(paths[0])["runs"]:
        key = run["model_key"]
        if key.startswith("gcn_"):
            continue
        seed = str(run["seed"]) if run["seed"] is not None else "deterministic"
        values[key][seed] = run["validation_average_precision"]
    for path in sorted((ROOT / "evaluation_registry/phase25h/gcn_runs").glob("*.json")):
        run = json.loads(path.read_text(encoding="utf-8-sig"))
        key = "gcn_" + run["model"]["topology"]
        values[key][str(run["training"]["seed"])] = run["metrics"]["validation"][
            "average_precision"
        ]
        paths.append(path.relative_to(ROOT).as_posix())
        if run["training"]["seed"] == 42:
            records[key] = run
    for key, obs in values.items():
        assert len(obs) == (1 if key.startswith("histogram") else 5), key
    return values, paths, records


def fig_design() -> None:
    """Draw the implemented scientific workflow and chronological firewall."""
    fig, ax = plt.subplots(figsize=(7.1, 3.15))
    ax.set(xlim=(0, 10), ylim=(0, 4.4))
    ax.axis("off")

    def box(x: float, y: float, w: float, h: float, label: str, color: str = "#eeeeee") -> None:
        ax.add_patch(Rectangle((x, y), w, h, facecolor=color, edgecolor="#555555", lw=0.6))
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=7.5)

    def arrow(a: tuple[float, float], b: tuple[float, float]) -> None:
        ax.add_patch(
            FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=9, lw=0.8, color="#555555")
        )

    box(0.1, 3.4, 1.7, 0.75, "Elliptic nodes\n93 local features")
    box(2.25, 3.4, 1.8, 0.75, "Steps 1-34\nFit preprocessing\nand model weights", "#d8e9f2")
    box(4.55, 3.4, 1.95, 0.75, "Steps 35-41\nSelect checkpoint\nand threshold", "#dceee5")
    box(
        7.05,
        3.4,
        2.8,
        0.75,
        "Steps 42-49\nAuthorized assessment\nFrozen models + thresholds",
        "#fae7d5",
    )
    arrow((1.8, 3.78), (2.25, 3.78))
    arrow((4.05, 3.78), (4.55, 3.78))
    arrow((6.5, 3.78), (7.05, 3.78))
    ax.plot([6.78, 6.78], [0.7, 4.3], color="#a63f2e", ls="--", lw=1)
    ax.text(6.78, 4.33, "Freeze boundary", ha="center", fontsize=7, color="#a63f2e")
    box(0.35, 1.95, 2.65, 0.9, "Feature-only models\nHGB: one fixed fit\nMLP: five seeds")
    box(
        3.5,
        1.95,
        2.8,
        0.9,
        "Graph models: five seeds\nGCN: real/no-edge/shuffled\nGraphSAGE: real/no-edge",
    )
    arrow((3.15, 3.4), (1.65, 2.85))
    arrow((3.15, 3.4), (4.85, 2.85))
    box(
        7.05,
        1.95,
        2.8,
        0.9,
        "31 prediction archives\nStep-specific graph prefixes\nNo new model selection",
    )
    arrow((8.45, 3.4), (8.45, 2.85))
    box(
        7.05,
        0.65,
        2.8,
        0.85,
        "Independent verification\nHashes, identities, metrics\nNo inference rerun",
        "#e7eee7",
    )
    arrow((8.45, 1.95), (8.45, 1.5))
    ax.text(
        0.35,
        1.25,
        "Strict GCN fitting prefix: through step 34;\nvalidation prefix: through step 41.\nAssessment prefix rebuilt at each step.",
        fontsize=8,
        va="top",
    )
    ax.text(
        0.35,
        0.33,
        "Historical test exposure remains a permanent limitation of this retrospective study.",
        fontsize=7.5,
        color="#88402e",
    )
    save(
        fig,
        "figure_01_research_design",
        "Implemented evaluation design. The freeze boundary prevents new selection from the assessment; it does not erase historical test exposure. The categorical no-future fitting firewall is directly verified for corrected GCN; retained non-GCN models retain their documented generation qualifications.",
        [
            "docs/phase25/phase25h_temporal_protocol_repair.md",
            "evaluation_registry/phase25h_post_assessment/verification.json",
            "artifacts/phase25h/assessment/final/execution_manifest.json",
        ],
    )


def fig_dataset() -> None:
    """Show source-native steps with known-label support and illicit prevalence."""
    path = "data/prepared/elliptic/transaction_view.npz"
    with np.load(ROOT / path, allow_pickle=False) as data:
        print("prepared arrays", data.files)
        # Names are verified against the registered prepared archive, not inferred labels.
        labels = data["label"]
        time = data["time_step"]
    rows = []
    for step in range(1, 50):
        selected = (time == step) & (labels >= 0)
        n = int(selected.sum())
        pos = int((labels[selected] == 1).sum())
        rows.append(
            {
                "step": step,
                "labeled_rows": n,
                "positive_count": pos,
                "prevalence": pos / n if n else 0,
            }
        )
    assert sum(r["labeled_rows"] for r in rows[:34]) == 29894
    assert sum(r["positive_count"] for r in rows[41:]) == 408
    fig, axes = plt.subplots(
        2, 1, figsize=(7.1, 3.6), sharex=True, gridspec_kw={"height_ratios": [1, 1]}
    )
    for ax in axes:
        ax.axvspan(0.5, 34.5, color="#d8e9f2", alpha=0.65)
        ax.axvspan(34.5, 41.5, color="#dceee5", alpha=0.8)
        ax.axvspan(41.5, 49.5, color="#fae7d5", alpha=0.8)
        ax.set_xlim(0.5, 49.5)
        ax.grid(axis="y", color=".85", lw=0.45)
    axes[0].bar(
        [r["step"] for r in rows],
        [r["labeled_rows"] for r in rows],
        color="#bbbbbb",
        width=0.8,
        label="All labeled",
    )
    axes[0].bar(
        [r["step"] for r in rows],
        [r["positive_count"] for r in rows],
        color="#D55E00",
        width=0.8,
        label="Illicit",
    )
    axes[0].set_ylabel("Labeled transactions")
    axes[0].legend(loc="upper right", frameon=False)
    for x, label in ((17, "Training 1-34"), (38, "Validation\n35-41"), (45.5, "Assessment\n42-49")):
        axes[0].text(
            x,
            1.03,
            label,
            ha="center",
            va="bottom",
            transform=axes[0].get_xaxis_transform(),
            fontsize=8,
        )
    axes[1].plot(
        [r["step"] for r in rows],
        [100 * r["prevalence"] for r in rows],
        color="#D55E00",
        marker="o",
        ms=2,
    )
    axes[1].set(ylabel="Illicit prevalence (%)", xlabel="Native Elliptic time step")
    axes[1].set_xticks([1, 10, 20, 30, 34, 41, 49])
    fig.tight_layout(h_pad=0.8)
    numeric = table("figure_02_dataset_timeline", rows)
    save(
        fig,
        "figure_02_dataset_timeline",
        "Known-label counts and illicit prevalence by native Elliptic time step. Unknown labels are excluded from both denominators and supervision. Shading identifies the immutable chronological partitions; no source-aggregate features enter the 93-feature view.",
        [
            path,
            "data/prepared/elliptic/manifest.json",
            "evaluation_registry/phase25f/development_evidence.json",
        ],
        numeric,
    )


def fig_comparison(
    dev: dict[str, dict[str, float]], paths: list[str], assessment: dict[str, Any]
) -> None:
    """Show every seed instead of misrepresenting optimization variability."""
    fig, ax = plt.subplots(figsize=(7.1, 3.25))
    rows = []
    for i, key in enumerate(ORDER):
        vals = [list(dev[key].values()), list(assessment[key]["per_seed"].values())]
        for j, (values, marker, offset) in enumerate(
            zip(vals, ("o", "s"), (-0.14, 0.14), strict=True)
        ):
            jitter = np.linspace(-0.06, 0.06, len(values))
            ax.scatter(
                values,
                i + offset + jitter,
                c=COLORS[key],
                marker=marker,
                s=17,
                alpha=0.65,
                linewidths=0.4,
                edgecolors="white",
                zorder=3,
            )
            ax.scatter(
                np.mean(values),
                i + offset,
                c=COLORS[key],
                marker=marker,
                s=48,
                edgecolors="black",
                linewidths=0.6,
                zorder=4,
            )
            for seed, value in (dev[key] if j == 0 else assessment[key]["per_seed"]).items():
                rows.append(
                    {
                        "model": key,
                        "period": "development" if j == 0 else "assessment",
                        "seed": seed,
                        "average_precision": value,
                    }
                )
        ax.plot([np.mean(v) for v in vals], [i - 0.14, i + 0.14], color=".7", lw=0.65, zorder=1)
    ax.scatter([], [], marker="o", c="white", edgecolors="black", label="Development, steps 35-41")
    ax.scatter([], [], marker="s", c="white", edgecolors="black", label="Assessment, steps 42-49")
    ax.set(
        yticks=range(7),
        yticklabels=[LABELS[k] for k in ORDER],
        xlim=(0, 1),
        xlabel="Average precision (AP)",
    )
    ax.invert_yaxis()
    ax.grid(axis="x", color=".88", lw=0.5)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.15), frameon=False, fontsize=7, ncol=2)
    fig.tight_layout()
    numeric = table("figure_03_model_comparison", rows)
    save(
        fig,
        "figure_03_model_comparison",
        "Development versus retrospective assessment pooled AP. Small markers show individual neural seeds; outlined large markers show their means. HGB is one deterministic observation. Corrected strict-scope Phase 25H GCN validation runs replace historical GCN generations. The periods have different illicit prevalence, so AP differences do not isolate a drift mechanism.",
        [*paths, "artifacts/phase25h/assessment/final/summary.json"],
        numeric,
    )


def fig_contrasts(
    dev: dict[str, dict[str, float]], paths: list[str], assessment: dict[str, Any]
) -> None:
    """Separate topology identity from net message passing and display reversal."""
    comparisons = (
        ("gcn_real", "gcn_no_edge", "GCN real - no-edge"),
        ("gcn_real", "gcn_shuffled", "GCN real - shuffled"),
        ("graphsage_real", "graphsage_no_edge", "GraphSAGE real - no-edge"),
    )
    fig, axes = plt.subplots(1, 3, figsize=(7.1, 3), sharey=True)
    rows = []
    for ax, (left, right, label) in zip(axes, comparisons, strict=True):
        dv = np.array([dev[left][str(seed)] - dev[right][str(seed)] for seed in SEEDS])
        av = np.array(
            [
                assessment[left]["per_seed"][str(seed)] - assessment[right]["per_seed"][str(seed)]
                for seed in SEEDS
            ]
        )
        for j, seed in enumerate(SEEDS):
            ax.plot([0, 1], [dv[j], av[j]], color=".75", lw=0.7, zorder=1)
            ax.scatter([0, 1], [dv[j], av[j]], color=["#0072B2", "#D55E00"], s=20, zorder=3)
            rows.extend(
                [
                    {"contrast": label, "seed": seed, "period": period, "ap_difference": value}
                    for period, value in (("development", dv[j]), ("assessment", av[j]))
                ]
            )
        ax.plot([0, 1], [dv.mean(), av.mean()], color="#333333", lw=1.7, zorder=2)
        ax.scatter([0, 1], [dv.mean(), av.mean()], marker="D", s=35, color="#333333", zorder=4)
        ax.axhline(0, color=".35", ls="--", lw=0.75)
        ax.set(
            xticks=[0, 1],
            xticklabels=["Development", "Assessment"],
            xlim=(-0.25, 1.25),
            ylim=(-0.27, 0.29),
        )
        ax.set_title(label, fontsize=8.5, pad=8)
        ax.text(
            0.5,
            0.97,
            f"{dv.mean():+.3f} → {av.mean():+.3f}",
            ha="center",
            va="top",
            transform=ax.transAxes,
            fontsize=8,
        )
        ax.grid(axis="y", color=".88", lw=0.5)
    axes[0].set_ylabel("Matched-seed AP difference")
    fig.tight_layout(w_pad=1)
    numeric = table("figure_04_topology_effects", rows)
    save(
        fig,
        "figure_04_topology_effects",
        "Matched topology contrasts across periods. Each thin segment connects the same seed; diamonds give descriptive five-seed means. GCN remains below its no-edge control and above shuffled connectivity. GraphSAGE changes sign from negative development utility to a small positive assessment utility. These are empirical predictive contrasts, not causal effects or independent-network replications.",
        [
            *paths,
            "artifacts/phase25h/assessment/final/summary.json",
            "artifacts/phase25h/assessment/final/paired_comparisons.json",
        ],
        numeric,
    )


def fig_temporal(temporal: dict[str, Any]) -> None:
    """Keep temporal ranking performance next to actual positive support."""
    rows = []
    for step in range(42, 50):
        for key in ORDER:
            records = [
                next(s for s in run["steps"] if s["native_time_step"] == step)
                for run in temporal["runs"]
                if run["model_key"] == key
            ]
            rows.append(
                {
                    "step": step,
                    "model": key,
                    "average_precision": float(np.mean([s["average_precision"] for s in records])),
                    "positive_count": records[0]["positive_count"],
                    "labeled_rows": records[0]["evaluated_rows"],
                    "prevalence": records[0]["positive_prevalence"],
                }
            )
    fig, axes = plt.subplots(
        2, 1, figsize=(7.1, 4.0), sharex=True, gridspec_kw={"height_ratios": [2.1, 1]}
    )
    for i, key in enumerate(ORDER):
        r = [row for row in rows if row["model"] == key]
        axes[0].plot(
            [x["step"] for x in r],
            [x["average_precision"] for x in r],
            color=COLORS[key],
            marker="os^DvP*"[i],
            ms=3.5,
            ls="--" if "no_edge" in key else "-",
            lw=1.15,
            label=LABELS[key],
        )
    unique = [row for row in rows if row["model"] == ORDER[0]]
    axes[0].plot(
        [r["step"] for r in unique],
        [r["prevalence"] for r in unique],
        color=".45",
        ls=":",
        lw=1,
        label="Prevalence reference",
    )
    axes[0].set(ylabel="Per-step AP", ylim=(0, 0.96))
    axes[0].grid(axis="y", color=".88", lw=0.5)
    axes[0].legend(ncol=3, frameon=False, loc="upper right", fontsize=6.7)
    bars = axes[1].bar(
        [r["step"] for r in unique],
        [r["positive_count"] for r in unique],
        color="#aaaaaa",
        width=0.5,
    )
    axes[1].set_ylabel("Illicit positives")
    for bar, r in zip(bars, unique, strict=True):
        axes[1].annotate(
            str(r["positive_count"]),
            (bar.get_x() + bar.get_width() / 2, bar.get_height()),
            xytext=(0, 2),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=7,
        )
    for step in (45, 46):
        axes[1].axvspan(step - 0.38, step + 0.38, color="#D55E00", alpha=0.12)
    twin = axes[1].twinx()
    twin.plot(
        [r["step"] for r in unique],
        [100 * r["prevalence"] for r in unique],
        color="#D55E00",
        marker="o",
        ms=3,
        lw=1,
    )
    twin.set_ylabel("Illicit prevalence (%)", color="#D55E00", fontsize=8)
    twin.spines["right"].set_visible(True)
    twin.tick_params(axis="y", colors="#D55E00", labelsize=7)
    axes[1].set(xlabel="Native assessment time step", xticks=range(42, 50))
    axes[1].set_ylim(0, 280)
    twin.set_ylim(0, 14)
    fig.tight_layout(h_pad=0.6)
    numeric = table("figure_05_temporal_robustness", rows)
    save(
        fig,
        "figure_05_temporal_robustness",
        "Temporal ranking and label support on native steps 42-49. AP is calculated separately within each step and averaged over five neural seeds; HGB is deterministic. The dotted reference is illicit prevalence. Highlighted steps 45-46 have five and two positives. A temporal lead does not identify a causal market event, and pooled AP is not the mean of stepwise AP.",
        ["artifacts/phase25h/assessment/final/temporal_metrics.json"],
        numeric,
    )


def fig_pr() -> None:
    """Draw exact score-threshold PR curves from frozen seed 42 predictions."""
    fig, ax = plt.subplots(figsize=(7.1, 3.1))
    rows = []
    paths = []
    prevalence = None
    for key in ORDER:
        seed = "deterministic" if key.startswith("histogram") else "42"
        path = f"artifacts/phase25h/assessment/runs/phase25h-{key}-s{seed}/predictions.npz"
        with np.load(ROOT / path, allow_pickle=False) as archive:
            y = archive["label"]
            score = archive["probability"]
        assert set(np.unique(y)) == {0, 1}
        precision, recall, threshold = precision_recall_curve(y, score, drop_intermediate=False)
        ap = average_precision_score(y, score)
        ax.step(
            recall,
            precision,
            where="post",
            color=COLORS[key],
            lw=1.2,
            ls="--" if "no_edge" in key else "-",
            label=f"{LABELS[key]} ({ap:.3f})",
        )
        rows.extend(
            [
                {
                    "model": key,
                    "seed": seed,
                    "recall": float(r),
                    "precision": float(p),
                    "threshold": float(threshold[i]) if i < len(threshold) else "",
                }
                for i, (r, p) in enumerate(zip(recall, precision, strict=True))
            ]
        )
        prevalence = float(np.mean(y))
        paths.append(path)
    ax.axhline(prevalence, color=".4", ls=":", lw=1, label=f"Prevalence ({prevalence:.3f})")
    ax.set(xlim=(0, 1), ylim=(0, 1.02), xlabel="Recall", ylabel="Precision")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.23), ncol=3, fontsize=6.5)
    ax.grid(color=".9", lw=0.45)
    fig.tight_layout()
    numeric = table("figure_06_precision_recall", rows)
    save(
        fig,
        "figure_06_precision_recall",
        "Precision-recall curves from preserved assessment predictions for fixed neural seed 42 and deterministic HGB. Legend values are non-interpolated average precision from these vectors, not trapezoidal PR area and not five-seed means. No seed was selected using assessment performance; all families use the same fixed seed for this diagnostic.",
        paths,
        numeric,
    )


def fig_convergence(records: dict[str, dict[str, Any]]) -> None:
    """Plot recorded losses and validation selection; never rerun a model."""
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.8))
    rows = []
    paths = []
    for key in ("gcn_no_edge", "gcn_real", "gcn_shuffled"):
        record = records[key]
        path = record["artifacts"]["learning_curve"]["path"]
        history = read(path)
        paths.append(path)
        epochs = [x["epoch"] for x in history]
        axes[0].plot(
            epochs, [x["training_loss"] for x in history], color=COLORS[key], label=LABELS[key]
        )
        axes[1].plot(
            epochs, [x["validation_average_precision"] for x in history], color=COLORS[key]
        )
        best = record["training"]["best_epoch"]
        point = next(x for x in history if x["epoch"] == best)
        axes[1].scatter(
            best,
            point["validation_average_precision"],
            s=28,
            c=COLORS[key],
            edgecolors="black",
            lw=0.5,
            zorder=4,
        )
        rows.extend(
            [
                {
                    "model": key,
                    "seed": 42,
                    "epoch": r["epoch"],
                    "training_loss": r["training_loss"],
                    "validation_average_precision": r["validation_average_precision"],
                    "selected_checkpoint": r["epoch"] == best,
                }
                for r in history
            ]
        )
    axes[0].set(xlabel="Epoch", ylabel="Weighted training BCE")
    axes[0].legend(frameon=False, fontsize=7)
    axes[1].set(xlabel="Epoch", ylabel="Development AP", ylim=(0, 1))
    for ax in axes:
        ax.grid(axis="y", color=".88", lw=0.5)
    fig.tight_layout(w_pad=1.5)
    numeric = table("figure_07_convergence", rows)
    save(
        fig,
        "figure_07_convergence",
        "Recorded corrected strict-scope GCN learning curves for seed 42. Markers identify validation-AP-selected checkpoints; final curve points identify stopping epochs. Training used equal registered ceilings and stopping policies across topologies. A stopping rule is diagnostic evidence of optimization behavior, not proof of a global optimum.",
        paths,
        numeric,
    )


def fig_explanation() -> None:
    """Expose concentration of the historical explanation advantage."""
    path = "evaluation_registry/phase25d/graph_explainability.json"
    evidence = read(path)["payload"]
    cases = evidence["cases"]
    rows = []
    for i, case in enumerate(cases):
        row = case["edge_occlusion"]
        top = row["deletion_fidelity_absolute_probability_change"]
        random = row["random_deletion_fidelity_mean"]
        rows.append(
            {
                "case": i + 1,
                "deletion_fidelity": top,
                "random_deletion_fidelity": random,
                "advantage": top - random,
            }
        )
    assert len(rows) == 20
    assert sum(x["advantage"] > 1e-12 for x in rows) == 2
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.5), gridspec_kw={"width_ratios": [1, 2]})
    means = [
        np.mean([r[k] for r in rows]) for k in ("deletion_fidelity", "random_deletion_fidelity")
    ]
    axes[0].bar([0, 1], means, color=["#0072B2", "#aaaaaa"], width=0.6)
    axes[0].set(
        xticks=[0, 1],
        xticklabels=["Top-k\ndeletion", "Random\nde letion".replace("de letion", "deletion")],
        ylabel="Mean absolute score change",
        ylim=(0, 0.1),
    )
    for i, m in enumerate(means):
        axes[0].text(i, m + 0.002, f"{m:.4f}", ha="center", fontsize=8)
    axes[1].bar(
        [r["case"] for r in rows], [r["advantage"] for r in rows], color="#0072B2", width=0.7
    )
    axes[1].scatter([r["case"] for r in rows], [r["advantage"] for r in rows], s=10, c="#0072B2")
    axes[1].set(
        xlabel="Audited validation case (registered order)",
        ylabel="Deletion advantage over random",
        xticks=[1, 5, 10, 15, 20],
        ylim=(-0.015, 0.31),
    )
    axes[1].text(
        0.02, 0.95, "2 positive; 18 exactly zero", transform=axes[1].transAxes, va="top", fontsize=8
    )
    axes[1].axhline(0, color=".5", lw=0.6)
    fig.tight_layout(w_pad=2)
    numeric = table("figure_08_explanation_diagnostics", rows)
    save(
        fig,
        "figure_08_explanation_diagnostics",
        "Historical development-only GraphSAGE explanation diagnostics (appendix). The mean absolute probability-change advantage over same-size random deletion is concentrated in two of twenty cohort-selected cases; eighteen cases show zero advantage. These checkpoint-bound model-sensitivity results do not establish causal laundering explanations and are not final-assessment explanation validation.",
        [path, "evaluation_registry/phase25e/explainability_evidence.json"],
        numeric,
    )


def main() -> None:
    """Regenerate all figures and validate their provenance contract."""
    for folder in (FIG, OUT / "audits", OUT / "tables"):
        folder.mkdir(parents=True, exist_ok=True)
    dev, paths, records = development()
    summary = read("artifacts/phase25h/assessment/final/summary.json")["aggregates"]
    fig_design()
    fig_dataset()
    fig_comparison(dev, paths, summary)
    fig_contrasts(dev, paths, summary)
    fig_temporal(read("artifacts/phase25h/assessment/final/temporal_metrics.json"))
    fig_pr()
    fig_convergence(records)
    fig_explanation()
    payload = {
        "schema_version": "1.0.0",
        "generation": "deterministic_matplotlib_no_inference",
        "figures": PROVENANCE,
    }
    from jsonschema import Draft202012Validator

    Draft202012Validator(
        read("paper/springer_final/schemas/figure_provenance.schema.json")
    ).validate(payload)
    (OUT / "audits/figure_provenance.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / "audits/figure_captions.md").write_text(
        "\n\n".join(f"## {f['figure_id']}\n\n{f['caption']}" for f in PROVENANCE) + "\n",
        encoding="utf-8",
    )
    print(f"Generated {len(PROVENANCE)} source-bound PDF figures plus PNG previews.")


if __name__ == "__main__":
    main()
