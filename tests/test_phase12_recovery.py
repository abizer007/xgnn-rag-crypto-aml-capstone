"""Offline recovery regressions: identity, deduplication, API selection and immutability."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from cetra_aml.knowledge.provenance import ROOT, file_sha256, freeze_json, read
from cetra_aml.knowledge.recovery import (
    FATF_RULES,
    SNAPSHOT,
    V1_FINGERPRINT,
    identify_fatf_pages,
    inspect_manual_inputs,
    inspect_manual_pdf,
    match_doj,
    validate_recovery,
)


@pytest.mark.parametrize("sid", FATF_RULES)
def test_manual_internal_identity(sid: str) -> None:
    title, version, cite = FATF_RULES[sid]
    assert (
        identify_fatf_pages(
            [title + " " + version, "Financial Action Task Force FATF Citing reference " + cite]
        )["source_id"]
        == sid
    )
    with pytest.raises(ValueError):
        identify_fatf_pages(
            [title + " stale 1999", "Financial Action Task Force FATF Citing reference " + cite]
        )


def test_wrong_pdf(tmp_path: Path) -> None:
    path = tmp_path / "official.pdf"
    path.write_bytes(b"<html>bot verification</html>")
    with pytest.raises(ValueError, match="magic"):
        inspect_manual_pdf(path)


def test_duplicate_retained(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    a = tmp_path / "a.pdf"
    b = tmp_path / "b.pdf"
    a.write_bytes(b"%PDF-fixture")
    b.write_bytes(a.read_bytes())
    calls = []

    def probe(path: Path) -> dict[str, str]:
        calls.append(path)
        return {"source_id": "fixture", "filename": path.name, "raw_sha256": file_sha256(path)}

    monkeypatch.setattr("cetra_aml.knowledge.recovery.inspect_manual_pdf", probe)
    rows = inspect_manual_inputs([a, b])
    assert len(calls) == 1 and rows[1]["input_status"] == "DUPLICATE_IDENTICAL_MANUAL_INPUT"
    assert a.exists() and b.exists()


def api_fixture() -> tuple[dict[str, object], dict[str, str]]:
    expected = {
        "source_id": "DOJ_AUDIA6_2026",
        "canonical_title": "Exact title",
        "publication_date": "2026-06-11",
        "official_url": "https://www.justice.gov/opa/pr/exact",
        "procedural_status": "CHARGED",
    }
    row = {
        "title": "Exact title",
        "date": int(datetime(2026, 6, 11, tzinfo=UTC).timestamp()),
        "url": expected["official_url"],
        "uuid": "39d0fe1d-8be2-4a1a-83c1-8501c4f9b51b",
        "body": "The defendant is charged; these are allegations. " * 10,
    }
    return row, expected


def envelope(row: dict[str, object]) -> bytes:
    return json.dumps({"metadata": {"responseInfo": {"status": 200}}, "results": [row]}).encode()


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("title", "Almost exact title"),
        ("date", 1),
        ("url", "https://www.justice.gov/opa/pr/other"),
        ("uuid", "invalid"),
        ("body", "bot verification " + "charged allegations " * 30),
        ("body", "sentenced " * 40),
    ],
)
def test_api_rejects_wrong_identity(field: str, value: object) -> None:
    row, expected = api_fixture()
    row[field] = value
    with pytest.raises(ValueError):
        match_doj(envelope(row), expected)


def test_api_preserves_procedure_and_body() -> None:
    row, expected = api_fixture()
    raw = envelope(row)
    result = match_doj(raw, expected)
    assert result["procedural_status"] == "CHARGED"
    assert result["body_chars"] == len(str(row["body"])) and envelope(row) == raw


def test_freeze_is_immutable(tmp_path: Path) -> None:
    path = tmp_path / "snapshot.json"
    freeze_json(path, {"a": 1})
    before = path.read_bytes()
    freeze_json(path, {"a": 1})
    with pytest.raises(ValueError):
        freeze_json(path, {"a": 2})
    assert path.read_bytes() == before


def test_recovery_tracked_gate() -> None:
    assert read(ROOT / "knowledge_registry/phase12_snapshot.json")["fingerprint"] == V1_FINGERPRINT
    validate_recovery(require_ready=True)
    assert read(ROOT / SNAPSHOT)["grounding_ready"] is False


def test_frozen_build_reuses_without_network(monkeypatch: pytest.MonkeyPatch) -> None:
    import runpy
    import urllib.request

    module = runpy.run_path(str(ROOT / "scripts/recover_phase12.py"))
    calls = []

    def verified(*args: object, **kwargs: object) -> None:
        calls.append("validated")

    def forbidden(*args: object, **kwargs: object) -> None:
        raise AssertionError("network forbidden on reuse")

    module["build"].__globals__["validate_recovery"] = verified
    monkeypatch.setattr(urllib.request, "urlopen", forbidden)
    module["build"]()
    assert calls == ["validated"]


def test_api_ambiguous_match_rejected() -> None:
    row, expected = api_fixture()
    payload = json.loads(envelope(row))
    payload["results"].append(row)
    with pytest.raises(ValueError, match="ambiguous"):
        match_doj(json.dumps(payload).encode(), expected)


def test_manual_requires_native_identity() -> None:
    with pytest.raises(ValueError):
        identify_fatf_pages(["", ""])


def test_raw_tree_ignored() -> None:
    import subprocess

    result = subprocess.run(
        [
            "git",
            "check-ignore",
            "data/knowledge/manual_inbox/fixture.pdf",
            "data/knowledge/phase12-corpus-v2-2026-09-06/api/fixture.json",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0 and len(result.stdout.splitlines()) == 2
