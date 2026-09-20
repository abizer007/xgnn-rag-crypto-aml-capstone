"""Keyboard UX checks using only temporary synthetic annotation packages."""

from __future__ import annotations

import json
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from cetra_aml.knowledge import annotation_terminal as terminal
from cetra_aml.knowledge import human_annotation as annotation
from cetra_aml.knowledge.human_protocol import MANIFEST, PRIVATE, PROTOCOL, SCHEMA
from cetra_aml.knowledge.provenance import ROOT, file_sha256, fingerprint, freeze_json


@pytest.fixture
def workload(tmp_path: Path) -> tuple[Path, dict[str, Any], list[dict[str, Any]]]:
    schema_path = tmp_path / SCHEMA
    schema_path.parent.mkdir(parents=True)
    schema_path.write_bytes((ROOT / SCHEMA).read_bytes())
    items = [
        {
            "candidate_id": f"SYNTHETIC_ONLY_{i}",
            "query_id": "SYNTHETIC_QUERY",
            "query_text": "Synthetic query only.\n\nSecond query paragraph.",
            "dataset": "amlsim",
            "evidence_text": "Synthetic evidence only.\n\n" + "Long intact text. " * 20,
            "source_authority": "SYNTHETIC_AUTHORITY",
            "source_title": "SYNTHETIC_TITLE",
            "publication_date": "UNKNOWN",
            "currentness": "UNKNOWN",
            "procedural_status": "SYNTHETIC_STATUS",
            "pages": [1, 2],
            "section": "Synthetic section",
            "section_caution": "HEURISTIC_METADATA",
        }
        for i in range(6)
    ]
    freeze_json(tmp_path / PRIVATE / "package.json", items)
    freeze_json(tmp_path / PRIVATE / "evaluator_mapping.json", {"private": "DO_NOT_DISPLAY"})
    protocol = {
        "freeze_timestamp": "2020-01-01T00:00:00+00:00",
        "package_sha256": file_sha256(tmp_path / PRIVATE / "package.json"),
        "mapping_sha256": file_sha256(tmp_path / PRIVATE / "evaluator_mapping.json"),
    }
    protocol["fingerprint"] = fingerprint(protocol)
    freeze_json(tmp_path / PROTOCOL, protocol)
    freeze_json(tmp_path / MANIFEST, {"candidate_ids": [i["candidate_id"] for i in items]})
    return tmp_path, protocol, items


def authenticate(monkeypatch: pytest.MonkeyPatch, *extra: str) -> None:
    responses = iter(("HUMAN INDEPENDENT", "synthetic-person-code", *extra))
    monkeypatch.setattr("builtins.input", lambda _: next(responses))


def keys(monkeypatch: pytest.MonkeyPatch, sequence: str) -> None:
    responses = iter(sequence)
    monkeypatch.setattr(annotation, "read_key", lambda: next(responses))


@pytest.mark.parametrize("key", ["0", "1", "2", "3", "X"])
def test_single_key_saves_and_advances(
    workload: tuple, monkeypatch: pytest.MonkeyPatch, key: str
) -> None:
    root, protocol, items = workload
    authenticate(monkeypatch, "", "Human supplied synthetic rendering failure")
    calls = 0
    synced = []
    real_fsync = annotation.os.fsync

    def sync(fd: int) -> None:
        real_fsync(fd)
        synced.append(fd)

    def next_key() -> str:
        nonlocal calls
        calls += 1
        if calls == 1:
            return key
        records = annotation.raw_records("ANN_A", items, protocol, root)
        assert len(records) == 1
        assert synced  # Already synced before another key is requested.
        return "Q"

    shown = []
    monkeypatch.setattr(annotation.os, "fsync", sync)
    monkeypatch.setattr(annotation, "read_key", next_key)
    monkeypatch.setattr(annotation, "show_item", lambda item, *_: shown.append(item))
    annotation.annotate("ANN_A", root)
    rows = annotation.raw_records("ANN_A", items, protocol, root)
    assert rows[0]["judgment"] == ("X" if key == "X" else int(key))
    assert rows[0]["note"] == ("Human supplied synthetic rendering failure" if key == "X" else "")
    assert shown == items[:2]
    assert calls == 2
    assert not annotation.annotation_path("ANN_A", root).with_suffix(".lock").exists()


