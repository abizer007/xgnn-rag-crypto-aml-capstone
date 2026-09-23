"""Fail-closed publication integrity checks; never perform scientific work."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import jsonschema  # type: ignore[import-untyped]

from .contracts import ROOT, Sources, resolve, sha
from .generation import FIREWALL, build
from .reproducibility import safe_package_path


def validate_bindings(payload: dict[str, Any], s: Sources) -> list[str]:
    """Cross-check every value and source pointer, recursively preserving numeric precision."""
    errors = []
    if len(payload["rows"]) != len(payload["bindings"]):
        return ["row/binding length mismatch"]
    for i, (row, bindings) in enumerate(zip(payload["rows"], payload["bindings"], strict=True)):
        if set(row) != set(bindings):
            errors.append(f"row {i}: missing field binding")
        for key, cell in bindings.items():
            value = cell["value"]
            if cell["operation"] == "identity":
                expected = resolve(s.read(cell["source"]), cell["pointer"])
                if value != expected:
                    errors.append(f"row {i}/{key}: source value mismatch")
            elif cell["operation"] != "label" or not isinstance(value, str):
                errors.append(f"row {i}/{key}: manual numerical entry or unknown operation")
            if row.get(key) != value:
                errors.append(f"row {i}/{key}: displayed value mismatch")
    return errors


def validate(root: Path = ROOT, real_local: bool = False) -> dict[str, Any]:
    """Check byte regeneration, cell provenance, cards, exclusions and immutable scope."""
    errors: list[str] = []
    expected, evidence = build(root)
    s = Sources(root)
    schema = json.loads((root / "src/cetra_aml/schemas/publication_asset.schema.json").read_text())
    provenance_schema = json.loads(
        (root / "src/cetra_aml/schemas/publication_provenance.schema.json").read_text()
    )
    for path, content in expected.items():
        target = root / path
        if not target.is_file():
            errors.append(f"missing output: {path}")
        elif target.read_bytes() != content:
            errors.append(f"stale/modified output: {path}")
        if path.startswith("publication/provenance/"):
            try:
                jsonschema.validate(
                    json.loads(content),
                    provenance_schema,
                    format_checker=jsonschema.FormatChecker(),
                )
            except jsonschema.ValidationError as exc:
                errors.append(f"provenance schema: {path}: {exc.message}")
        if path.startswith("publication/data/") and path.endswith(".json"):
            data = json.loads(content)
            try:
                jsonschema.validate(data, schema)
            except jsonschema.ValidationError as exc:
                errors.append(f"schema: {path}: {exc.message}")
            errors.extend(f"{path}: {e}" for e in validate_bindings(data, s))
    baseline = s.read("publication_registry/phase23_baseline.json")
    current = s.read("planning/master_work_breakdown.yaml")["tasks"]
    for old, new in zip(baseline["ledger"]["tasks"], current, strict=True):
        if not "P186" <= old["id"] <= "P193" and old != new:
            errors.append(f"out-of-scope ledger edit: {old['id']}")
        if "P186" <= old["id"] <= "P193":
            for field in [
                "canonical_title",
                "acceptance_criteria",
                "dependencies",
                "phase",
                "canonical_number",
            ]:
                if old[field] != new[field]:
                    errors.append(f"canonical contract drift: {old['id']}/{field}")
    for path, checksum in baseline["protected_sources"].items():
        if not (root / path).exists() or sha(root / path) != checksum:
            errors.append(f"historical bytes changed: {path}")
    for p in (root / "reproducibility").rglob("*"):
        if p.is_file():
            path = p.relative_to(root).as_posix()
            if path not in expected or not safe_package_path(path):
                errors.append(f"package file not allowlisted: {path}")
            elif re.search(
                r"(?:sk-[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16}|-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----)",
                p.read_text(encoding="utf-8"),
            ):
                errors.append(f"secret pattern in {path}")
    for path, content in expected.items():
        if path.endswith(".md"):
            for link in re.findall(r"\]\(([^)]+)\)", content.decode()):
                if "://" in link or link.startswith("#"):
                    continue
                linked = (root / path).parent / link.split("#")[0]
                if not linked.exists():
                    errors.append(f"broken relative link: {path}: {link}")
    if evidence["unmapped_claims"]:
        errors.append("unmapped claims: " + str(evidence["unmapped_claims"]))
    if any(FIREWALL.values()):
        errors.append("publication firewall violated")
    local: dict[str, list[str]] = {"verified": [], "missing": [], "mismatched": []}
    if real_local:
        requirements = json.loads(expected["reproducibility/private_artifact_requirements.json"])[
            "requirements"
        ]
        for item in requirements:
            path = item["path"]
            target = (root / path).resolve()
            if not target.is_relative_to(root.resolve()):
                errors.append(f"nonportable private path: {path}")
            elif not target.exists():
                local["missing"].append(path)
            elif sha(target) != item["sha256"]:
                local["mismatched"].append(path)
                errors.append(f"private parent hash mismatch: {path}")
            else:
                local["verified"].append(path)
    return {
        "schema_version": "1.0.0",
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "checked_outputs": len(expected),
        "local_parents": local,
        "local_state": "PRIVATE_INPUTS_REQUIRED"
        if local["missing"]
        else "AVAILABLE_PARENTS_VERIFIED"
        if real_local
        else "NOT_CHECKED",
        "PUBLICATION_ARTIFACTS_READY": not errors,
        "FULL_SCIENTIFIC_EVIDENCE_COMPLETE": False,
        "phase24_audit": False,
    }


def file_manifest(root: Path = ROOT) -> dict[str, Any]:
    """Inventory Phase23 additions and authorized shared edits without self-hash recursion."""
    outputs, _ = build(root)
    paths = set(outputs)
    for pattern in [
        "src/cetra_aml/publication/*.py",
        "src/cetra_aml/schemas/publication*.json",
        "scripts/*phase23*.py",
        "scripts/validate_reproducibility.py",
        "tests/test_phase23.py",
        "docs/phase_23*.md",
        "publication_registry/*.json",
        "evaluation_registry/phase23_verification.json",
    ]:
        paths.update(p.relative_to(root).as_posix() for p in root.glob(pattern))
    paths.update(
        [
            "planning/master_work_breakdown.yaml",
            "docs/master_execution_plan.md",
            "research_registry/source_audit.yaml",
            "tests/test_registries_and_hygiene.py",
        ]
    )
    return {
        "schema_version": "1.0.0",
        "files": {p: sha(root / p) for p in sorted(paths) if (root / p).is_file()},
        "self": "evaluation_registry/phase23_file_manifest.json",
        "self_hash": "EXCLUDED_TO_AVOID_RECURSION",
        "git_changes": "unstaged/uncommitted; pre-existing changes preserved",
    }
