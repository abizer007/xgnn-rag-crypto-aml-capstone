"""Offline scientific-evidence projection, provenance and exclusion regression tests."""

from __future__ import annotations

import ast
import copy
import json
from pathlib import Path

import pytest

from cetra_aml.publication.contracts import ROOT, Sources, literal, sha
from cetra_aml.publication.generation import FIREWALL, build, generate
from cetra_aml.publication.rendering import display
from cetra_aml.publication.reproducibility import safe_package_path
from cetra_aml.publication.validation import validate_bindings


@pytest.fixture(scope="module")
def outputs() -> dict[str, bytes]:
    return build()[0]


def payload(outputs: dict[str, bytes], name: str) -> dict:
    return json.loads(outputs[f"publication/data/{name}.json"])


def test_all_numeric_cells_and_figure_data_match_registry(outputs: dict[str, bytes]) -> None:
    s = Sources()
    for path, content in outputs.items():
        if path.startswith("publication/data/") and path.endswith(".json"):
            assert validate_bindings(json.loads(content), s) == [], path


def test_exact_golden_effects_and_statistics(outputs: dict[str, bytes]) -> None:
    rows = payload(outputs, "component_value")["rows"]
    s = Sources()
    for task in ["P173", "P171"]:
        expected = s.read(f"evaluation_registry/phase22_{task.lower()}.json")["results"][0][
            "delta_summary"
        ]["mean"]
        assert next(r["AP_delta"] for r in rows if r["task"] == task) == expected
    expected = s.read("evaluation_registry/phase21_statistics.json")["comparisons"][0]["test"]
    actual = payload(outputs, "statistics")["rows"][0]
    assert actual["AP_effect"] == expected["effect_size_ap"]
    assert actual["Holm_p"] == expected["adjusted_p"]


def test_blocked_values_never_zero_filled(outputs: dict[str, bytes]) -> None:
    rows = payload(outputs, "blocked_studies")["rows"]
    for task in [f"P{i}" for i in range(180, 185)]:
        row = next(r for r in rows if r["task"] == task)
        assert row["AP_delta"] == "N/A"
        assert row["evidence_class"] == "BLOCKED_UPSTREAM"
    assert display(None) == "N/A"
    assert display(0.000000003) != "0.0000"
    assert display(0.0) == "0.0000"  # genuine observed zero remains zero


def test_tampered_values_and_manual_numeric_binding_rejected(outputs: dict[str, bytes]) -> None:
    data = copy.deepcopy(payload(outputs, "five_seed"))
    data["bindings"][0]["mean_AP"]["value"] += 0.1
    assert validate_bindings(data, Sources())
    data = copy.deepcopy(payload(outputs, "five_seed"))
    data["bindings"][0]["mean_AP"] = {"operation": "label", "value": 0.9}
    assert validate_bindings(data, Sources())
    with pytest.raises(TypeError):
        literal(0.1)  # type: ignore[arg-type]


def test_double_regeneration_in_separate_directories(
    tmp_path: Path, outputs: dict[str, bytes]
) -> None:
    first, second = tmp_path / "a", tmp_path / "b"
    generate(destination=first)
    generate(destination=second)
    for path in outputs:
        assert (first / path).read_bytes() == (second / path).read_bytes(), path
    assert any(p.endswith(".png") for p in outputs)


def test_negative_findings_and_population_separation(outputs: dict[str, bytes]) -> None:
    rows = payload(outputs, "failure_catalogue")["rows"]
    s = Sources()
    phase21 = sum(
        r["metrics"]["predicted_positive_count"] == 0
        for r in s.read("evaluation_registry/phase21_predictive_results.json")["results"]
    )
    phase22 = len(s.read("evaluation_registry/phase22_negative_findings.json")["collapsed_runs"])
    for phase, expected in [("Phase21", phase21), ("Phase22", phase22)]:
        assert (
            sum(
                r["phase"] == phase and r["category"] == "THRESHOLD_POSITIVE_COLLAPSE" for r in rows
            )
            == expected
        )
    contrastive = next(
        r for r in payload(outputs, "component_value")["rows"] if r["task"] == "P171"
    )
    assert contrastive["AP_delta"] < 0
    assert contrastive["classification"] == "UNSTABLE"
    assert {"SCIENTIFIC_FAILURE", "ENGINEERING_BLOCKER"} <= {r["kind"] for r in rows}


def test_cards_bind_models_datasets_corpus_and_audit(outputs: dict[str, bytes]) -> None:
    manifest = json.loads(outputs["publication_registry/phase23_publication_manifest.yaml"])
    datasets = [r for r in manifest["artifacts"] if r["task"] == "P190"]
    assert len(datasets) == len(Sources().read("data_registry/datasets.yaml")["datasets"]) == 11
    for record in manifest["artifacts"]:
        if record["kind"] == "card":
            assert record["sources"]["research_registry/source_audit.yaml"] == sha(
                ROOT / "research_registry/source_audit.yaml"
            )
        if record["task"] == "P189":
            data = json.loads(outputs[record["data"]])
            assert any("model_fingerprint" in row or "checkpoint" in row for row in data["rows"])
    corpus = payload(outputs, "knowledge_corpus_card")["rows"][0]
    source = Sources().read("knowledge_registry/phase13_normalized_snapshot.json")
    for field in ["source_count", "chunk_count", "anchor_count"]:
        assert corpus[field] == source[field]


def test_source_drift_invalidates_bound_card(outputs: dict[str, bytes]) -> None:
    data = payload(outputs, "dataset_elliptic")
    s = Sources()
    source = s.read("data_registry/datasets.yaml")
    source["datasets"][0]["licence_status"] = "TAMPERED_UNSUPPORTED_OPEN"
    assert validate_bindings(data, s)
    corpus = payload(outputs, "knowledge_corpus_card")
    s = Sources()
    s.read("knowledge_registry/phase13_normalized_snapshot.json")["chunk_count"] += 1
    assert validate_bindings(corpus, s)


def test_package_allowlist_and_private_source_firewall(outputs: dict[str, bytes]) -> None:
    for path in outputs:
        if path.startswith("reproducibility/"):
            assert safe_package_path(path)
    for path in [
        "reproducibility/raw/data.csv",
        "reproducibility/phase16/labels.json",
        "../private.json",
        "reproducibility/checkpoint.pt",
        "reproducibility/.env",
    ]:
        assert not safe_package_path(path)
    for path in [
        "data/raw/data.json",
        "knowledge_registry/phase16_annotations.json",
        "../secret.json",
    ]:
        with pytest.raises(ValueError):
            Sources().read(path)


def test_no_scientific_execution_imports_or_network() -> None:
    assert not any(FIREWALL.values())
    forbidden = {"torch", "sklearn", "transformers", "shap", "requests", "urllib", "socket"}
    for path in (ROOT / "src/cetra_aml/publication").glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Import):
                assert not any(n.name.split(".")[0] in forbidden for n in node.names)
            if isinstance(node, ast.ImportFrom):
                assert (node.module or "").split(".")[0] not in forbidden


def test_claim_map_complete_and_mixed_statistics_preserved(outputs: dict[str, bytes]) -> None:
    claims = json.loads(outputs["publication_registry/claim_map.yaml"])["claims"]
    assert claims and all(c["artifacts"] for c in claims)
    assert any(
        r["interpretation"] == "MIXED_STATISTICAL_EVIDENCE"
        for r in payload(outputs, "statistics")["rows"]
    )
