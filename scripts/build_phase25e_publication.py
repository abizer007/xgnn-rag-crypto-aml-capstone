"""Build the Phase 25E publication projection from registered evidence.

This script performs no model fitting and never reads a locked test partition.  It
projects existing machine-readable evidence into a claim ledger, compact Markdown
tables, and dependency-free SVG figures.  Every projected source is fingerprinted.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from cetra_aml.schema_validation import validate_record

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evaluation_registry" / "phase25e"
FIGURES = ROOT / "publication" / "phase25e" / "figures"
TABLES = ROOT / "publication" / "phase25e" / "tables"

SOURCES = {
    "phase25b": ROOT / "evaluation_registry" / "phase25b" / "benchmark_summary.json",
    "phase25c": ROOT / "evaluation_registry" / "phase25c" / "benchmark_summary.json",
    "extended": ROOT / "evaluation_registry" / "phase25d" / "extended_training_comparison.json",
    "selection": ROOT / "evaluation_registry" / "phase25d" / "model_selection.json",
    "xai": ROOT / "evaluation_registry" / "phase25d" / "graph_explainability.json",
    "calibration": ROOT / "evaluation_registry" / "phase25d" / "calibration_and_decisions.json",
    "subgraph": ROOT / "evaluation_registry" / "phase25d" / "subgraph_integrity_audit.json",
    "phase25e_xai": ROOT / "evaluation_registry" / "phase25e" / "explainability_evidence.json",
    "phase25e_operational": ROOT / "evaluation_registry" / "phase25e" / "operational_validity.json",
    "phase25e_retrieval": ROOT
    / "evaluation_registry"
    / "phase25e"
    / "retrieval_and_grounding.json",
    "phase25e_rare_preflight": ROOT
    / "evaluation_registry"
    / "phase25e"
    / "extended_rare"
    / "preflight.json",
    "phase25e_rare_summary": ROOT
    / "evaluation_registry"
    / "phase25e"
    / "extended_rare"
    / "summary.json",
}


def _read(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TypeError(f"expected object: {path}")
    return value


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def _fmt(value: float) -> str:
    return f"{value:.6f}"


def _bar_svg(
    title: str,
    subtitle: str,
    labels: list[str],
    values: list[float],
    *,
    maximum: float = 1.0,
) -> str:
    """Render an accessible horizontal bar chart as standalone SVG."""
    width = 960
    left = 300
    bar_width = 570
    row_height = 64
    height = 130 + len(labels) * row_height
    colours = ["#155e75", "#0f766e", "#b45309", "#7c3aed", "#be123c"]
    rows: list[str] = []
    for index, (label, value) in enumerate(zip(labels, values, strict=True)):
        y = 106 + index * row_height
        scaled = max(0.0, min(value / maximum, 1.0)) * bar_width
        rows.extend(
            [
                f'<text x="20" y="{y + 25}" class="label">{label}</text>',
                f'<rect x="{left}" y="{y}" width="{bar_width}" height="34" rx="5" class="track"/>',
                f'<rect x="{left}" y="{y}" width="{scaled:.2f}" height="34" rx="5" fill="{colours[index % len(colours)]}"/>',
                f'<text x="{left + bar_width + 12}" y="{y + 25}" class="value">{value:.4f}</text>',
            ]
        )
    return "\n".join(
        [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc" viewBox="0 0 {width} {height}">',
            f'<title id="title">{title}</title>',
            f'<desc id="desc">{subtitle}</desc>',
            "<style>text{font-family:Arial,sans-serif;fill:#172033}.title{font-size:24px;font-weight:700}.subtitle{font-size:14px;fill:#4b5563}.label{font-size:15px}.value{font-size:15px;font-weight:700}.track{fill:#e5e7eb}</style>",
            f'<text x="20" y="36" class="title">{title}</text>',
            f'<text x="20" y="64" class="subtitle">{subtitle}</text>',
            *rows,
            "</svg>",
            "",
        ]
    )


def build() -> None:
    """Build and fingerprint the Phase 25E publication projection."""
    data = {name: _read(path) for name, path in SOURCES.items()}
    b = data["phase25b"]
    c = data["phase25c"]
    extended = data["extended"]["payload"]
    selection = data["selection"]["payload"]["roles"]
    xai = data["xai"]["payload"]
    calibration = data["calibration"]["payload"]
    subgraph = data["subgraph"]["payload"]
    phase25e_xai = data["phase25e_xai"]["payload"]
    phase25e_operational = data["phase25e_operational"]["payload"]
    phase25e_retrieval = data["phase25e_retrieval"]["payload"]
    rare_preflight = data["phase25e_rare_preflight"]
    rare_summary = data["phase25e_rare_summary"]

    claims: list[dict[str, Any]] = [
        {
            "claim_id": "P25E-RQ1-FEATURE-OVER-GRAPH",
            "classification": "SUPPORTED_FOR_EVALUATED_ELLIPTIC_PROTOCOL",
            "statement": "The Phase 25C feature MLP has higher mean validation AP than the evaluated real-edge GraphSAGE family.",
            "evidence": [
                {
                    "source": _rel(SOURCES["selection"]),
                    "pointer": "/payload/roles/best_validated_feature_only_predictor/mean_validation_average_precision",
                    "value": selection["best_validated_feature_only_predictor"][
                        "mean_validation_average_precision"
                    ],
                },
                {
                    "source": _rel(SOURCES["selection"]),
                    "pointer": "/payload/roles/best_validated_graph_dependent_predictor/mean_validation_average_precision",
                    "value": selection["best_validated_graph_dependent_predictor"][
                        "mean_validation_average_precision"
                    ],
                },
            ],
            "limitations": [
                "validation only",
                "architecture specific",
                "not a universal graph-value claim",
            ],
        },
        {
            "claim_id": "P25E-RQ1-TOPOLOGY-CONTROLS",
            "classification": "MIXED_GRAPH_VALUE_EVIDENCE",
            "statement": "Real GCN edges outperform shuffled edges but underperform the literal no-edge control.",
            "evidence": [
                {
                    "source": _rel(SOURCES["phase25b"]),
                    "pointer": "/paired_effects/real_minus_shuffled/mean",
                    "value": b["paired_effects"]["real_minus_shuffled"]["mean"],
                },
                {
                    "source": _rel(SOURCES["phase25b"]),
                    "pointer": "/paired_effects/real_minus_no_edge/mean",
                    "value": b["paired_effects"]["real_minus_no_edge"]["mean"],
                },
            ],
            "limitations": ["five seeds on one temporal split", "no independent-node inference"],
        },
        {
            "claim_id": "P25E-RQ2-RARE-ORIGINAL",
            "classification": "SUPPORTED_UNDER_ORIGINAL_200_EPOCH_PROTOCOL",
            "statement": "CETRA-RARE exceeds inverse-frequency BCE in validation AP for all five original matched seeds.",
            "evidence": [
                {
                    "source": _rel(SOURCES["phase25c"]),
                    "pointer": "/paired_effects/cetra_rare_minus_inverse_frequency_bce",
                    "value": c["paired_effects"]["cetra_rare_minus_inverse_frequency_bce"],
                }
            ],
            "limitations": ["synthetic AMLSim", "development only", "200-epoch protocol"],
        },
        {
            "claim_id": "P25E-RQ2-RARE-EXTENDED",
            "classification": "INCONCLUSIVE_PENDING_FIVE_MATCHED_RUNS",
            "statement": "The validated five-seed extended CETRA-RARE queue has no completed scientific run.",
            "evidence": [
                {
                    "source": _rel(SOURCES["phase25e_rare_preflight"]),
                    "pointer": "/queue_count",
                    "value": rare_preflight["queue_count"],
                },
                {
                    "source": _rel(SOURCES["phase25e_rare_summary"]),
                    "pointer": "/completed_experiment_count",
                    "value": rare_summary["completed_experiment_count"],
                },
            ],
            "limitations": ["unmatched training budgets cannot support a superiority claim"],
        },
        {
            "claim_id": "P25E-RQ3-GRAPH-XAI",
            "classification": "BOUNDED_MODEL_SENSITIVITY_EVIDENCE",
            "statement": "Twenty checkpoint-bound GraphSAGE cases have a small mean deletion-fidelity advantage concentrated in two cases.",
            "evidence": [
                {
                    "source": _rel(SOURCES["phase25e_xai"]),
                    "pointer": "/payload/recomputed/deletion_fidelity_advantage_over_random",
                    "value": phase25e_xai["recomputed"]["deletion_fidelity_advantage_over_random"],
                },
                {
                    "source": _rel(SOURCES["phase25e_xai"]),
                    "pointer": "/payload/case_level_deletion_advantage/positive_case_count",
                    "value": phase25e_xai["case_level_deletion_advantage"]["positive_case_count"],
                },
            ],
            "limitations": ["cases are graph-dependent", "not causal laundering explanations"],
        },
        {
            "claim_id": "P25E-CALIBRATION",
            "classification": "DEVELOPMENT_ONLY_CLASS_IMBALANCE_SENSITIVE",
            "statement": "Isotonic calibration reduces aggregate ECE and Brier score, but the late-development population is extremely imbalanced.",
            "evidence": [
                {
                    "source": _rel(SOURCES["phase25e_operational"]),
                    "pointer": "/payload/calibration/aggregate",
                    "value": phase25e_operational["calibration"]["aggregate"],
                },
                {
                    "source": _rel(SOURCES["calibration"]),
                    "pointer": "/payload/partition_policy",
                    "value": calibration["partition_policy"],
                },
            ],
            "limitations": [
                "aggregate ECE is majority dominated",
                "new checkpoints require new calibration",
            ],
        },
        {
            "claim_id": "P25E-SUBGRAPH",
            "classification": subgraph["interpretation"]["classification"],
            "statement": "Near-perfect synthetic subgraph AP is construction-coupled and is not evidence of distinctive real-world laundering discovery.",
            "evidence": [
                {
                    "source": _rel(SOURCES["subgraph"]),
                    "pointer": "/payload/simple_diagnostic_baselines",
                    "value": subgraph["simple_diagnostic_baselines"],
                }
            ],
            "limitations": ["synthetic", "label-semantic coupling", "shortcut risk"],
        },
        {
            "claim_id": "P25E-RETRIEVAL-RAG",
            "classification": data["phase25e_retrieval"]["status"],
            "statement": "Retrieval execution and structural lineage are verified; effectiveness and real report grounding remain blocked.",
            "evidence": [
                {
                    "source": _rel(SOURCES["phase25e_retrieval"]),
                    "pointer": "/payload/retrieval_execution",
                    "value": phase25e_retrieval["retrieval_execution"],
                },
                {
                    "source": _rel(SOURCES["phase25e_retrieval"]),
                    "pointer": "/payload/effectiveness",
                    "value": phase25e_retrieval["effectiveness"],
                },
            ],
            "limitations": ["zero human qrels", "zero genuine generated reports"],
        },
    ]

    source_fingerprints = {
        _rel(path): {"sha256": _sha256(path), "bytes": path.stat().st_size}
        for path in SOURCES.values()
    }
    ledger = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25E",
        "artifact_type": "claim_to_evidence_matrix",
        "generation_policy": "read_only_projection_of_registered_evidence",
        "test_partition_accessed": False,
        "claims": claims,
        "source_fingerprints": source_fingerprints,
    }
    validate_record(ledger, "phase25e_publication")
    OUT.mkdir(parents=True, exist_ok=True)
    ledger_path = OUT / "claim_to_evidence.json"
    _write(ledger_path, json.dumps(ledger, indent=2, sort_keys=True) + "\n")

    elliptic_labels = [
        "Feature MLP",
        "GraphSAGE (real)",
        "GCN (real)",
        "GCN (no edge)",
        "GCN (shuffled)",
    ]
    elliptic_values = [
        selection["best_validated_feature_only_predictor"]["mean_validation_average_precision"],
        selection["best_validated_graph_dependent_predictor"]["mean_validation_average_precision"],
        b["aggregates"]["topology_real"]["average_precision_mean"],
        b["aggregates"]["topology_no_edge"]["average_precision_mean"],
        b["aggregates"]["topology_shuffled"]["average_precision_mean"],
    ]
    rare_labels = [
        "BCE (200 epoch)",
        "Inverse BCE (200 epoch)",
        "CETRA-RARE (200 epoch)",
        "Inverse BCE (extended)",
    ]
    rare_values = [
        c["aggregates"]["rare_bce"]["transaction_ap_mean"],
        c["aggregates"]["rare_inverse_frequency_bce"]["transaction_ap_mean"],
        c["aggregates"]["rare_cetra_rare"]["transaction_ap_mean"],
        extended["inverse_frequency_five_seed"]["extended_mean_ap"],
    ]
    xai_labels = ["Edge deletion", "Random deletion", "Edge insertion"]
    xai_values = [
        xai["aggregate"]["deletion_fidelity_mean"],
        xai["aggregate"]["random_deletion_fidelity_mean"],
        xai["aggregate"]["insertion_fidelity_mean"],
    ]

    figures = {
        "elliptic_model_families.svg": _bar_svg(
            "Elliptic validation AP by evaluated family",
            "Dataset-specific validation evidence; rows are not a universal architecture ranking.",
            elliptic_labels,
            elliptic_values,
        ),
        "amlsim_loss_comparison.svg": _bar_svg(
            "AMLSim transaction AP under recorded training budgets",
            "Extended CETRA-RARE is absent; the extended inverse-BCE bar is not a matched RARE comparison.",
            rare_labels,
            rare_values,
        ),
        "explanation_fidelity.svg": _bar_svg(
            "Bounded GraphSAGE explanation sensitivity",
            "Mean absolute probability change across 20 cases; model sensitivity, not causality.",
            xai_labels,
            xai_values,
            maximum=max(xai_values) * 1.15,
        ),
    }
    figure_dir = FIGURES
    for name, content in figures.items():
        _write(figure_dir / name, content)

    table = "\n".join(
        [
            "# Phase 25E dataset-specific result tables",
            "",
            "These tables are generated from registered evidence. They must not be pooled across datasets.",
            "",
            "## Elliptic validation evidence",
            "",
            "| Family | Mean AP | Evidence boundary |",
            "|---|---:|---|",
            *[
                f"| {label} | {_fmt(value)} | validation only |"
                for label, value in zip(elliptic_labels, elliptic_values, strict=True)
            ],
            "",
            "## AMLSim loss evidence",
            "",
            "| Loss/training budget | Mean transaction AP | Evidence boundary |",
            "|---|---:|---|",
            f"| BCE, 200 epochs | {_fmt(rare_values[0])} | synthetic development |",
            f"| Inverse-frequency BCE, 200 epochs | {_fmt(rare_values[1])} | synthetic development |",
            f"| CETRA-RARE, 200 epochs | {_fmt(rare_values[2])} | synthetic development |",
            f"| Inverse-frequency BCE, extended | {_fmt(rare_values[3])} | synthetic development; five patience stops |",
            "| CETRA-RARE, extended | PENDING | no completed matched runs in frozen Phase 25D evidence |",
            "",
            "## Graph explanation evidence",
            "",
            "| Diagnostic | Mean |",
            "|---|---:|",
            f"| Edge-deletion fidelity | {_fmt(xai_values[0])} |",
            f"| Random-baseline deletion fidelity | {_fmt(xai_values[1])} |",
            f"| Edge-insertion fidelity | {_fmt(xai_values[2])} |",
            f"| Deletion advantage over random | {_fmt(xai['aggregate']['deletion_fidelity_advantage_over_random'])} |",
            f"| Perturbation top-k Jaccard | {_fmt(xai['aggregate']['perturbation_top_k_jaccard_mean'])} |",
            f"| Cross-seed top-k Jaccard | {_fmt(xai['aggregate']['seed_top_k_jaccard_mean'])} |",
            "",
            "## Scientific evidence status",
            "",
            "| Capability | Status | Missing evidence |",
            "|---|---|---|",
            "| Extended CETRA-RARE | INCONCLUSIVE | Five matched extended runs |",
            "| Retrieval effectiveness | BLOCKED | Genuine blinded human qrels |",
            "| Generated investigation reports | BLOCKED | Authorized real provider outputs |",
            "| Semantic grounding | BLOCKED | Real reports plus claim-level review |",
            "| Graph explanation | PARTIAL | Independent cases and human usefulness |",
            "| Operational calibration | PARTIAL | Independent positive-class validation |",
            "",
        ]
    )
    table_path = TABLES / "dataset_specific_results.md"
    _write(table_path, table)

    outputs = [ledger_path, table_path, *(figure_dir / name for name in sorted(figures))]
    manifest = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25E",
        "artifact_type": "publication_manifest",
        "test_partition_accessed": False,
        "inputs": source_fingerprints,
        "outputs": {
            _rel(path): {"sha256": _sha256(path), "bytes": path.stat().st_size} for path in outputs
        },
        "limitations": [
            "Figures summarize registered validation/development evidence only.",
            "Values from distinct datasets or prediction units are not pooled.",
            "No pending experiment, human judgment, or generated report is imputed.",
        ],
    }
    validate_record(manifest, "phase25e_publication")
    _write(OUT / "publication_manifest.json", json.dumps(manifest, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    build()
