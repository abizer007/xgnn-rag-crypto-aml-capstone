from __future__ import annotations

import hashlib
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_DATASETS = {
    "elliptic",
    "elliptic_plus_plus",
    "amlsim",
    "ibm_aml_synthetic",
    "elliptic2",
    "ethereum_fraud",
    "amlworld",
    "ieee_cis",
    "paysim",
    "yelpchi",
    "amazon_fraud_graph",
}


def test_all_eleven_datasets_are_registered() -> None:
    doc = yaml.safe_load((ROOT / "data_registry/datasets.yaml").read_text(encoding="utf-8"))
    assert {item["id"] for item in doc["datasets"]} == EXPECTED_DATASETS
    assert len(doc["datasets"]) == 11


def test_no_raw_or_proprietary_dataset_files_are_present(tmp_path: Path) -> None:
    # Only these four reproducibly generated aggregate tables are public CSVs.
    # Verify their entire contents, rather than exempting the registry directory.
    from cetra_aml.evaluation.phase21.contracts import read
    from cetra_aml.evaluation.phase22.reporting import _csv

    registry = ROOT / "evaluation_registry"
    specifications = [
        (
            "phase22_ablation_matrix.csv",
            ["task", "parent", "variant", "component", "priority", "kind"],
            read(registry / "phase22_ablation_registry.yaml")["comparisons"],
        ),
        (
            "phase22_blocked_ablations.csv",
            ["task_id", "state", "blocker", "required_future_artifact"],
            [t for t in read(registry / "phase22_readiness.yaml")["tasks"] if t["blocker"]],
        ),
        (
            "phase22_component_effects.csv",
            ["ablation_id", "component_value", "mean", "std", "ci", "raw_p", "adjusted_p"],
            [
                {**r, **r["delta_summary"]}
                for r in read(registry / "phase22_statistics.json")["comparisons"]
            ],
        ),
        (
            "phase22_seed_summary.csv",
            ["model", "status", "mean", "std", "median", "minimum", "maximum"],
            read(registry / "phase22_seed_results.json")["studies"],
        ),
    ]
    public_summaries = set()
    for name, fields, rows in specifications:
        expected = tmp_path / name
        _csv(expected, fields, rows)
        actual = registry / name
        assert actual.read_text(encoding="utf-8") == expected.read_text(encoding="utf-8")
        public_summaries.add(actual)
    # Publication CSVs are permitted only when every byte matches a frozen-registry
    # projection. Extra or edited CSVs remain forbidden; no directory is exempted.
    from cetra_aml.publication.generation import build

    publication_outputs, _ = build(ROOT)
    for relative, content in publication_outputs.items():
        if relative.startswith("publication/data/") and relative.endswith(".csv"):
            actual = ROOT / relative
            assert actual.read_bytes() == content
            public_summaries.add(actual)
    post_manifest = json.loads(
        (
            registry.parent
            / "evaluation_registry/phase25h_post_assessment/publication_manifest.json"
        ).read_text(encoding="utf-8")
    )
    for relative, entry in post_manifest["outputs"].items():
        if relative.startswith("publication/phase25h/tables/") and relative.endswith(".csv"):
            actual = ROOT / relative
            assert actual.stat().st_size == entry["bytes"]
            assert hashlib.sha256(actual.read_bytes()).hexdigest() == entry["sha256"]
            public_summaries.add(actual)
    # New Springer projections are individually checksum-bound; no path subtree is exempted.
    springer_manifest = json.loads((ROOT / "publication_registry/springer_final.json").read_text())
    for entry in springer_manifest["public_csv_outputs"]:
        relative = entry["path"]
        assert relative.startswith("paper/springer_final/") and relative.endswith(".csv")
        actual = ROOT / relative
        assert actual.resolve().is_relative_to((ROOT / "paper/springer_final").resolve())
        assert actual.stat().st_size == entry["bytes"]
        assert hashlib.sha256(actual.read_bytes()).hexdigest() == entry["sha256"]
        public_summaries.add(actual)
    forbidden_suffixes = {
        ".csv",
        ".tsv",
        ".parquet",
        ".feather",
        ".arrow",
        ".npy",
        ".npz",
        ".pkl",
        ".joblib",
    }
    for directory in (ROOT / "data_registry/raw", ROOT / "data_registry/processed"):
        if directory.exists():
            assert not [
                path for path in directory.rglob("*") if path.is_file() and path.name != ".gitkeep"
            ]
    searchable = [
        path
        for child in ROOT.iterdir()
        if child.name not in {".venv", ".venv-dashboard", ".git", "data", "artifacts"}
        for path in ([child] if child.is_file() else child.rglob("*"))
    ]
    assert not [
        path
        for path in searchable
        if path.is_file()
        and "split_indices" not in path.relative_to(ROOT).parts
        and path not in public_summaries
        and path.suffix.lower() in forbidden_suffixes
    ]


def test_accuracy_is_not_primary() -> None:
    doc = yaml.safe_load((ROOT / "evaluation_registry/metrics.yaml").read_text(encoding="utf-8"))
    accuracy = next(item for item in doc["metrics"] if item["id"] == "accuracy")
    assert doc["default_primary_metric"] != "accuracy"
    assert "accuracy" in doc["prohibited_primary_metrics"]
    assert accuracy["primary_eligible"] is False