def test_resume_preserves_existing_bytes_and_isolates_humans(
    workload: tuple, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    root, protocol, items = workload
    authenticate(monkeypatch)
    keys(monkeypatch, "2Q")
    annotation.annotate("ANN_A", root)
    path = annotation.annotation_path("ANN_A", root)
    before = path.read_bytes()
    session_before = path.with_suffix(".session.json").read_bytes()
    shown = []
    monkeypatch.setattr(annotation, "show_item", lambda item, *_: shown.append(item))
    keys(monkeypatch, "3Q")
    annotation.annotate("ANN_A", root)
    assert shown == items[1:3]
    assert path.read_bytes().startswith(before)
    assert path.with_suffix(".session.json").read_bytes() == session_before
    a_bytes = path.read_bytes()
    responses = iter(("HUMAN INDEPENDENT", "different-synthetic-person"))
    monkeypatch.setattr("builtins.input", lambda _: next(responses))
    keys(monkeypatch, "1Q")
    annotation.annotate("ANN_B", root)
    assert path.read_bytes() == a_bytes
    assert len(annotation.raw_records("ANN_B", items, protocol, root)) == 1
    capsys.readouterr()
    annotation.annotate("ANN_A", root, status_only=True)
    status = json.loads(capsys.readouterr().out)
    assert status == {
        "completed": 2,
        "total": 6,
        "remaining": 4,
        "last_saved": annotation.raw_records("ANN_A", items, protocol, root)[-1]["timestamp"],
    }
    assert path.read_bytes() == a_bytes


def test_invalid_help_progress_quit_never_judge(
    workload: tuple, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    root, protocol, items = workload
    authenticate(monkeypatch)
    keys(monkeypatch, "\n9?PQ")
    shown = []
    monkeypatch.setattr(annotation, "show_item", lambda item, *_: shown.append(item))
    annotation.annotate("ANN_A", root)
    assert annotation.raw_records("ANN_A", items, protocol, root) == []
    assert not annotation.annotation_path("ANN_A", root).exists()
    assert shown == items[:1]
    output = capsys.readouterr().out
    assert output.count("Invalid key.") == 2
    assert "0 saved" in output
    assert terminal.RUBRIC in output


def test_display_preserves_all_blinded_content(
    workload: tuple, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _, _, items = workload
    monkeypatch.setattr(
        terminal.shutil, "get_terminal_size", lambda **_: SimpleNamespace(columns=60)
    )
    terminal.show_item(items[0], 124, 1365)
    output = capsys.readouterr().out
    assert "Item 125 / 1365\n9.1% complete\n124 saved" in output
    assert output.index("QUERY") < output.index("EVIDENCE")
    for key, value in items[0].items():
        rendered = str(value) if key in ("query_text", "evidence_text") else f"{key}: {value}"
        assert terminal.wrap_text(rendered, 60) in output
    assert "\n\nSecond query paragraph." in output
    for hidden in (
        "retrieval method",
        "rank:",
        "score:",
        "RRF",
        "model identity",
        "true_label",
        "DO_NOT_DISPLAY",
    ):
        assert hidden not in output
    assert output.rstrip().endswith(terminal.LEGEND)


def test_windows_keyboard_needs_no_enter(monkeypatch: pytest.MonkeyPatch) -> None:
    responses = iter(("0", "1", "2", "3", "x", "q", "\xe0", "3"))
    monkeypatch.setattr(terminal.sys, "platform", "win32")
    monkeypatch.setattr(terminal.sys.stdin, "isatty", lambda: True)
    monkeypatch.setitem(sys.modules, "msvcrt", SimpleNamespace(getwch=lambda: next(responses)))
    assert [terminal.read_key() for _ in range(7)] == ["0", "1", "2", "3", "X", "Q", ""]


def test_interrupt_and_lock_preserve_saved_rows(
    workload: tuple, monkeypatch: pytest.MonkeyPatch
) -> None:
    root, protocol, items = workload
    authenticate(monkeypatch)
    keys(monkeypatch, "0Q")
    annotation.annotate("ANN_A", root)
    path = annotation.annotation_path("ANN_A", root)
    before = path.read_bytes()
    lock = path.with_suffix(".lock")
    lock.write_text("synthetic-lock")
    with pytest.raises(FileExistsError):
        annotation.annotate("ANN_A", root)
    assert lock.read_text() == "synthetic-lock"
    lock.unlink()

    def interrupt() -> str:
        raise KeyboardInterrupt

    monkeypatch.setattr(annotation, "read_key", interrupt)
    annotation.annotate("ANN_A", root)
    assert path.read_bytes() == before
    assert not lock.exists()
    assert len(annotation.raw_records("ANN_A", items, protocol, root)) == 1


def test_note_is_human_supplied_and_reset(workload: tuple, monkeypatch: pytest.MonkeyPatch) -> None:
    root, protocol, items = workload
    authenticate(monkeypatch, "Synthetic human note")
    keys(monkeypatch, "N12Q")
    annotation.annotate("ANN_A", root)
    rows = annotation.raw_records("ANN_A", items, protocol, root)
    assert [r["note"] for r in rows] == ["Synthetic human note", ""]


def test_tampered_package_fails_before_display(
    workload: tuple, monkeypatch: pytest.MonkeyPatch
) -> None:
    root, _, _ = workload
    path = root / PRIVATE / "package.json"
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ValueError, match="package checksum"):
        annotation.annotate("ANN_A", root)
    assert not annotation.annotation_path("ANN_A", root).with_suffix(".lock").exists()


def test_status_cli_is_read_only(
    workload: tuple, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    root, _, _ = workload
    original = annotation.annotate
    monkeypatch.setattr(
        annotation,
        "annotate",
        lambda annotator, *, status_only: original(annotator, root, status_only=status_only),
    )
    monkeypatch.setattr(sys, "argv", ["annotate_phase16.py", "--annotator", "ANN_A", "--status"])
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    runpy.run_path(str(ROOT / "scripts/annotate_phase16.py"), run_name="__main__")
    assert json.loads(capsys.readouterr().out) == {
        "completed": 0,
        "total": 6,
        "remaining": 6,
        "last_saved": None,
    }
    assert {p: p.read_bytes() for p in root.rglob("*") if p.is_file()} == before


@pytest.mark.parametrize(
    ("responses", "error"),
    [(["NO"], "human attestation"), (["HUMAN INDEPENDENT", "short"], "person code")],
)
def test_authentication_gates_unchanged(
    workload: tuple, monkeypatch: pytest.MonkeyPatch, responses: list[str], error: str
) -> None:
    root, _, _ = workload
    answers = iter(responses)
    monkeypatch.setattr("builtins.input", lambda _: next(answers))
    with pytest.raises(ValueError, match=error):
        annotation.annotate("ANN_A", root)
    path = annotation.annotation_path("ANN_A", root)
    assert not path.exists()
    assert not path.with_suffix(".session.json").exists()
    assert not path.with_suffix(".lock").exists()
