"""Offline packaging checks; never execute scientific pipelines or providers."""

from __future__ import annotations

import hashlib
import io
import json
import re
import subprocess
import zipfile
from pathlib import Path, PurePosixPath

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "release/CETRA-AML-FINAL"
REGISTRY = ROOT / "release_registry"
ABSOLUTE = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/]|/(?:Users|home)/")
SECRETS = {
    "api_key": re.compile(r"sk-[A-Za-z0-9_-]{20,}|AKIA[A-Z0-9]{16}"),
    "private_key": re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----"),
    "bearer_token": re.compile(r"(?i)authorization\s*[:=]\s*[\"']?bearer\s+\S{12,}"),
    "assigned_secret": re.compile(
        r"(?i)(?:password|api_key|access_token|client_secret)\s*[\"']?\s*[:=]\s*[\"'][^\"'\s]{8,}[\"']"
    ),
    "private_wallet": re.compile(r"\b0x[a-fA-F0-9]{40}\b"),
}


def digest(data: bytes) -> str:
    """Hash bytes without interpreting scientific content."""
    return hashlib.sha256(data).hexdigest()


def read(path: Path) -> dict:
    """Read a UTF-8 JSON record."""
    return json.loads(path.read_text(encoding="utf-8"))


def safe_member(name: str) -> bool:
    """Accept only relative, portable deliverable paths and expected formats."""
    p = PurePosixPath(name)
    forbidden = {
        ".git",
        ".env",
        ".venv",
        ".venv-dashboard",
        "secrets",
        "credentials",
        "raw",
        "prepared",
        "artifacts",
        "checkpoints",
        "__pycache__",
        "annotations",
        "cache",
        "tmp",
        "temp",
    }
    return (
        not p.is_absolute()
        and ".." not in p.parts
        and "\\" not in name
        and ":" not in name
        and not (set(p.parts) & forbidden)
        and p.suffix in {".md", ".tex", ".bib", ".yaml", ".json", ".txt", ".png", ".svg", ".pptx"}
        and (p.suffix != ".pptx" or name == "presentation/final_presentation.pptx")
    )


@pytest.mark.parametrize(
    "name",
    [
        "../secret.txt",
        "/etc/passwd",
        "C:/Users/a.txt",
        "data/raw/a.json",
        ".env",
        "checkpoints/model.pt",
        "annotations/qrels.jsonl",
        "presentation/other.pptx",
    ],
)
def test_rejects_unsafe_members(name: str) -> None:
    assert not safe_member(name)


def test_manifest_checksums_and_archive_exactly_agree() -> None:
    manifest = read(BUNDLE / "MANIFEST.json")
    files = manifest["files"]
    assert len({r["path"] for r in files}) == len(files)
    expected = {r["path"] for r in files} | {"MANIFEST.json", "SHA256SUMS.txt"}
    actual = {p.relative_to(BUNDLE).as_posix() for p in BUNDLE.rglob("*") if p.is_file()}
    assert actual == expected
    for row in files:
        assert safe_member(row["path"]), row["path"]
        data = (BUNDLE / row["path"]).read_bytes()
        assert len(data) == row["size"] and digest(data) == row["sha256"]
    lines = (BUNDLE / "SHA256SUMS.txt").read_text().splitlines()
    sums = {line.split("  ", 1)[1]: line.split("  ", 1)[0] for line in lines}
    assert len(sums) == len(lines)
    assert list(sums) == sorted(sums)
    assert set(sums) == expected - {"SHA256SUMS.txt"}
    assert all(digest((BUNDLE / path).read_bytes()) == value for path, value in sums.items())
    archive_path = ROOT / "release/CETRA-AML-FINAL.zip"
    # The optional distribution ZIP is intentionally excluded from Git. Payload
    # and checksum checks above still run in a clean clone without that ZIP.
    if not archive_path.exists():
        return
    with zipfile.ZipFile(archive_path) as archive:
        assert archive.testzip() is None
        assert len(archive.namelist()) == len(expected)
        assert set(archive.namelist()) == {"CETRA-AML-FINAL/" + p for p in expected}
        for name in expected:
            assert archive.read("CETRA-AML-FINAL/" + name) == (BUNDLE / name).read_bytes()


