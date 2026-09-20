"""Offline integration failure, provenance, capability and recovery regressions."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import pytest

from cetra_aml.integration.adapters import ContrastiveTemporalAdapter
from cetra_aml.integration.contracts import Evidence, Status
from cetra_aml.integration.fixtures import FixtureSources
from cetra_aml.integration.package import validate_package
from cetra_aml.integration.pipeline import process_case
from cetra_aml.integration.storage import (
    AuditLog,
    atomic_json,
    audit_events,
    safe_parent,
    verify_bindings,
)
from cetra_aml.knowledge.provenance import ROOT, file_sha256, fingerprint, read


def run(
    source: FixtureSources, tmp_path: Path, dataset: str = "ethereum", **kwargs: Any
) -> dict[str, Any]:
    """Execute the common runtime with synthetic source objects."""
    return process_case(
        source,
        next(c for c in source.cases if c["dataset"] == dataset),
        tmp_path,
        AuditLog(tmp_path / "audit.jsonl", "test-run"),
        **kwargs,
    )


@pytest.mark.parametrize("dataset", ["ethereum", "elliptic2", "amlsim"])
def test_partial_packages_and_idempotence(tmp_path: Path, dataset: str) -> None:
    source = FixtureSources()
    row = run(source, tmp_path, dataset)
    assert row["status"] == "PARTIAL_PROVIDER_BLOCKED"
    path = Path(row["package_path"])
    before = path.stat().st_mtime_ns
    package = read(path)
    validate_package(package)
    assert package["content"]["report"]["value"] is None
    assert package["content"]["report_safety"]["reason"] == "NOT_APPLICABLE_NO_REPORT"
    if dataset == "amlsim":
        assert package["content"]["prediction"]["value"] is None
    rerun = run(source, tmp_path, dataset)
    assert rerun["cache_hit"] and rerun["package_hash"] == row["package_hash"]
    assert path.stat().st_mtime_ns == before
    independent = run(source, tmp_path / "independent", dataset)
    assert independent["package_hash"] == row["package_hash"]


@pytest.mark.parametrize("stage", ["governance", "retrieval", "investigation_context"])
def test_interrupt_resume(tmp_path: Path, stage: str) -> None:
    source = FixtureSources()
    failure = run(source, tmp_path, interrupt_after=stage)
    assert failure["status"] == "FAILED_RUNTIME"
    source.calls.clear()
    resumed = run(source, tmp_path)
    assert stage in resumed["reused_stages"] and stage not in source.calls
    fresh = run(source, tmp_path / "fresh")
    assert resumed["package_hash"] == fresh["package_hash"]
    events = audit_events(tmp_path / "audit.jsonl")
    assert any(e["event_type"] == "STAGE_FAILED" for e in events)
    assert any(e["event_type"] == "PIPELINE_RESUMED" for e in events)


def test_stale_package_and_checkpoint(tmp_path: Path) -> None:
    source = FixtureSources()
    run(source, tmp_path)
    source.config["version"] = "changed"
    assert run(source, tmp_path)["error_code"] == "STALE_PACKAGE_INPUT"
    other = tmp_path / "interrupted"
    run(source, other, interrupt_after="governance")
    path = other / "fixture-ethereum/governance.checkpoint.json"
    bad = read(path)
    bad["result"]["value"]["base_score"] = 0.1
    atomic_json(path, bad)
    assert run(source, other)["error_code"] == "CHECKPOINT_HASH"


@pytest.mark.parametrize("stage", ["prediction", "retrieval"])
def test_case_isolation(tmp_path: Path, stage: str) -> None:
    source = FixtureSources()
    source.failures["fixture-ethereum"] = stage
    assert run(source, tmp_path)["status"].startswith("FAILED")
    assert run(source, tmp_path, "elliptic2")["status"] == "PARTIAL_PROVIDER_BLOCKED"


def test_profile_blocked_null_and_unavailable_explanation(tmp_path: Path) -> None:
    row = run(FixtureSources(), tmp_path)
    for profile in row["profiles"]:
        if profile["stage"] in ("report", "report_safety"):
            assert profile["elapsed_seconds"] is None
        else:
            assert profile["elapsed_seconds"] >= 0
        assert profile["cuda_allocated_bytes"] is None
    package = read(Path(row["package_path"]))
    mask = package["content"]["explanation"]["value"]["intrinsic_mask"]
    assert mask["status"] == Status.EVIDENCE_GATED and mask["value"] is None


def test_fixture_report_safety(tmp_path: Path) -> None:
    row = run(FixtureSources(provider_ready=True), tmp_path)
    assert row["status"] == "COMPLETE_WITH_UNAVAILABLE_OPTIONAL_CAPABILITIES"
    package = read(Path(row["package_path"]))
    assert package["content"]["fixture_only"] is True
    assert (
        package["content"]["report_safety"]["value"]["semantic_scope"]
        == "SEMANTIC_SUPPORT_NOT_EVALUATED"
    )


@pytest.mark.parametrize(
    "name",
    [
        "annotator_a.jsonl",
        "annotator_b.jsonl",
        "adjudication.jsonl",
        "qrels.json",
        "../escape.json",
    ],
)
def test_forbidden_access_before_open(tmp_path: Path, name: str) -> None:
    with pytest.raises(ValueError):
        safe_parent(tmp_path, name)


def test_parent_missing_and_hash_mismatch(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="UNAVAILABLE_PARENT_ARTIFACT"):
        verify_bindings(tmp_path, {"missing.json": "a" * 64})
    atomic_json(tmp_path / "saved.json", {"saved": True})
    with pytest.raises(ValueError, match="CHECKSUM_MISMATCH"):
        verify_bindings(tmp_path, {"saved.json": "a" * 64})


def test_atomic_interruption_preserves_prior(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import os

    path = tmp_path / "package.json"
    atomic_json(path, {"before": True})
    before = file_sha256(path)

    def fail(*args: Any) -> None:
        raise OSError("DISK_WRITE_INTERRUPTION_FIXTURE")

    monkeypatch.setattr(os, "replace", fail)
    with pytest.raises(OSError):
        atomic_json(path, {"after": True})
    assert file_sha256(path) == before
    assert not list(tmp_path.glob("*.tmp"))


def test_label_and_schema_corruption(tmp_path: Path) -> None:
    row = run(FixtureSources(), tmp_path)
    package = read(Path(row["package_path"]))
    package["content"]["prediction"]["value"]["ground_truth"] = 1
    package["content_hash"] = fingerprint(package["content"])
    package["package_id"] = "p19-" + package["content_hash"][:24]
    with pytest.raises(ValueError, match="LABEL_LEAKAGE"):
        validate_package(package)


def test_phase6_registered_metadata_and_prediction_fixture() -> None:
    adapter = ContrastiveTemporalAdapter(
        read(ROOT / "evaluation_registry/phase6_evidence.json")["runs"]
    )
    assert len(adapter.runs) == 2
    meta = adapter.metadata(next(iter(adapter.runs)))
    assert "raw_score" not in meta
    prediction = {
        k: meta[k] for k in ("model_id", "dataset", "target_unit", "split_id", "checkpoint_sha256")
    }
    prediction.update(lane="PHASE6_ADAPTER_ONLY", target_id_hash="fictional-target", raw_score=0.4)
    registration = {**prediction, "prediction_fingerprint": fingerprint(prediction)}
    assert adapter.bind_prediction(prediction, registration).status == Status.SUPPORTED
    for key in ("model_id", "dataset", "target_unit", "split_id", "target_id_hash"):
        wrong = copy.deepcopy(prediction)
        wrong[key] = "wrong"
        with pytest.raises(ValueError):
            adapter.bind_prediction(wrong, registration)


@pytest.mark.parametrize("value", [None, {}, []])
def test_absent_evidence_cannot_be_supported(value: Any) -> None:
    with pytest.raises(ValueError):
        Evidence(Status.SUPPORTED, value)


def test_future_provider_recovery_reuses_context(tmp_path: Path) -> None:
    from cetra_aml.integration.recovery import import_fixture_context

    old, new = FixtureSources(), FixtureSources(provider_ready=True)
    row = run(old, tmp_path / "v1")
    before = file_sha256(Path(row["package_path"]))
    import_fixture_context(old, new, old.cases[0], tmp_path / "v1", tmp_path / "v2")
    recovered = run(new, tmp_path / "v2")
    assert recovered["status"].startswith("COMPLETE")
    assert "investigation_context" in recovered["reused_stages"]
    assert "retrieval" not in new.calls and "prediction" not in new.calls
    assert file_sha256(Path(row["package_path"])) == before


@pytest.mark.parametrize("corruption", ["invalid_report_schema", "bad_citation_lineage"])
def test_report_corruption_fails_closed(tmp_path: Path, corruption: str) -> None:
    class BadSource(FixtureSources):
        def report(self, context: dict[str, Any]) -> Evidence:
            result = super().report(context)
            value = result.value
            if corruption == "invalid_report_schema":
                del value["content"]["non_conclusion_notice"]
            else:
                value["citations"][0]["source_sha256"] = "0" * 64
            value["report_hash"] = fingerprint(
                {k: v for k, v in value.items() if k != "report_hash"}
            )
            return Evidence(Status.SUPPORTED, value)

    row = run(BadSource(provider_ready=True), tmp_path)
    assert row["status"].startswith("FAILED")
    assert not (tmp_path / "fixture-ethereum/package.json").exists()


def test_audit_tampering_and_no_content(tmp_path: Path) -> None:
    run(FixtureSources(), tmp_path)
    path = tmp_path / "audit.jsonl"
    text = path.read_text()
    assert "Fictional engineering guidance" not in text and "shap_value" not in text
    path.write_text(text.replace('"sequence":0', '"sequence":99', 1))
    with pytest.raises(ValueError, match="AUDIT_CHAIN"):
        audit_events(path)


def test_real_runtime_has_no_inference_or_label_access(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Exercise all stages with an IO guard; inspect real entry points for inference routes."""
    import inspect

    from cetra_aml.integration import sources

    original = Path.open

    def guarded(path: Path, *args: Any, **kwargs: Any) -> Any:
        assert not any(t in str(path).lower() for t in ("annotator", "adjudication", "qrels"))
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", guarded)
    assert run(FixtureSources(), tmp_path)["status"] == "PARTIAL_PROVIDER_BLOCKED"
    code = inspect.getsource(sources.RealSources)
    for forbidden in (
        ".fit(",
        "AutoModel",
        "generate_structured",
        "RetrievalEngine",
        "LocalModels",
        ".forward(",
    ):
        assert forbidden not in code


