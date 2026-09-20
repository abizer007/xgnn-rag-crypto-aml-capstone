"""Constrained parent access, atomic writes and hash-chained audit records."""

from __future__ import annotations

import importlib
import json
import os
import platform
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from cetra_aml.knowledge.grounded_context import canonical
from cetra_aml.knowledge.provenance import file_sha256, fingerprint, require


@contextmanager
def batch_lock(output: Path) -> Iterator[None]:
    """Hold an OS-released advisory lock; a second writer fails before audit access."""
    output.mkdir(parents=True, exist_ok=True)
    with (output / "batch.lock").open("a+b") as stream:
        if stream.tell() == 0:
            stream.write(b"0")
            stream.flush()
        stream.seek(0)
        if os.name == "nt":
            import msvcrt

            try:
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                raise ValueError("BATCH_ALREADY_RUNNING") from None
        else:
            fcntl = importlib.import_module("fcntl")

            try:
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                raise ValueError("BATCH_ALREADY_RUNNING") from None
        try:
            yield
        finally:
            stream.seek(0)
            if os.name == "nt":
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


def safe_parent(root: Path, relative: str) -> Path:
    """Deny annotation/qrel paths before opening, including path escapes and symlinks."""
    normalized = relative.replace("\\", "/")
    forbidden = ("annotator", "adjudication", "qrels", "human_labels", "phase16")
    require(not any(x in normalized.lower() for x in forbidden), "PHASE16_FIREWALL")
    path = (root / normalized).resolve()
    require(root.resolve() in path.parents, "PARENT_PATH_ESCAPE")
    require(not any(x in str(path).lower() for x in forbidden), "PHASE16_FIREWALL")
    return path


def verify_bindings(root: Path, bindings: dict[str, str]) -> None:
    """Missing or changed parents fail closed; no replacement or recomputation."""
    for relative, checksum in bindings.items():
        path = safe_parent(root, relative)
        require(path.is_file(), f"UNAVAILABLE_PARENT_ARTIFACT:{relative}:{checksum}")
        require(file_sha256(path) == checksum, f"CHECKSUM_MISMATCH:{relative}:{checksum}")


def atomic_json(path: Path, value: Any) -> None:
    """Flush a sibling temporary file before atomic replacement; preserve prior on failure."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    try:
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(canonical(value) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def audit_events(path: Path) -> list[dict[str, Any]]:
    """Verify ordered, unique, append-only chained events; malformed tail fails closed."""
    if not path.exists():
        return []
    events = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    previous = None
    ids: set[str] = set()
    for index, event in enumerate(events):
        require(event["sequence"] == index and event["previous_hash"] == previous, "AUDIT_CHAIN")
        require(event["event_id"] not in ids, "AUDIT_DUPLICATE")
        require(
            event["event_hash"]
            == fingerprint({k: v for k, v in event.items() if k != "event_hash"}),
            "AUDIT_HASH",
        )
        ids.add(event["event_id"])
        previous = event["event_hash"]
    return events


class AuditLog:
    """Single-writer append-only audit log containing hashes, never evidence text."""

    def __init__(self, path: Path, run_id: str) -> None:
        self.path, self.run_id = path, run_id
        self.events = audit_events(path)

    def emit(
        self,
        case_id: str | None,
        stage: str,
        event_type: str,
        status: str,
        input_hash: str | None = None,
        output_hash: str | None = None,
        duration: float | None = None,
        error: str | None = None,
        parent_run_id: str | None = None,
    ) -> None:
        """Append one event; callers pass only pseudonymous case IDs and error codes."""
        event = {
            "event_id": uuid.uuid4().hex,
            "run_id": self.run_id,
            "case_id": case_id,
            "stage": stage,
            "event_type": event_type,
            "status": status,
            "timestamp": datetime.now(UTC).isoformat(),
            "input_fingerprint": input_hash,
            "output_fingerprint": output_hash,
            "duration": duration,
            "error_code": error,
            "software_version": "phase19-v1",
            "python": platform.python_version(),
            "sequence": len(self.events),
            "parent_run_id": parent_run_id,
            "previous_hash": self.events[-1]["event_hash"] if self.events else None,
        }
        event["event_hash"] = fingerprint(event)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(canonical(event) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        self.events.append(event)
