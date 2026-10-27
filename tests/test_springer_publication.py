"""Publication structure, claim coverage and release portability regression tests."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path
from types import ModuleType

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "paper/springer_final"


def load_script(name: str) -> ModuleType:
    """Load a standalone publication tool without invoking its CLI."""
    spec = importlib.util.spec_from_file_location(name, OUT / "scripts" / (name + ".py"))
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_zip_rejects_traversal_and_absolute_members() -> None:
    """Untrusted archive member names must not escape extraction roots."""
    validator = load_script("release_package").safe_names
    for names in [
        ["../secret"],
        ["/absolute"],
        ["C:/outside"],
        ["figures\\escape"],
        ["same", "same"],
    ]:
        with pytest.raises(ValueError):
            validator(names)
    validator(["sn-article.tex", "figures/data.pdf"])


def test_claim_ledger_is_complete_and_bound_to_final_source() -> None:
    """Decimal mismatches or stale manuscript identities block release."""
    ledger = json.loads((OUT / "audits/claim_to_evidence.json").read_text())
    schema = json.loads(
        (OUT / "schemas/claim_to_evidence.schema.json").read_text(encoding="utf-8-sig")
    )
    jsonschema.validate(ledger, schema)
    assert ledger["status"] == "PASS"
    assert not ledger["unmatched_decimals"]
    assert (
        ledger["manuscript_sha256"]
        == hashlib.sha256((OUT / "source/sn-article.tex").read_bytes()).hexdigest()
    )
    for item in ledger["source_records"]:
        source = ROOT / item["path"]
        if item["path"] == "evaluation_registry/phase25h_post_assessment/verification.json":
            # This identity-bearing verification record remains available to authorized
            # maintainers but is deliberately absent from the public repository.
            if not source.is_file():
                continue
        assert hashlib.sha256(source.read_bytes()).hexdigest() == item["sha256"]


def test_released_package_has_only_compilation_inputs() -> None:
    """The deliverable excludes source datasets, score archives and checkpoints."""
    release = json.loads((OUT / "audits/release_verification.json").read_text())
    schema = json.loads(
        (OUT / "schemas/release_verification.schema.json").read_text(encoding="utf-8-sig")
    )
    jsonschema.validate(release, schema)
    archive = ROOT / release["archive"]["path"]
    members = set(release["archive"]["members"])
    assert {"sn-article.tex", "sn-jnl.cls", "sn-mathphys-num.bst", "references.bib"} <= members
    assert all(Path(n).suffix in {".tex", ".cls", ".bst", ".bib", ".md", ".pdf"} for n in members)
    assert all((OUT / "source" / name).is_file() for name in members)
    # The generated ZIP is a reproducible convenience artifact and is intentionally
    # excluded from Git. When a maintainer has built it locally, verify every byte.
    if archive.is_file():
        assert hashlib.sha256(archive.read_bytes()).hexdigest() == release["archive"]["sha256"]
        with zipfile.ZipFile(archive) as package:
            assert package.testzip() is None
            assert set(package.namelist()) == members
            for name in package.namelist():
                assert package.read(name) == (OUT / "source" / name).read_bytes()
    for label in ("source_build", "fresh_extraction_build"):
        assert release[label]["status"] == "PASS"
        assert all(c["exit_code"] == 0 for c in release[label]["commands"])
        assert not release[label]["forbidden_diagnostics"]


def test_manuscript_structural_contract_detects_missing_citation() -> None:
    """A new uncatalogued citation cannot pass the structural publication gate."""
    checker = load_script("finalize_publication").audit_manuscript
    tex = (OUT / "source/sn-article.tex").read_text()
    assert checker(tex)["status"] == "PASS"
    assert (
        checker(tex.replace("\\maketitle", "\\maketitle\\cite{missing_source}"))["status"] == "FAIL"
    )


def test_machine_readable_publication_records_validate() -> None:
    """The release registry, structure report and command receipts are versioned contracts."""
    pairs = [
        (ROOT / "publication_registry/springer_final.json", "publication_manifest"),
        (OUT / "audits/manuscript_structure.json", "manuscript_structure"),
        (OUT / "audits/repository_gates.json", "repository_gates"),
    ]
    for path, name in pairs:
        record = json.loads(path.read_text())
        schema = json.loads(
            (OUT / "schemas" / (name + ".schema.json")).read_text(encoding="utf-8-sig")
        )
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(record, schema)