def test_frozen_query_family_mapping_and_lane_parent_isolation() -> None:
    """Bind tests to independent saved IDs, avoiding self-consistent invented family codes."""
    from cetra_aml.integration.adapters import align
    from cetra_aml.integration.sources import RealSources

    record = read(ROOT / "knowledge_registry/phase15_cases.json")["payload"]
    queries = read(ROOT / "knowledge_registry/phase15_queries.json")["payload"]
    source = object.__new__(RealSources)
    source.root, source.source_bindings = ROOT, record["source_bindings"]
    for case in record["records"]:
        aligned = align(case, queries, "a" * 64)
        assert len(aligned) == (2 if case["dataset"] == "amlsim" else 3)
        parents = source.case_bindings(case)
        assert parents
        if case["dataset"] == "amlsim":
            assert not any("phase11" in p or "predictions" in p for p in parents)
        if case["dataset"] == "ethereum":
            assert not any("elliptic2" in p or "amlsim" in p for p in parents)
        if case["dataset"] == "elliptic2":
            assert not any("ethereum" in p or "amlsim" in p for p in parents)


def test_batch_excludes_concurrent_writer_and_releases_lock(tmp_path: Path) -> None:
    from cetra_aml.integration.storage import batch_lock

    with batch_lock(tmp_path):
        with pytest.raises(ValueError, match="BATCH_ALREADY_RUNNING"), batch_lock(tmp_path):
            pytest.fail("Second writer was admitted")
    with batch_lock(tmp_path):
        assert (tmp_path / "batch.lock").exists()
