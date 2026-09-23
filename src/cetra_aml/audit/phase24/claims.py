"""Independent claim preservation and lossless publication-cell audit."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any

from .contracts import pointer, read, safe_path, sha


def audit_cells(root: Path, payload: dict[str, Any]) -> list[str]:
    """Reject invented numbers, missing bindings, or divergence from registry fields."""
    errors: list[str] = []
    rows, bindings = payload.get("rows", []), payload.get("bindings", [])
    if len(rows) != len(bindings):
        return ["row/binding cardinality mismatch"]
    cache: dict[str, Any] = {}
    for index, (row, bound) in enumerate(zip(rows, bindings, strict=True)):
        if set(row) != set(bound):
            errors.append(f"row {index}: missing binding")
        for field, cell in bound.items():
            try:
                if cell["operation"] == "identity":
                    source = cell["source"]
                    if source not in cache:
                        cache[source] = read(root, source)
                    expected = pointer(cache[source], cell["pointer"])
                elif cell["operation"] == "label" and isinstance(cell["value"], str):
                    expected = cell["value"]
                else:
                    errors.append(f"row {index}/{field}: manual numeric or invalid operation")
                    continue
                if expected != cell["value"] or row.get(field) != expected:
                    errors.append(f"row {index}/{field}: publication value disagreement")
            except (OSError, KeyError, ValueError, TypeError, IndexError) as exc:
                errors.append(f"row {index}/{field}: unresolvable binding: {exc}")
    return errors


def compare_claim(original: dict[str, Any], projected: dict[str, Any]) -> list[str]:
    """Prevent promotion of inconclusive, partial, descriptive, or blocked claims."""
    return [
        f"claim {original.get('id')}: {key} changed"
        for key in original
        if original[key] != projected.get(key)
    ]


def audit(root: Path) -> dict[str, Any]:
    """Resolve every registered claim and every publication artifact independently."""
    errors: list[str] = []
    records: list[dict[str, Any]] = []
    mapping = read(root, "publication_registry/claim_map.yaml")["claims"]
    inventory = read(root, "publication_registry/phase23_publication_manifest.yaml")["artifacts"]
    assets = {item["artifact_id"]: item for item in inventory}
    original: dict[str, dict[str, Any]] = {}
    for source in [
        "evaluation_registry/research_claims_phase21.yaml",
        "evaluation_registry/research_claims_phase22.yaml",
    ]:
        for claim in read(root, source)["claims"]:
            if claim["id"] in original:
                errors.append(f"duplicate claim: {claim['id']}")
            original[claim["id"]] = claim
    if set(original) != {item["id"] for item in mapping} or len(mapping) != len(original):
        errors.append("claim map does not cover exactly the registered claims")
    for item in mapping:
        claim = original[item["id"]]
        errors.extend(compare_claim(claim, item["claim"]))
        support = claim.get("evidence", [])
        if not support and item["id"].startswith("C22-"):
            task = item["id"].split("-")[1]
            support = [f"evaluation_registry/phase22_{task.lower()}.json"]
            parent = read(root, support[0])
            if "comparison" in claim:
                matched = [
                    r
                    for r in parent.get("results", [])
                    if r.get("ablation_id") == claim["comparison"]["id"]
                ]
                if len(matched) != 1 or matched[0].get("delta_summary") != claim.get("effect"):
                    errors.append("claim effect not supported: " + item["id"])
        support = [support] if isinstance(support, str) else support
        hashes = {}
        for path in support:
            path = path if "/" in path else "evaluation_registry/" + path
            target = safe_path(root, path)
            if not target.is_file():
                errors.append(f"unsupported claim {item['id']}: {path}")
            else:
                hashes[path] = sha(target)
        for asset in item["artifacts"]:
            if asset not in assets and asset != "failure_catalogue":
                errors.append(f"unmapped publication asset: {asset}")
        records.append(
            {
                **item,
                "support_hashes": hashes,
                "source_sha256": sha(root / item["source"]),
                "audit_status": "RESOLVED" if hashes else "UNAVAILABLE",
            }
        )
    cells = 0
    for item in inventory:
        for path, expected in {**item["sources"], **item["outputs"]}.items():
            target = safe_path(root, path)
            if not target.is_file() or sha(target) != expected:
                errors.append(f"publication hash mismatch: {path}")
        payload = read(root, item["data"])
        errors.extend(f"{item['artifact_id']}: {e}" for e in audit_cells(root, payload))
        cells += sum(len(row) for row in payload.get("rows", []))
    return {
        "schema_version": "1.0.0",
        "audit_kind": "INDEPENDENT_CODEPATH_AUDIT",
        "status": "PASS" if not errors else "FAIL",
        "claims": records,
        "claim_count": len(records),
        "status_counts": dict(Counter(c["claim"]["status"] for c in records)),
        "publication_assets_checked": len(inventory),
        "cells_checked": cells,
        "critical_findings": errors,
        "limitations": [
            "Mechanical provenance and status audit; semantic interpretation still requires review",
            "No external human reviewer is represented",
        ],
    }
