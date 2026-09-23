"""Idempotent publication build and inventories; no scientific execution imports."""

from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Any

from .contracts import ROOT, VERSION, Asset, Sources, canonical, digest, sha
from .documents import RESPONSIBLE_USE, build_cards, build_failures
from .figures import figure_assets, render_figure
from .rendering import csv_text, latex, markdown
from .reproducibility import package
from .tables import EV, build_tables

FIREWALL = dict.fromkeys(
    [
        "new_training",
        "new_predictive_inference",
        "new_retrieval",
        "LLM_generation",
        "SHAP",
        "calibration_fitting",
        "bootstrap",
        "statistical_testing",
        "new_robustness_experiments",
        "phase16_partial_labels_accessed",
        "manual_numeric_table_entry",
        "manual_numeric_figure_entry",
        "blocked_metrics_zero_filled",
        "negative_results_omitted",
        "rights_states_upgraded_without_evidence",
        "Phase24_tasks_executed",
    ],
    False,
)


def build(root: Path = ROOT) -> tuple[dict[str, bytes], dict[str, Any]]:
    """Build all artifacts in memory for side-effect-free comparison and validation."""
    s = Sources(root)
    protocol = s.read(EV + "phase22_protocol.yaml")
    baseline = s.read("publication_registry/phase23_baseline.json")
    s.read("research_registry/source_audit.yaml")
    # Metadata only; no source text, arrays, checkpoints or private annotations are opened.
    for path in [
        "knowledge_registry/phase12_v2_snapshot.json",
        "knowledge_registry/phase13_chunking_policy.yaml",
        EV + "phase21_protocol.yaml",
        EV + "phase21_explanation_results.json",
        EV + "phase21_rolling_results.json",
    ]:
        s.read(path)
    tables = build_tables(s)
    cards = build_cards(s)
    failures = build_failures(s, tables)
    figures = figure_assets(s, tables)
    output: dict[str, bytes] = {}
    inventory: list[dict[str, Any]] = []

    def put(path: str, value: str | bytes) -> None:
        output[path] = value.encode("utf-8") if isinstance(value, str) else value

    def export(asset: Asset, kind: str) -> None:
        payload = asset.payload()
        files: list[str] = []
        data_path = f"publication/data/{asset.id}.json"
        put(data_path, canonical(payload))
        files.append(data_path)
        if kind in {"table", "figure", "failure"}:
            csv_path = f"publication/data/{asset.id}.csv"
            put(csv_path, csv_text(payload["rows"]))
            files.append(csv_path)
        if kind == "figure":
            for fmt, content in render_figure(asset).items():
                path = f"publication/figures/{asset.id}.{fmt}"
                put(path, content)
                files.append(path)
        else:
            folder = "cards" if kind == "card" else "tables"
            path = f"publication/{folder}/{asset.id}.md"
            put(path, markdown(asset, kind == "card"))
            files.append(path)
            if kind == "table":
                path = f"publication/tables/{asset.id}.tex"
                put(path, latex(asset))
                files.append(path)
        sources = sorted(
            {cell["source"] for row in asset.rows for cell in row.values() if "source" in cell}
        )
        if kind == "card":
            sources += ["research_registry/source_audit.yaml"]
        sources = sorted(set(sources))
        source_hashes = {p: sha(root / p) for p in sources}
        record = {
            "schema_version": VERSION,
            "artifact_id": asset.id,
            "kind": kind,
            "task": asset.task,
            "title": asset.title,
            "scientific_scope": asset.note,
            "status": "GENERATED_CURRENT_EVIDENCE",
            "data": data_path,
            "sources": source_hashes,
            "outputs": {p: digest_bytes(output[p]) for p in files},
            "fingerprint": digest(payload),
            "protocol_fingerprint": protocol["fingerprint"],
            "generator_version": VERSION,
            "generator_config": {
                "backend": "SVG_Pillow" if kind == "figure" else "structured_projection",
                "preset": "double_column",
                "rounding": "canonical full precision; rendered four decimals; small nonzero scientific notation",
            },
            "claim_bindings": [],
        }
        inventory.append(record)

    for asset in tables:
        export(asset, "table")
    for asset in figures:
        # Names are namespaced to avoid collisions with table data.
        asset.id = "fig_" + asset.id
        export(asset, "figure")
    export(failures, "failure")
    for asset in cards:
        export(asset, "card")
    put(
        "docs/failure_case_catalogue.md",
        "# Failure-case catalogue\n\n[Evidence-linked catalogue](../publication/tables/failure_catalogue.md) · [Canonical records](../evaluation_registry/phase23_failure_catalogue.json)\n\nScientific failure modes and engineering/resource blockers are separate. Scope and causes are recorded per entry; no pooled collapse count is claimed.\n",
    )
    put(EV + "phase23_failure_catalogue.json", canonical(failures.payload()))
    put(
        "docs/cards/knowledge_corpus_card.md",
        "# Knowledge corpus card\n\n[Generated card](../../publication/cards/knowledge_corpus_card.md) · [Bound data](../../publication/data/knowledge_corpus_card.json)\n",
    )
    put("docs/responsible_use.md", RESPONSIBLE_USE)
    claims = []
    for phase in [21, 22]:
        path = EV + f"research_claims_phase{phase}.yaml"
        for claim in s.read(path)["claims"]:
            if phase == 21:
                sources = (
                    claim["evidence"]
                    if isinstance(claim["evidence"], list)
                    else [claim["evidence"]]
                )
                mapped = [r for r in inventory if any(EV + p in r["sources"] for p in sources)]
            else:
                task = claim.get("comparison", {}).get("task") or next(
                    (f"P{n}" for n in range(169, 186) if f"P{n}" in claim["id"]), None
                )
                mapped = [
                    r
                    for r in inventory
                    if task and EV + "phase22_" + task.lower() + ".json" in r["sources"]
                ]
            for r in mapped:
                r["claim_bindings"].append(claim["id"])
            claims.append(
                {
                    "id": claim["id"],
                    "source": path,
                    "claim": claim,
                    "artifacts": [r["artifact_id"] for r in mapped],
                    "status": "MAPPED" if mapped else "UNMAPPED",
                }
            )
    put(
        "publication_registry/claim_map.yaml",
        canonical({"schema_version": VERSION, "claims": claims}),
    )
    # Sidecars include all row/series bindings and stable source data hashes.
    timestamp = baseline.get("created_at", "2026-09-23T00:00:00+00:00")
    for record in inventory:
        record["claim_bindings"] = sorted(set(record["claim_bindings"]))
        sidecar = {
            **record,
            "generation_timestamp": timestamp,
            "timestamp_policy": "first Phase23 baseline creation; wall clock excluded from scientific content hash",
            "row_series_bindings": __import__("json").loads(output[record["data"]])["bindings"],
        }
        put(f"publication/provenance/{record['artifact_id']}.json", canonical(sidecar))
    put(
        "publication_registry/tables.yaml",
        canonical(
            {"schema_version": VERSION, "tables": [r for r in inventory if r["kind"] == "table"]}
        ),
    )
    put(
        "publication_registry/figures.yaml",
        canonical(
            {"schema_version": VERSION, "figures": [r for r in inventory if r["kind"] == "figure"]}
        ),
    )
    put(
        "publication_registry/phase23_publication_manifest.yaml",
        canonical(
            {
                "schema_version": VERSION,
                "artifacts": inventory,
                "documents": [
                    {
                        "task": "P192",
                        "output": "docs/responsible_use.md",
                        "status": "GENERATED_CURRENT_EVIDENCE",
                    },
                    {
                        "task": "P193",
                        "output": "reproducibility/MANIFEST.json",
                        "status": "PRIVATE_INPUTS_REQUIRED_FOR_SCIENTIFIC_RERUN",
                    },
                ],
            }
        ),
    )
    for path, content in package(s).items():
        put(path, content)
    source_hashes = {p: sha(root / p) for p in sorted(s.cache)}
    code_paths = sorted(
        [
            *root.glob("src/cetra_aml/publication/*.py"),
            *root.glob("scripts/*phase23*.py"),
            *root.glob("scripts/validate_reproducibility.py"),
            *root.glob("src/cetra_aml/schemas/publication*.json"),
        ]
    )
    manifest = {
        "schema_version": VERSION,
        "head": baseline["head"],
        "dirty_worktree": True,
        "git_head_is_complete_reproduction": False,
        "level": "REPRODUCIBLE_FROM_REPOSITORY",
        "scientific_reruns": "PRIVATE_INPUTS_REQUIRED",
        "source_hashes": source_hashes,
        "code_hashes": {p.relative_to(root).as_posix(): sha(p) for p in code_paths},
        "files": {
            p: digest_bytes(v)
            for p, v in sorted(output.items())
            if p.startswith("reproducibility/")
        },
        "publication_hashes": {
            p: digest_bytes(v) for p, v in sorted(output.items()) if p.startswith("publication/")
        },
        "excluded": [
            "raw_datasets",
            "private_phase16_annotations",
            "restricted_corpus_content",
            "secrets",
            "large_model_weights",
        ],
        "scientific_readiness": False,
    }
    put("reproducibility/MANIFEST.json", canonical(manifest))
    put(EV + "phase23_firewall.yaml", canonical({"schema_version": VERSION, **FIREWALL}))
    evidence = {
        "schema_version": VERSION,
        "decision": "PUBLICATION-PATH-1",
        "decision_name": "PUBLICATION_ARTIFACTS_AND_REPRO_PACKAGE_READY_WITH_SCIENTIFIC_BLOCKERS_DISCLOSED",
        "CORE_RESEARCH_RESULTS_READY_FOR_PUBLICATION_ARTIFACTS": True,
        "FULL_PROJECT_SCIENTIFIC_READY": False,
        "PUBLICATION_ARTIFACTS_READY": True,
        "FULL_SCIENTIFIC_EVIDENCE_COMPLETE": False,
        "protocol_fingerprint": protocol["fingerprint"],
        "table_count": len(tables),
        "figure_count": len(figures),
        "model_card_count": sum(c.task == "P189" for c in cards),
        "dataset_card_count": sum(c.task == "P190" for c in cards),
        "corpus_card_count": sum(c.task == "P191" for c in cards),
        "failure_kinds": {
            kind: sum(r["kind"]["value"] == kind for r in failures.rows)
            for kind in ["SCIENTIFIC_FAILURE", "ENGINEERING_BLOCKER", "SCIENTIFIC_CONTEXT"]
        },
        "manual_numeric_values": 0,
        "claim_count": len(claims),
        "mapped_claims": sum(bool(c["artifacts"]) for c in claims),
        "unmapped_claims": [c["id"] for c in claims if not c["artifacts"]],
        "task_statuses": {f"P{n}": "complete" for n in range(186, 194)},
        "phase24_executed": False,
        "readiness_basis": "Subject to strict independent regeneration validator passing; publication readiness does not complete upstream science",
        "firewall": FIREWALL,
    }
    put(EV + "phase23_evidence.json", canonical(evidence))
    return output, evidence


def digest_bytes(value: bytes) -> str:
    """Hash output bytes exactly, including canonical line endings."""
    import hashlib

    return hashlib.sha256(value).hexdigest()


def generate(root: Path = ROOT, destination: Path | None = None) -> dict[str, Any]:
    """Write generated outputs only; source registries and ledger are never mutated."""
    output, evidence = build(root)
    dest = destination or root
    for path, value in output.items():
        target = dest / path
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists() or target.read_bytes() != value:
            target.write_bytes(value)
    return evidence


def receipt_timestamp() -> str:
    """Return UTC wall clock for execution receipts, outside scientific hashes."""
    return dt.datetime.now(dt.UTC).isoformat()
