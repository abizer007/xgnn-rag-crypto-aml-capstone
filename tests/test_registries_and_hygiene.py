from __future__ import annotations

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


def test_no_raw_or_proprietary_dataset_files_are_present() -> None:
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
        if child.name not in {".venv", ".git", "data", "artifacts"}
        for path in ([child] if child.is_file() else child.rglob("*"))
    ]
    assert not [
        path
        for path in searchable
        if path.is_file()
        and "split_indices" not in path.relative_to(ROOT).parts
        and path.suffix.lower() in forbidden_suffixes
    ]


def test_accuracy_is_not_primary() -> None:
    doc = yaml.safe_load((ROOT / "evaluation_registry/metrics.yaml").read_text(encoding="utf-8"))
    accuracy = next(item for item in doc["metrics"] if item["id"] == "accuracy")
    assert doc["default_primary_metric"] != "accuracy"
    assert "accuracy" in doc["prohibited_primary_metrics"]
    assert accuracy["primary_eligible"] is False