def test_release_privacy_and_portability() -> None:
    for path in BUNDLE.rglob("*"):
        if not path.is_file():
            continue
        name = path.relative_to(BUNDLE).as_posix()
        assert safe_member(name), name
        assert path.stat().st_size < 5_000_000, name
        if path.suffix == ".png":
            continue
        texts = []
        if path.suffix == ".pptx":
            with zipfile.ZipFile(io.BytesIO(path.read_bytes())) as archive:
                texts = [
                    archive.read(n).decode("utf-8")
                    for n in archive.namelist()
                    if n.endswith((".xml", ".rels"))
                ]
                assert not any("embeddings/" in n for n in archive.namelist())
        else:
            texts = [path.read_text(encoding="utf-8")]
        for text in texts:
            assert not ABSOLUTE.search(text), name
            for pattern_class, pattern in SECRETS.items():
                assert not pattern.search(text), (name, pattern_class)


def test_release_markdown_links_resolve() -> None:
    for p in BUNDLE.rglob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)", p.read_text(encoding="utf-8")):
            if "://" in link or link.startswith("#"):
                continue
            target = (p.parent / link.split("#")[0]).resolve()
            assert target.is_relative_to(BUNDLE.resolve()) and target.is_file(), (p.name, link)


def test_frozen_sources_unchanged() -> None:
    if (
        subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip()
        != read(REGISTRY / "final_closeout.json")["current_HEAD"]
    ):
        pytest.skip("Pre-commit worktree receipt; a later commit needs a new snapshot audit")
    for path, expected in read(REGISTRY / "frozen_input_hashes.json")["files"].items():
        assert digest((ROOT / path).read_bytes()) == expected, path


def test_closeout_records_validate() -> None:
    schema = read(REGISTRY / "schemas/closeout.schema.json")
    jsonschema.Draft202012Validator.check_schema(schema)
    for path in [*REGISTRY.glob("*.json"), BUNDLE / "MANIFEST.json"]:
        jsonschema.validate(read(path), schema)


def test_worktree_inventory_and_commit_partition() -> None:
    if (
        subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip()
        != read(REGISTRY / "final_closeout.json")["current_HEAD"]
    ):
        pytest.skip("Pre-commit worktree receipt; not a claim about a later checkout")
    status = subprocess.check_output(
        ["git", "status", "--porcelain=v1", "-z", "--untracked-files=all"], cwd=ROOT
    ).decode()
    dirty = {entry[3:]: entry[:2] for entry in status.split("\0") if entry}
    inventory = read(REGISTRY / "final_worktree_manifest.json")
    rows = {row["path"]: row for row in inventory["files"]}
    assert set(dirty) <= set(rows)
    for path, row in rows.items():
        if path == "release_registry/final_worktree_manifest.json":
            assert row["sha256"] is None and row["size"] is None
        elif row["sha256"] is not None:
            data = (ROOT / path).read_bytes()
            assert len(data) == row["size"] and digest(data) == row["sha256"], path
        assert row["category"]
    ready = set((REGISTRY / "final_commit_manifest.txt").read_text().splitlines())
    excluded = {row["path"] for row in rows.values() if not row["commit_inclusion"]}
    assert ready.isdisjoint(excluded)
    assert set(dirty) == ready | (excluded & set(dirty))
    assert "presentation/final_presentation.revision.pptx" not in ready
    assert subprocess.check_output(["git", "diff", "--cached", "--name-only"], cwd=ROOT) == b""


def test_closeout_keeps_scientific_boundary_and_missing_receipt_visible() -> None:
    closeout = read(REGISTRY / "final_closeout.json")
    assert closeout["status"] == "RELEASE_PACKAGE_READY_WITH_FILE_REVIEW_REQUIRED"
    assert closeout["full_scientific_ready"] is False
    assert closeout["ledger"] == {"complete": 117, "partial": 58, "PARTIAL": 4, "planned": 21}
    assert not (ROOT / "publication_registry/phase24_final_claim_surface.json").exists()
    assert closeout["release_manifest_hash"] == digest((BUNDLE / "MANIFEST.json").read_bytes())
