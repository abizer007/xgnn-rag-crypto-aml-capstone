"""Regression checks for publication-figure identity and numeric provenance."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from jsonschema import Draft202012Validator
from sklearn.metrics import average_precision_score

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "paper/springer_final"


def test_figure_provenance_is_complete_and_byte_bound() -> None:
    """All generated outputs and source records retain their recorded identities."""
    manifest = json.loads((OUT / "audits/figure_provenance.json").read_text(encoding="utf-8-sig"))
    schema = json.loads(
        (OUT / "schemas/figure_provenance.schema.json").read_text(encoding="utf-8-sig")
    )
    Draft202012Validator(schema).validate(manifest)
    assert len({f["figure_id"] for f in manifest["figures"]}) == len(manifest["figures"])
    for figure in manifest["figures"]:
        refs = [*figure["sources"], figure["generation_script"], *figure["outputs"]]
        if figure["numeric_table"]:
            refs.append(figure["numeric_table"])
        for ref in refs:
            path = ROOT / ref["path"]
            assert path.resolve().is_relative_to(ROOT.resolve())
            assert hashlib.sha256(path.read_bytes()).hexdigest() == ref["sha256"]


def test_corrected_gcn_figures_use_registered_strict_generation() -> None:
    """A historical GCN development row cannot silently reenter the main figure."""
    with (OUT / "tables/figure_03_model_comparison.csv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    strict = {}
    for path in (ROOT / "evaluation_registry/phase25h/gcn_runs").glob("*.json"):
        record = json.loads(path.read_text())
        strict[("gcn_" + record["model"]["topology"], str(record["training"]["seed"]))] = record[
            "metrics"
        ]["validation"]["average_precision"]
    found = [r for r in rows if r["period"] == "development" and r["model"].startswith("gcn_")]
    assert len(found) == 15
    for row in found:
        assert float(row["average_precision"]) == strict[(row["model"], row["seed"])]


def test_timeline_preserves_immutable_partition_support() -> None:
    """Changing denominators or mapping unknowns to benign breaks this audit."""
    with (OUT / "tables/figure_02_dataset_timeline.csv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    expected = ((1, 34, 29894, 3462), (35, 41, 7829, 675), (42, 49, 8841, 408))
    for first, last, count, positive in expected:
        group = [r for r in rows if first <= int(r["step"]) <= last]
        assert sum(int(r["labeled_rows"]) for r in group) == count
        assert sum(int(r["positive_count"]) for r in group) == positive


def test_pr_is_actual_fixed_seed_not_ensemble() -> None:
    """Curve endpoints reproduce precision/recall and the registered AP vectors."""
    with (OUT / "tables/figure_06_precision_recall.csv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    summary = json.loads((ROOT / "artifacts/phase25h/assessment/final/summary.json").read_text())
    for key, aggregate in summary["aggregates"].items():
        seed = "deterministic" if key.startswith("histogram") else "42"
        curve = [r for r in rows if r["model"] == key]
        assert {r["seed"] for r in curve} == {seed}
        assert float(curve[0]["recall"]) == 1
        assert float(curve[-1]["recall"]) == 0
        assert float(curve[-1]["precision"]) == 1
        path = ROOT / f"artifacts/phase25h/assessment/runs/phase25h-{key}-s{seed}/predictions.npz"
        with np.load(path, allow_pickle=False) as data:
            ap = average_precision_score(data["label"], data["probability"])
        assert abs(ap - aggregate["per_seed"][seed]) < 1e-12
