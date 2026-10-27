"""Offline display contracts, frozen package integrity and workflow isolation."""

from __future__ import annotations

import builtins
import copy
import io
import json
import socket
from collections import Counter
from pathlib import Path
from typing import Any

import pytest
from jsonschema.exceptions import ValidationError

from cetra_aml.dashboard.contracts import BANNER
from cetra_aml.dashboard.export import export_json, export_markdown
from cetra_aml.dashboard.feedback import append_event, history, review_state
from cetra_aml.dashboard.fixtures import fixture_package
from cetra_aml.dashboard.loader import bounded_path, load_cases, source_metadata
from cetra_aml.dashboard.panels import (
    evidence_panel,
    report_panel,
    risk_panel,
    structure_panel,
    timeline_panel,
)
from cetra_aml.dashboard.view_models import build_view, filter_cases
from cetra_aml.dashboard.visuals import validate_display
from cetra_aml.knowledge.provenance import ROOT, fingerprint


@pytest.fixture(autouse=True)
def no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    def blocked(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("UNEXPECTED_NETWORK_CALL")

    monkeypatch.setattr(socket.socket, "connect", blocked)
    monkeypatch.setattr(socket, "create_connection", blocked)


def rehash(package: dict[str, Any]) -> None:
    package["content_hash"] = fingerprint(package["content"])
    package["package_id"] = "p19-" + package["content_hash"][:24]


@pytest.mark.parametrize("dataset", ["ethereum", "elliptic2", "amlsim"])
def test_immutable_deterministic_view(dataset: str) -> None:
    package = fixture_package(dataset)
    original = copy.deepcopy(package)
    view = build_view(package)
    assert view == build_view(package)
    view.display["risk"]["value"] = "changed"
    assert build_view(package) == view and package == original
    assert view.fixture_only and view.case_id.startswith("SYNTHETIC-UI-")


def test_fixture_display_capabilities_and_limits() -> None:
    view = build_view(fixture_package())
    for capability in ("graph", "transactions", "timeline", "report"):
        assert view.capability(capability).status == "SUPPORTED"
    graph = view.capability("graph").value
    assert len(graph["nodes"]) <= 10 and len(graph["edges"]) <= 15
    p = fixture_package()
    display = p["content"]["structure"]["value"]["content"]["dashboard_display"]
    display["graph"]["edges"][0]["source"] = "nonexistent"
    with pytest.raises(ValueError, match="UNKNOWN_ENDPOINT"):
        validate_display(display)
    display["graph"]["nodes"] *= 101
    with pytest.raises(ValidationError):
        validate_display(display)


def test_corrupt_hash_and_label_injection_fail() -> None:
    package = fixture_package()
    package["content"]["target_unit"] = "tampered"
    with pytest.raises(ValueError, match="HASH_MISMATCH"):
        build_view(package)
    package = fixture_package()
    package["content"]["prediction"]["value"]["ground_truth"] = 1
    rehash(package)
    with pytest.raises(ValueError, match="LABEL_LEAKAGE"):
        build_view(package)


def test_cache_invalidation() -> None:
    package = fixture_package()
    old = build_view(package)
    package["content"]["prediction"]["value"]["raw_score"] = 0.25
    rehash(package)
    new = build_view(package)
    assert old.package_hash != new.package_hash
    assert new.capability("risk").value["base_score"] == 0.25
    assert old.capability("risk").value["base_score"] == 0.4


def test_feedback_append_resume_and_isolation(tmp_path: Path) -> None:
    view = build_view(fixture_package())
    original = view.display_json
    first = append_event(
        tmp_path, view, "FEEDBACK_SUBMITTED", feedback_type="UNCLEAR", comment="Fixture test only"
    )
    second = append_event(tmp_path, view, "REVIEW_STATE_CHANGED", workflow_action="IN_REVIEW")
    assert first["event_id"] != second["event_id"]
    assert len(history(tmp_path, view)) == 2
    assert review_state(tmp_path, view) == "IN_REVIEW"
    assert view.display_json == original
    assert not (tmp_path / "data/dashboard/phase20_feedback/real").exists()
    with pytest.raises(ValidationError):
        append_event(tmp_path, view, "FEEDBACK_SUBMITTED", feedback_type="FRAUD")
    with pytest.raises(ValidationError):
        append_event(tmp_path, view, "FEEDBACK_SUBMITTED", feedback_type="USEFUL", rating=0)
    with pytest.raises(ValidationError):
        append_event(tmp_path, view, "REVIEW_STATE_CHANGED", workflow_action="CONFIRMED_CRIME")
    assert len(history(tmp_path, view)) == 2


def test_exports_redact_and_preserve_blocked_report() -> None:
    package = fixture_package(full=False)
    package["content"]["governance"]["value"]["artifact_path"] = "C:\\private\\secret.json"
    view = build_view_after_rehash(package)
    timestamp = "2026-09-14T00:00:00+00:00"
    exported = export_json(view, timestamp)
    markdown = export_markdown(view, timestamp)
    assert exported == export_json(view, timestamp)
    assert "private" not in exported and "artifact_path" not in exported
    assert view.package_hash in exported and view.package_hash in markdown
    for text in (exported, markdown):
        assert "NO GENERATED REPORT AVAILABLE FOR THIS CASE" in text
        assert "Not a legal determination" in text and "Human review required" in text


def build_view_after_rehash(package: dict[str, Any]) -> Any:
    rehash(package)
    return build_view(package)


@pytest.mark.parametrize(
    "path",
    [
        "../escape.json",
        "annotator_a.jsonl",
        "annotator_b.jsonl",
        "adjudication.jsonl",
        "qrels.json",
        "phase16/anything",
    ],
)
def test_forbidden_paths_fail_before_open(tmp_path: Path, path: str) -> None:
    with pytest.raises(ValueError):
        bounded_path(tmp_path, path)


def test_queue_filters_and_no_cross_dataset_ranking() -> None:
    views = [build_view(fixture_package(d)) for d in ("ethereum", "amlsim", "elliptic2")]
    assert [v.dataset for v in filter_cases(views)] == ["amlsim", "elliptic2", "ethereum"]
    assert len(filter_cases(views, dataset="ethereum")) == 1
    assert len(filter_cases(views, search="SYNTHETIC-UI-amlsim")) == 1
    assert len(filter_cases(views, capability="risk")) == 2
    assert filter_cases(views, search="not-a-case") == []
    assert len(filter_cases(views, governance="TIER_C_LOW_CONFIDENCE_REVIEW")) == 2


class Recorder:
    """Literal presentation recorder; it is not a browser or Streamlit runtime test."""

    def __init__(self) -> None:
        self.values: list[str] = []

    def __getattr__(self, name: str) -> Any:
        def record(*args: Any, **kwargs: Any) -> Any:
            self.values.extend(str(a) for a in args)
            if name == "columns":
                return [self] * (args[0] if isinstance(args[0], int) else len(args[0]))
            if name == "selectbox":
                return args[1][0]
            return self

        return record

    def __enter__(self) -> Recorder:
        return self

    def __exit__(self, *args: Any) -> None:
        pass


def test_absence_abstention_and_evidence_presentation() -> None:
    st = Recorder()
    view = build_view(fixture_package(full=False))
    risk_panel(st, view)
    structure_panel(st, view)
    timeline_panel(st, view)
    report_panel(st, view)
    evidence_panel(st, view, historical=True)
    text = " ".join(st.values)
    assert "MODEL ABSTAINED" in text
    assert "TRANSACTION DETAIL NOT AVAILABLE" in text
    assert "EVENT-LEVEL TIMESTAMPS NOT AVAILABLE" in text
    assert "REPORT UNAVAILABLE" in text
    assert "HISTORICAL CASE CANDIDATES" in text
    assert "CHARGED_NOT_CONVICTED" in text
    assert "FICTIONAL AUTHORITY" in text and "2026-01-01" in text
    st = Recorder()
    risk_panel(st, build_view(fixture_package("amlsim")))
    assert "NO CANONICAL SAVED PREDICTION" in " ".join(st.values)
    assert "0%" not in " ".join(st.values)


def test_future_fixture_report_panel() -> None:
    st = Recorder()
    report_panel(st, build_view(fixture_package()))
    assert "SYNTHETIC UI FIXTURE REPORT" in " ".join(st.values)
    assert "non conclusion notice" in " ".join(st.values)


def test_real_packages_no_raw_or_phase16_access(monkeypatch: pytest.MonkeyPatch) -> None:
    if not (ROOT / "data/investigations/phase19-provisional-v1-locked").exists():
        pytest.skip("Lawful local Phase19 packages unavailable")
    reads: list[str] = []
    original = builtins.open
    original_io = io.open

    def guard(delegate: Any) -> Any:
        def checked(file: Any, *args: Any, **kwargs: Any) -> Any:
            if isinstance(file, (str, Path)):
                name = str(file).lower().replace("\\", "/")
                assert not any(
                    s in name
                    for s in ("annotator_", "adjudication", "qrels", "data/raw/", "data/prepared/")
                ), name
                reads.append(name)
            return delegate(file, *args, **kwargs)

        return checked

    monkeypatch.setattr(builtins, "open", guard(original))
    monkeypatch.setattr(io, "open", guard(original_io))
    loaded = load_cases(ROOT)
    views = [build_view(json.loads(p)) for p in loaded.packages]
    assert len(views) == 18 and not loaded.errors
    assert Counter(v.dataset for v in views) == {"ethereum": 6, "elliptic2": 6, "amlsim": 6}
    assert all(v.pipeline_status == "PARTIAL_PROVIDER_BLOCKED" for v in views)
    assert all(v.capability("report").value is None for v in views)
    assert all(v.capability("graph").value is None for v in views)
    assert all(v.capability("transactions").value is None for v in views)
    assert all(v.capability("timeline").value is None for v in views)
    for v in views:
        if v.dataset == "amlsim":
            assert v.capability("risk").value is None
        else:
            assert v.capability("risk").value is not None
        assert "ground_truth" not in v.display_json
        assert "artifact_path" not in export_json(v)
    assert any("package.json" in p for p in reads)


def test_real_case_quarantine_and_strict_gate(tmp_path: Path) -> None:
    if not (ROOT / "data/investigations/phase19-provisional-v1-locked").exists():
        pytest.skip("Local packages absent")
    loaded = load_cases(ROOT)
    for raw in loaded.packages:
        package = json.loads(raw)
        directory = tmp_path / package["content"]["case_id"]
        directory.mkdir()
        (directory / "package.json").write_text(raw, encoding="utf-8")
    first = json.loads(loaded.packages[0])["content"]["case_id"]
    (tmp_path / first / "package.json").write_text("{broken", encoding="utf-8")
    quarantined = load_cases(ROOT, tmp_path, strict=False)
    assert len(quarantined.packages) == 17 and len(quarantined.errors) == 1
    with pytest.raises(ValueError, match="VALIDATION FAILED"):
        load_cases(ROOT, tmp_path)


def test_persistent_banner_contract() -> None:
    assert "Human review is required" in BANNER
    assert "No real generated investigation report" in BANNER


def test_report_content_hash_is_checked() -> None:
    package = fixture_package()
    package["content"]["report"]["value"]["content"]["model_risk_summary"] = "tampered"
    rehash(package)
    with pytest.raises(ValueError, match="REPORT_HASH_MISMATCH"):
        build_view(package)


def test_feedback_failed_publish_preserves_existing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import os

    view = build_view(fixture_package())
    append_event(tmp_path, view, "CASE_OPENED")

    def fail(*args: Any, **kwargs: Any) -> None:
        raise OSError("fixture publication failure")

    monkeypatch.setattr(os, "replace", fail)
    with pytest.raises(OSError):
        append_event(tmp_path, view, "CASE_OPENED")
    assert len(history(tmp_path, view)) == 1
    assert not list(tmp_path.rglob("*.tmp"))


def test_registered_evidence_metadata_and_context_references() -> None:
    if not (ROOT / "data/investigations/phase19-provisional-v1-locked").exists():
        pytest.skip("Lawful local Phase19 packages unavailable")
    sources = source_metadata(ROOT)
    views = [build_view(json.loads(p), sources) for p in load_cases(ROOT).packages]
    cards = [card for v in views for card in v.display["evidence"]]
    assert all(c["source_title"] != "UNAVAILABLE_IN_PACKAGE" for c in cards)
    assert all(c["rights_status"] != "UNAVAILABLE_IN_PACKAGE" for c in cards)
    assert any(c["reference_id"].startswith("E") for c in cards)
    assert all(c["citation_lineage"].endswith("SEMANTIC SUPPORT NOT ASSESSED") for c in cards)


def test_saved_fixture_packages_are_versioned() -> None:
    for dataset in ("ethereum", "elliptic2", "amlsim"):
        path = ROOT / "tests/fixtures/phase20" / (dataset + ".json")
        assert json.loads(path.read_text(encoding="utf-8")) == fixture_package(dataset)


def test_config_schema_refuses_remote_or_mutable_policy(tmp_path: Path) -> None:
    import yaml

    from cetra_aml.dashboard.loader import CONFIG, configuration

    config = yaml.safe_load((ROOT / CONFIG).read_text(encoding="utf-8"))
    config["offline_only"] = False
    config["fingerprint"] = fingerprint({k: v for k, v in config.items() if k != "fingerprint"})
    destination = tmp_path / CONFIG
    destination.parent.mkdir(parents=True)
    destination.write_text(yaml.safe_dump(config), encoding="utf-8")
    with pytest.raises(ValidationError):
        configuration(tmp_path)


def test_runtime_guard_rejects_remote_before_socket_io() -> None:
    import subprocess
    import sys

    code = """
import sys
from cetra_aml.dashboard.runtime import install_network_guard
install_network_guard()
for event, args in [('socket.connect', (None, ('203.0.113.1', 443))),
                    ('socket.sendto', (None, b'x', ('203.0.113.1', 443))),
                    ('socket.getaddrinfo', ('example.invalid', 443, 0, 0, 0))]:
    try:
        sys.audit(event, *args)
    except PermissionError:
        pass
    else:
        raise AssertionError(event)
sys.audit('socket.connect', None, ('127.0.0.1', 8501))
print('LOOPBACK_ONLY_GUARD_PASSED')
"""
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, timeout=20
    )
    assert result.returncode == 0, result.stderr
    assert "LOOPBACK_ONLY_GUARD_PASSED" in result.stdout


def test_runtime_environment_and_install_firewall() -> None:
    import yaml

    from cetra_aml.schema_validation import validate_record

    environment = json.loads(
        (ROOT / "evaluation_registry/phase20_dashboard_environment.json").read_text(
            encoding="utf-8"
        )
    )
    validate_record(environment, "phase20_environment")
    assert environment["scientific_packages_before"] == environment["scientific_packages_after"]
    firewall = yaml.safe_load(
        (ROOT / "evaluation_registry/phase20_firewall.yaml").read_text(encoding="utf-8")
    )
    validate_record(firewall, "phase20_firewall")
    environment["torch_installed_in_dashboard"] = True
    with pytest.raises(ValidationError):
        validate_record(environment, "phase20_environment")
    firewall["prohibited_actions"]["external_network_calls"] = True
    with pytest.raises(ValidationError):
        validate_record(firewall, "phase20_firewall")
