"""Local append-only human annotation, integrity checking, and explicit human gates."""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any

from cetra_aml.knowledge.annotation_terminal import (
    LEGEND,
    RUBRIC,
    progress,
    read_key,
    show_item,
)
from cetra_aml.knowledge.human_protocol import (
    GATE,
    MANIFEST,
    PRIVATE,
    PROTOCOL,
    check_seal,
    now,
    scan_blinding,
    schema,
)
from cetra_aml.knowledge.provenance import (
    ROOT,
    file_sha256,
    fingerprint,
    freeze_json,
    read,
    require,
)


def annotation_path(annotator: str, root: Path = ROOT) -> Path:
    """Resolve fixed pseudonymous paths without accepting arbitrary file names."""
    require(annotator in ("ANN_A", "ANN_B", "ADJUDICATOR"), "unknown annotator")
    return (
        root
        / PRIVATE
        / {
            "ANN_A": "annotator_a.jsonl",
            "ANN_B": "annotator_b.jsonl",
            "ADJUDICATOR": "adjudication.jsonl",
        }[annotator]
    )


def package(root: Path = ROOT) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Verify local blinding and byte integrity before exposing a candidate."""
    protocol = read(root / PROTOCOL)
    check_seal(protocol)
    path = root / PRIVATE / "package.json"
    require(file_sha256(path) == protocol["package_sha256"], "package checksum mismatch")
    require(
        file_sha256(root / PRIVATE / "evaluator_mapping.json") == protocol["mapping_sha256"],
        "private mapping checksum mismatch",
    )
    items = read(path)
    scan_blinding(items)
    require(
        [x["candidate_id"] for x in items] == read(root / MANIFEST)["candidate_ids"],
        "package order changed",
    )
    return protocol, items


def raw_records(
    annotator: str,
    items: list[dict[str, Any]],
    protocol: dict[str, Any],
    root: Path = ROOT,
    *,
    complete: bool = False,
) -> list[dict[str, Any]]:
    """Validate schema, order, hash chain and temporal firewall without assigning grades."""
    path = annotation_path(annotator, root)
    if not path.exists():
        require(not complete, GATE)
        return []
    session = read(path.with_suffix(".session.json"))
    schema(session, "session", root)
    require(
        session["annotator"] == annotator
        and session["protocol_fingerprint"] == protocol["fingerprint"],
        "session mismatch",
    )
    previous = "0" * 64
    timestamp = datetime.fromisoformat(session["started_at"])
    require(
        timestamp > datetime.fromisoformat(protocol["freeze_timestamp"]),
        "PHASE16_EVALUATION_FIREWALL_INVALID",
    )
    lines = path.read_text(encoding="utf-8").splitlines()
    rows = []
    for position, line in enumerate(lines):
        row = json.loads(line)
        schema(row, "annotation", root)
        require(
            type(row["judgment"]) is int or row["judgment"] == "X", "bool/float grade forbidden"
        )
        require(
            row["judgment"] != "X" or bool(row["note"].strip()),
            "X requires a context failure reason",
        )
        require(
            position < len(items) and row["candidate_id"] == items[position]["candidate_id"],
            "missing, duplicate or reordered item",
        )
        require(
            row["position"] == position
            and row["annotator"] == annotator
            and row["protocol_fingerprint"] == protocol["fingerprint"]
            and row["previous_checksum"] == previous,
            "annotation integrity mismatch",
        )
        current = datetime.fromisoformat(row["timestamp"])
        require(
            timestamp <= current and current > datetime.fromisoformat(protocol["freeze_timestamp"]),
            "PHASE16_EVALUATION_FIREWALL_INVALID",
        )
        timestamp = current
        previous = fingerprint(row)
        rows.append(row)
    require(not complete or len(rows) == len(items), GATE)
    return rows


def validate_annotations(root: Path = ROOT) -> dict[str, Any]:
    """Require two completed, independently attested human files for the exact workload."""
    protocol, items = package(root)
    rows = {a: raw_records(a, items, protocol, root, complete=True) for a in ("ANN_A", "ANN_B")}
    sessions = [read(annotation_path(a, root).with_suffix(".session.json")) for a in rows]
    require(
        sessions[0]["person_token_hash"] != sessions[1]["person_token_hash"],
        "distinct human identities required",
    )
    hashes = {a: file_sha256(annotation_path(a, root)) for a in rows}
    require(len(set(hashes.values())) == 2, "copied annotation files")
    return {
        "status": "ANNOTATIONS_VALIDATED",
        "count_per_annotator": len(items),
        "checksums": hashes,
        "first_annotation": min(r[0]["timestamp"] for r in rows.values()),
        "completion_timestamps": {a: r[-1]["timestamp"] for a, r in rows.items()},
        "independence_limit": "Human attestation; software cannot prove independent human identity or cognition",
    }


def annotate(annotator: str, root: Path = ROOT, *, status_only: bool = False) -> None:
    """Display one item at a time; never infer labels or overwrite saved judgments."""
    protocol, items = package(root)
    if annotator == "ADJUDICATOR":
        agreement_path = root / "evaluation_registry/phase16_agreement.json"
        require(agreement_path.exists(), "freeze agreement before adjudication")
        frozen = read(agreement_path)
        require(
            validate_annotations(root)["checksums"] == frozen["annotation_checksums"],
            "raw judgments changed after agreement",
        )
        items = [x for x in items if x["candidate_id"] in frozen["adjudication_required"]]
    path = annotation_path(annotator, root)
    completed = raw_records(annotator, items, protocol, root)
    print(
        json.dumps(
            {
                "completed": len(completed),
                "total": len(items),
                "remaining": len(items) - len(completed),
                "last_saved": completed[-1]["timestamp"] if completed else None,
            }
        )
    )
    if status_only:
        return
    lock = path.with_suffix(".lock")
    with lock.open("x", encoding="utf-8") as stream:
        stream.write(str(os.getpid()))
    try:
        session_path = path.with_suffix(".session.json")
        if not session_path.exists():
            print(
                "Human assessors only. Judge independently without models, other assessors' labels, or evaluator files."
            )
            require(
                input("Type HUMAN INDEPENDENT to attest: ").strip() == "HUMAN INDEPENDENT",
                "human attestation required",
            )
            token = input(
                "Enter your private pseudonymous person code (unique to you; reuse on resume): "
            ).strip()
            require(len(token) >= 8, "use a person code of at least 8 characters")
            session = {
                "schema_version": "1.0.0",
                "annotator": annotator,
                "protocol_fingerprint": protocol["fingerprint"],
                "started_at": now(),
                "human_attestation": True,
                "independent_attestation": True,
                "person_token_hash": fingerprint(["phase16-person", token]),
            }
            schema(session, "session", root)
            freeze_json(session_path, session)
        for position in range(len(completed), len(items)):
            item = items[position]
            show_item(item, len(completed), len(items))
            note = ""
            while True:
                label = read_key()
                if label in ("0", "1", "2", "3", "X", "Q"):
                    break
                if label == "?":
                    print(RUBRIC + "\n" + LEGEND, flush=True)
                elif label == "P":
                    print(progress(len(completed), len(items)), flush=True)
                elif label == "N":
                    note = input("Optional note for this unsaved item: ").strip()
                    print(LEGEND, flush=True)
                else:
                    print("Invalid key. Use 0/1/2/3/X/Q, ?, P or N.", flush=True)
            if label == "Q":
                break
            while label == "X" and not note:
                note = input("Specify the rendering/context failure: ").strip()
            row = {
                "schema_version": "1.0.0",
                "annotator": annotator,
                "candidate_id": item["candidate_id"],
                "judgment": label if label == "X" else int(label),
                "note": note,
                "timestamp": now(),
                "protocol_fingerprint": protocol["fingerprint"],
                "position": position,
                "previous_checksum": fingerprint(completed[-1]) if completed else "0" * 64,
            }
            schema(row, "annotation", root)
            with path.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
                stream.flush()
                os.fsync(stream.fileno())
            completed.append(row)
            print("Saved.", flush=True)
    except (KeyboardInterrupt, EOFError):
        print("\nStopped. Saved judgments remain on disk; resume verifies the saved records.")
    finally:
        lock.unlink()
