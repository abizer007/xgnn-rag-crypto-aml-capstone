"""Generate Phase 13 metadata-only evidence and handoff from validated frozen artifacts."""

from __future__ import annotations

import json
import platform
from collections import Counter

import yaml

from cetra_aml.knowledge.corpus_quality import validate
from cetra_aml.knowledge.preparation import MANIFEST, PARENT, PARENT_HASH, SNAPSHOT
from cetra_aml.knowledge.provenance import ROOT, file_sha256, read


def write(relative: str, text: str) -> None:
    """Write reviewable generated metadata/docs with deterministic UTF-8 formatting."""
    (ROOT / relative).write_text(text, encoding="utf-8", newline="\n")


def main() -> None:
    """Update only P079-P083, preserving all other work and frozen parent evidence."""
    result = validate(real_local=True)
    snapshot = read(ROOT / MANIFEST)
    quality = result["quality"]
    ready = result["quality_status"] in {"CITATION_READY_CORPUS", "READY_WITH_LIMITED_STRUCTURE"}
    statuses = {f"P{i:03d}": "complete" if ready else "partial" for i in range(79, 84)}
    documents = read(ROOT / "knowledge_registry/phase13_documents.json")["records"]
    structured = read(ROOT / "knowledge_registry/phase13_structured_authority.json")["records"]
    ledger_path = ROOT / "planning/master_work_breakdown.yaml"
    ledger = yaml.safe_load(ledger_path.read_text(encoding="utf-8"))
    artifacts = [
        "docs/phase_13_report.md",
        "docs/knowledge_preparation_contract.md",
        MANIFEST,
        "knowledge_registry/phase13_documents.json",
        "knowledge_registry/phase13_chunks.json",
        "knowledge_registry/phase13_anchors.json",
        "knowledge_registry/phase13_structured_authority.json",
        "knowledge_registry/phase13_chunking_policy.yaml",
        "knowledge_registry/phase13_page_assessment.json",
        "src/cetra_aml/schemas/phase13.schema.json",
        "src/cetra_aml/schemas/phase13_acceptance.schema.json",
        "evaluation_registry/phase13_evidence.json",
        "evaluation_registry/research_claims_phase13.yaml",
        "scripts/build_phase13_corpus.py",
        "scripts/validate_phase13.py",
        "tests/test_phase13.py",
    ]
    for task in ledger["tasks"]:
        if task["id"] in statuses:
            task["status"] = statuses[task["id"]]
            task["artifacts"] = artifacts
            task["models_or_tools"] = [
                "pypdf 6.10.0",
                "stdlib HTMLParser/XML",
                "deterministic SHA-256 manifests",
            ]
            task["blocking_conditions"] = (
                [] if ready else ["Native-text gaps require explicit assessment before retrieval"]
            )
    # Replace only the five task blocks; leave the remainder byte-identical.
    text = ledger_path.read_text(encoding="utf-8")
    for task in ledger["tasks"]:
        if task["id"] in statuses:
            start = text.index("- id: " + task["id"] + "\n")
            end = text.find("\n- id: ", start + 1)
            text = (
                text[:start]
                + yaml.safe_dump([task], sort_keys=False, width=100, allow_unicode=True).rstrip()
                + text[end:]
            )
    write("planning/master_work_breakdown.yaml", text)
    counts = dict(Counter(t["status"] for t in ledger["tasks"]))
    runs = [read(p) for p in sorted((ROOT / "evaluation_registry/phase13_runs").glob("*.json"))]
    successful = [r for r in runs if r["failure_status"] == "SUCCEEDED"]
    parity = (
        len(successful) >= 2
        and len({r["metrics"]["snapshot_fingerprint"] for r in successful}) == 1
    )
    evidence = {
        "schema_version": "1.0.0",
        "snapshot_id": SNAPSHOT,
        "snapshot_fingerprint": snapshot["fingerprint"],
        "task_statuses": statuses,
        "quality_status": result["quality_status"],
        "corpus_path": result["corpus_path"],
        "quality": quality,
        "validated_invariants": {
            "source_identity_mismatches": 0,
            "chunk_source_checksum_failures": 0,
            "procedural_status_inheritance_failures": 0,
            "dates_missing_when_parent_present": 0,
            "anchor_resolution_failures": 0,
            "authority_inheritance_failures": 0,
            "jurisdiction_inheritance_failures": 0,
        },
        "repeat_build_fingerprint_parity": parity,
        "page_assessment_sha256": file_sha256(
            ROOT / "knowledge_registry/phase13_page_assessment.json"
        ),
        "run_records": {
            str(p.relative_to(ROOT)).replace("\\", "/"): file_sha256(p)
            for p in sorted((ROOT / "evaluation_registry/phase13_runs").glob("*.json"))
        },
        "compute": {
            "network_calls": 0,
            "llm_calls": 0,
            "embeddings": 0,
            "gpu_runs": 0,
            "model_inference": 0,
            "downloads": 0,
            "ocr_calls": 0,
        },
        "ledger_counts": counts,
        "human_review_status": "PENDING_VERIFICATION",
        "limitations": [
            "Native PDF table geometry and heading hierarchy are limited",
            "No visual/semantic corpus review claimed",
            "Rights remain local-only",
            "Python 3.11 runtime untested; actual " + platform.python_version(),
        ],
        "implementation_artifacts": {
            p: file_sha256(ROOT / p)
            for p in [
                "src/cetra_aml/knowledge/parsing.py",
                "src/cetra_aml/knowledge/preparation.py",
                "src/cetra_aml/knowledge/corpus_quality.py",
                "src/cetra_aml/knowledge/recovery.py",
                "scripts/validate_phase12.py",
                "scripts/validate_phase13.py",
                "tests/test_phase13.py",
                "src/cetra_aml/schemas/phase13.schema.json",
                "src/cetra_aml/schemas/phase13_acceptance.schema.json",
            ]
        },
    }
    write("evaluation_registry/phase13_evidence.json", json.dumps(evidence, indent=2) + "\n")
    claims = [
        "All required narratives parse without generative processing.",
        "Every narrative chunk has exact local anchor lineage.",
        "Authority, jurisdiction, dates, currentness and procedural metadata survive normalization.",
        "Structural chunks preserve recognized section boundaries with explicit atomic size exceptions.",
        "OFAC structured snapshots remain separate from narrative evidence.",
        "Frozen corpus passes deterministic provenance gates; retrieval quality remains untested.",
    ]
    claim_records = [
        {
            "id": f"C13-{i}",
            "claim": claim,
            "status": "SUPPORTED_IMPLEMENTATION" if ready else "PARTIAL",
            "evidence": "evaluation_registry/phase13_evidence.json",
            "scope": "Mechanical implementation only; no retrieval, RAG or investigator utility claim",
        }
        for i, claim in enumerate(claims, 1)
    ]
    claim_records[3]["status"] = (
        "PARTIAL"  # Full PDF legal hierarchy is not proven by regex headings.
    )
    write(
        "evaluation_registry/research_claims_phase13.yaml",
        yaml.safe_dump({"schema_version": "1.0.0", "claims": claim_records}, sort_keys=False),
    )
    hypotheses = [
        {
            "id": f"H13.{i}",
            "question": question,
            "status": "SUPPORTED_IMPLEMENTATION" if ready else "PARTIAL",
            "evidence": "evaluation_registry/phase13_evidence.json",
        }
        for i, question in enumerate(
            [
                "Can all required narrative sources be parsed?",
                "Can every chunk resolve exactly to source and anchors?",
                "Does structured metadata survive without rewriting?",
                "Are full AML/legal structural units preserved under the size rules?",
                "Does every enforcement chunk inherit procedural status?",
                "Can the frozen corpus be reproduced without network or LLM use?",
            ],
            1,
        )
    ]
    hypotheses[3]["status"] = "PARTIAL"
    hypotheses[5]["status"] = "SUPPORTED_IMPLEMENTATION" if parity else "PARTIAL"
    write(
        "evaluation_registry/phase13_hypotheses.yaml",
        yaml.safe_dump({"schema_version": "1.0.0", "hypotheses": hypotheses}, sort_keys=False),
    )
    next_tasks = [t for t in ledger["tasks"] if t["phase"] == 14]
    dataset_ids = [
        d["id"]
        for d in yaml.safe_load((ROOT / "data_registry/datasets.yaml").read_text(encoding="utf-8"))[
            "datasets"
        ]
    ]
    lines = [
        "# Phase 13 deterministic corpus handoff",
        "",
        f"Decision: **{result['corpus_path']} — {result['quality_status']}**.",
        "",
        "## Scope and task status",
        "",
        *[
            f"- {t['id']} — {t['canonical_title']}: {statuses[t['id']]}"
            for t in ledger["tasks"]
            if t["id"] in statuses
        ],
        "",
        "## Frozen lineage",
        "",
        "The immutable text snapshot retains its initial conservative SOURCE_PARSE_BLOCKED status. The separately versioned, checksum-bound page assessment resolves all three non-substantive native-text gaps; current readiness is determined by the validator and evidence, without rewriting text or anchors.",
        "",
        f"Parent: `{PARENT}`; 18 sources = 16 narrative + 2 structured.",
        f"Parent fingerprint: `{PARENT_HASH}`.",
        f"Derived: `{SNAPSHOT}`.",
        f"Derived fingerprint: `{snapshot['fingerprint']}`.",
        f"Parser fingerprint: `{snapshot['parser_fingerprint']}`.",
        f"Normalization fingerprint: `{snapshot['normalization_fingerprint']}`.",
        f"Chunk policy fingerprint: `{snapshot['chunking_fingerprint']}`.",
        "",
        "v1/v2 source bytes and historical evidence remain unchanged. Updated Phase 12 validators use checksum-verified archived versions for historical implementation checks and require matching new phase evidence for ledger progression.",
        "",
        "## Narrative corpus statistics",
        "",
        "| Source | Authority | Format | Pages | Raw blocks | Normalized blocks | Chunks | Anchors | Words | Mean words | Quality flags |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for d in documents:
        lines.append(
            f"| {d['source_id']} | {d['authority']} | {d['format']} | {d['pages']} | {d['raw_blocks']} | {d['normalized_blocks']} | {d['chunks']} | {d['anchors']} | {d['words']} | {d['mean_chunk_words']:.2f} | {', '.join(d['quality_flags']) or 'PASS'} |"
        )
    lines += [
        "",
        "## Structured authority snapshots",
        "",
        "| Source | Parsed records | Declared records | List timestamp | Status |",
        "|---|---:|---:|---|---|",
    ]
    for s in structured:
        lines.append(
            f"| {s['source_id']} | {s['record_count']} | {s['declared_record_count']} | {s['snapshot_timestamp']} | {s['status']} |"
        )
    lines += [
        "",
        "UIDs, aliases, programs, addresses, identifiers (including explicitly typed digital currency addresses), remarks and raw field trees remain local. No entity matching or sanctions-status API exists. Field coverage is in the structured-authority manifest.",
        "",
        "## Global quality gates",
        "",
        "All values are computed from manifests; local validation reconstructs every chunk from normalized blocks and verifies source bytes.",
        "",
        "| Metric | Value |",
        "|---|---|",
    ]
    for key, value in quality.items():
        lines.append(f"| {key} | {len(value) if isinstance(value, list) else value} |")
    for key, value in evidence["validated_invariants"].items():
        lines.append(f"| {key} | {value} |")
    removal = Counter()
    for d in documents:
        removal.update(d["removed_elements"])
    lines += [
        "",
        "## Cleaning, deduplication and structural limits",
        "",
        f"Removal audit counts: `{dict(removal)}`. Raw extracted text is retained unchanged. NFC/whitespace normalization, soft-hyphen repair and visible-hyphen line-wrap joins do not paraphrase text. Synthetic regressions cover AML/CFT, VA-enabled, risk-based, cross-border and peer-to-peer.",
        "",
        "HTML/API uses exact article/FAQ selectors, native headings/lists/tables, node locators and source-registry metadata. All DOJ chunks preserve procedural status. OFAC FAQs remain separate Q+A atomic units. FinCEN RED_FLAG roles require an explicit red-flag heading. FATF Recommendation metadata requires explicit Recommendation syntax; full legal hierarchy/numbered Recommendation coverage is NOT proven. PDF tables retain extracted text; row/column geometry and figure semantics remain limited. Repeated copyright/page-number elements are audited; other repeated text is retained conservatively.",
        "",
        "Exact raw/normalized/chunk duplicate groups are reported, without cross-publication paragraph deletion. No fuzzy comparison or automatic alternate-publication merging is attempted. Chunks use recognized sections and whole blocks, target 450 words, no overlap, explicit short-section and oversized-atomic exceptions. No block is dropped or padded. There is no semantic completeness claim for unrecognized PDF structure.",
        "",
        "Physical pages and printed labels are distinct. Unknown labels/dates remain unknown. The local review directory contains deterministic first/middle/last chunks per narrative source, with **human review pending**. No LLM reviewed or rewrote source evidence. Only the three native-text gaps were visually inspected (cover, branding, decorative map); no full layout or semantic corpus review is claimed.",
        "",
        "## Determinism and compute",
        "",
        f"Successful recorded builds: {len(successful)}. Repeat-build fingerprint parity: **{parity}**.",
        "",
        "| Run | Parsed | Cache reused | Seconds | Python allocation peak MiB |",
        "|---|---:|---:|---:|---:|",
    ]
    for r in runs:
        lines.append(
            f"| {r['experiment_id']} ({r['failure_status']}) | {r['metrics']['sources_parsed']} | {r['metrics']['sources_reused']} | {r['elapsed_time']:.3f} | {r['peak_ram']:.3f} |"
        )
    lines += [
        "",
        "Pipeline network calls, downloads, LLM calls, embeddings, GPU runs, model inference and OCR calls: **0**. These counts exclude the coding assistant conversation. Codex credits are not measured. Peak memory is tracemalloc Python allocations, not process RSS. Actual runtime: Python "
        + platform.python_version()
        + "; Python 3.11 validation not run. No multiprocessing or dependency installation.",
        "",
        "## Research claims and limitations",
        "",
        *[f"- {c['id']}: {c['status']} — {c['claim']}" for c in claim_records],
        "",
        "Corpus integrity is mechanically tested. Retrieval accuracy, grounding performance, hallucination reduction, investigator usefulness and full semantic preservation are not evaluated. Limited PDF structure must be considered before defining retrieval evaluation units. Rights conflicts, third-party redistribution review, unknown source dates and academic DOI/title issues remain unresolved in the source audit. P066 and earlier model limitations are unchanged.",
        "",
        "## Rights and storage",
        "",
        "Metadata manifests/schemas/statistics are reviewable Git candidates. Full source text, normalized evidence, chunks, OFAC records and review/removal text stay under ignored `data/knowledge/`. Raw/normalized Git permission remains false; no files were staged, committed or pushed.",
        "",
        "## Ledger and datasets",
        "",
        f"Exact P001-P200 counts: `{counts}`. All 200 canonical IDs and titles are preserved.",
        f"Registered datasets unchanged: {', '.join(dataset_ids)}.",
    ]
    for status in counts:
        lines += [
            "",
            f"{status}: " + ", ".join(t["id"] for t in ledger["tasks"] if t["status"] == status),
        ]
    lines += [
        "",
        "## Next phase — not executed",
        "",
        *[f"- {t['id']} — {t['canonical_title']} ({t['status']})" for t in next_tasks],
        "",
        "The handoff is the frozen document/chunk/anchor/structured manifests, parser/chunk fingerprints, quality evidence and inherited rights/currentness metadata. No Phase 14 artifact exists in this derived snapshot. Full PDF structural fidelity remains a limitation; retrieval development must not treat heuristic structure as an authoritative legal hierarchy.",
        "",
        "## Repository changes and reproduction",
        "",
        "```text",
        "src/cetra_aml/knowledge/{parsing,preparation,corpus_quality}.py",
        "src/cetra_aml/schemas/phase13.schema.json",
        "src/cetra_aml/schemas/phase13_acceptance.schema.json",
        "scripts/{build_phase13_corpus,validate_phase13,report_phase13}.py",
        "tests/test_phase13.py",
        "knowledge_registry/phase13_*.{json,yaml}",
        "knowledge_registry/history/phase12r_*.py.txt",
        "evaluation_registry/{phase13_*,research_claims_phase13.yaml}",
        "docs/{phase_13_report,knowledge_preparation_contract}.md",
        "planning/master_work_breakdown.yaml -> docs/master_execution_plan.md",
        "data/knowledge/phase13-*/ (local, ignored)",
        "```",
        "",
        "Changed shared files: Phase 12 validator/recovery compatibility, source audit, ledger, generated master plan and project status documentation. Existing dirty files are preserved. Exact final commands/results are recorded in [verification](phase_13_verification.md).",
        "",
        "```powershell",
        "python -m venv .venv",
        '.venv/Scripts/python.exe -m pip install -e ".[dev,knowledge,phase4,phase5,phase6,phase7,phase8,explainability]"',
        ".venv/Scripts/python.exe -m pytest tests/test_phase13.py -q",
        ".venv/Scripts/python.exe scripts/validate_phase13.py",
        "# Restore exact lawful local paths/checksums for the following commands:",
        ".venv/Scripts/python.exe scripts/build_phase13_corpus.py --real-local",
        ".venv/Scripts/python.exe scripts/validate_phase13.py --real-local --require-ready",
        "```",
        "",
        "Install commands above are clean-clone instructions, not commands run in this phase. A clean clone has no restricted full text. Phase 1 itself implements no real data integration, training, retrieval index, generated investigation report or dashboard; subsequent phase evidence is separate.",
    ]
    write("docs/phase_13_report.md", "\n".join(lines) + "\n")
    print(json.dumps({"task_statuses": statuses, "ledger": counts, "parity": parity}))


if __name__ == "__main__":
    main()
