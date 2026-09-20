"""Regenerate Phase 12 reports and evidence from the immutable acquisition snapshot."""

from __future__ import annotations

import json
from collections import Counter
from typing import Any

import yaml

from cetra_aml.knowledge.provenance import ROOT, file_sha256, fingerprint, read


def write(path: str, value: Any) -> None:
    """Write derived review artifacts; never rewrite the frozen source snapshot."""
    (ROOT / path).write_text(
        json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def main() -> None:
    """Refresh derived evidence and the handoff without network, parsing or models."""
    sources = read(ROOT / "knowledge_registry/phase12_sources.json")["sources"]
    snapshot = read(ROOT / "knowledge_registry/phase12_snapshot.json")
    events = read(ROOT / "evaluation_registry/phase12_acquisition_events.json")
    taxonomy = read(ROOT / "knowledge_registry/phase12_taxonomy.json")
    acquired = [s for s in sources if s["acquisition_status"] == "ACQUIRED"]
    coverage = {"schema_version": "1.0.0", "topics": {}}
    for topic in taxonomy["topics"]:
        ids = [s["source_id"] for s in acquired if topic in s["topic_tags"]]
        coverage["topics"][topic] = {
            "candidate_source_ids": [s["source_id"] for s in sources if topic in s["topic_tags"]],
            "acquired_source_ids": ids,
            "status": "ACQUIRED_SOURCE_COVERAGE" if ids else "ACQUISITION_GAP",
        }
    write("knowledge_registry/phase12_coverage.json", coverage)
    correction = read(ROOT / "evaluation_registry/phase12_environment_correction.json")
    records = []
    for i, event in enumerate(events["events"]):
        source = event["source"]
        ok = event["outcome"] in ("DOWNLOADED", "REUSED")
        records.append(
            {
                "schema_version": "1.0.0",
                "experiment_id": f"phase12-acquisition-{i + 1:03}-{source['source_id']}",
                "hypothesis": "Official source can be acquired with verified identity and checksum.",
                "changed_variable": source["source_id"],
                "expected_observation": "Valid official payload; otherwise explicit failed/quarantined state.",
                "stopping_rule": "One bounded attempt per event; no automatic retries.",
                "git_commit": events["commit"],
                "configuration_checksum": fingerprint(
                    {
                        k: source[k]
                        for k in (
                            "source_id",
                            "official_url",
                            "document_version",
                            "identity_tokens",
                        )
                    }
                ),
                "dataset_checksum": source["raw_sha256"],
                "split_identifier": "NOT_APPLICABLE_SOURCE_CORPUS",
                "feature_manifest_identifier": "NOT_APPLICABLE",
                "seed": 0,
                "model": "NOT_APPLICABLE_SOURCE_ACQUISITION",
                "loss": "NOT_APPLICABLE",
                "imbalance_strategy": "NOT_APPLICABLE",
                "calibration_method": "NOT_APPLICABLE",
                "hardware": "CPU_ONLY; no GPU execution",
                "software_environment": correction["corrected_value"],
                "start_time": event["started_at"],
                "end_time": event["finished_at"],
                "elapsed_time": event["elapsed_seconds"],
                "peak_ram": None,
                "peak_ram_scope": "NOT_MEASURED_SOURCE_ACQUISITION",
                "peak_vram": 0,
                "checkpoint_path": "NOT_APPLICABLE",
                "predictions_path": "NOT_APPLICABLE",
                "explanations_path": "NOT_APPLICABLE",
                "retrieval_outputs_path": "NOT_APPLICABLE",
                "metrics": {
                    "source_id": source["source_id"],
                    "outcome": event["outcome"],
                    "content_length_retained": source["content_length"],
                    "failure_detail": source["acquisition_error"],
                    "seed_used": False,
                },
                "failure_status": "SUCCEEDED" if ok else "FAILED",
                "artifacts": {
                    "raw_path": source["raw_path"],
                    "events": "evaluation_registry/phase12_acquisition_events.json",
                },
                "phase_boundary": "PHASE_12_ACQUISITION_ONLY",
            }
        )
    write(
        "evaluation_registry/phase12_experiment_records.json",
        {"schema_version": "1.0.0", "records": records},
    )
    quality = {
        "candidate_sources": len(sources),
        "candidate_narrative_documents": sum(not s["dynamic_source"] for s in sources),
        "acquired_sources": len(acquired),
        "acquired_narrative_documents": sum(not s["dynamic_source"] for s in acquired),
        "canonical_grounding_documents": 0,
        "structured_dynamic_resources": sum(s["dynamic_source"] for s in acquired),
        "official_primary_percentage_acquired": 100.0 if acquired else None,
        "authorities_acquired": dict(Counter(s["authority"] for s in acquired)),
        "topic_coverage_count": sum(
            bool(c["acquired_source_ids"]) for c in coverage["topics"].values()
        ),
        "topic_count": len(coverage["topics"]),
        "documents_with_anchors": 0,
        "anchor_count": 0,
        "sources_with_unresolved_redistribution": sum(
            s["redistribution_status"] == "UNKNOWN" for s in sources
        ),
        "quarantined_sources": sum(
            s["acquisition_status"] == "QUARANTINED_SOURCE" for s in sources
        ),
        "failed_acquisitions": sum(
            s["acquisition_status"] == "ACQUISITION_BLOCKED" for s in sources
        ),
        "duplicate_exclusions": sum(s["acquisition_status"] == "DUPLICATE" for s in sources),
        "acquisition_attempts": len(events["events"]),
        "pipeline_payload_downloads": sum(
            e["outcome"] == "DOWNLOADED"
            or (e["source"]["raw_sha256"] != "UNKNOWN" and e["outcome"] != "REUSED")
            or e["source"]["acquisition_error"].startswith("ValueError: identity token absent:")
            for e in events["events"]
        ),
        "connectivity_probe_payload_downloads": 1,
        "sources_reused": sum(e["outcome"] == "REUSED" for e in events["events"]),
        "llm_calls": 0,
        "embedding_calls": 0,
        "gpu_runs": 0,
        "predictive_model_runs": 0,
        "raw_large_data_rebuilds": 0,
    }
    statuses = {f"P{i:03}": ("complete" if i == 69 else "partial") for i in range(69, 79)}
    artifact_paths = [
        "evaluation_registry/phase12_environment_correction.json",
        "data_registry/dataset_roles.yaml",
        "src/cetra_aml/data/local.py",
        "knowledge_registry/phase12_sources.json",
        "knowledge_registry/phase12_snapshot.json",
        "knowledge_registry/phase12_coverage.json",
        "knowledge_registry/phase12_taxonomy.json",
        "knowledge_registry/phase12_case_compatibility.json",
        "knowledge_registry/phase12_candidates.json",
        "evaluation_registry/phase12_acquisition_events.json",
        "evaluation_registry/phase12_experiment_records.json",
        "src/cetra_aml/knowledge/provenance.py",
        "src/cetra_aml/knowledge/acquisition.py",
        "src/cetra_aml/schemas/phase12.schema.json",
        "src/cetra_aml/schemas/experiment_result.schema.json",
        "scripts/build_phase12_corpus.py",
        "scripts/validate_phase12.py",
        "tests/test_phase12.py",
        "docs/knowledge_corpus_contract.md",
    ]
    evidence = {
        "schema_version": "1.0.0",
        "phase": "PHASE_12",
        "decision": "KB-PATH-4 — ACQUISITION_BLOCKED",
        "snapshot_fingerprint": snapshot["fingerprint"],
        "task_statuses": statuses,
        "hypotheses": {
            "H12.1": "PARTIAL",
            "H12.2": "NOT_SUPPORTED",
            "H12.3": "SUPPORTED_IMPLEMENTATION",
            "H12.4": "SUPPORTED_IMPLEMENTATION",
            "H12.5": "PARTIAL",
            "H12.6": "SUPPORTED_IMPLEMENTATION",
        },
        "claims": {
            "C12-1": "PARTIAL",
            "C12-2": "NOT_SUPPORTED",
            "C12-3": "SUPPORTED_IMPLEMENTATION",
            "C12-4": "SUPPORTED_IMPLEMENTATION",
            "C12-5": "PARTIAL",
        },
        "quality": quality,
        "limits": [
            "FATF HTTP 403; no mirror substitution.",
            "Three DOJ HTTP 200 responses are bot-verification HTML, not publication bytes.",
            "P079/P080/P082/P083 belong to Phase 13; no normalized corpus or real citation anchors produced.",
            "Authority/currentness metadata does not establish universal legal applicability.",
            "Case procedural status is as reported at publication, not a current docket adjudication.",
            "OFAC snapshots cannot answer current sanctions status or approximate matches.",
            "No detection, retrieval or LLM-grounding evaluation claim.",
            "Actual verification environment: Python 3.12.14; Python 3.11 not tested. See append-only environment correction.",
            "No full-text redistribution; per-item rights review remains pending.",
            "Peak RAM was not measured; null is explicitly gated to source acquisition records.",
            "Network reacquisition cannot guarantee historical bytes; fail closed on checksum drift.",
        ],
        "artifacts": {p: file_sha256(ROOT / p) for p in artifact_paths},
    }
    write("evaluation_registry/phase12_corpus_evidence.json", evidence)
    tasks = yaml.safe_load((ROOT / "planning/master_work_breakdown.yaml").read_text())["tasks"]
    counts = Counter(t["status"] for t in tasks)
    lines = [
        "# Phase 12 — authoritative AML source foundation",
        "",
        "## 1. Status and exact master-plan tasks",
        "",
        "**KB-PATH-4 — ACQUISITION_BLOCKED. Phase 12 is partial; do not start retrieval.**",
        "",
        "| Task | Exact title | Status |",
        "| --- | --- | --- |",
    ]
    lines += [
        f"| {t['id']} | {t['canonical_title']} | {t['status']} |" for t in tasks if t["phase"] == 12
    ]
    lines += [
        "",
        "P069 defines the source contract completely. P070 has four blocked FATF downloads; P073/P076 have quarantined case pages. P071/P072/P074/P075 have acquired source artifacts, and P077/P078 have audit/versioning implementations, but remain partial while collection and sequential dependency gates are unmet. P066 and all earlier deferred work retain their entering states.",
        "",
        "## 2. Governance to evidence grounding",
        "",
        "GOV-PATH-3 supplies frozen model-specific governance. This phase prepares independent official context for future HIGH_RISK, LOW_CONFIDENCE, ABSTENTION and manual review. No individual test case or score was inspected to select sources.",
        "",
        "## 3. Corpus design",
        "",
        "Predeclared 16 narrative publications and two structured resources. No crawl, academic-paper substitution, external LLM calls, model loading or generated summaries. Acquisition validates format and a bounded identity probe only. Full parsing, cleaning and page/section extraction belong to P079/P080/P082.",
        "",
        "## 4. Authority hierarchy",
        "",
        "FATF international standards; OFAC US sanctions guidance/data; FinCEN US guidance/advisories/alerts; DOJ US case releases. The corpus is operational evidence, separate from academic research and predictive labels.",
        "",
        "## 5. Canonical source inventory",
        "",
        "These are acquisition candidates and verified raw sources, **not an admitted grounding corpus**. Full URLs, retrieval timestamps, versions, rights flags and raw SHA-256 are in `knowledge_registry/phase12_sources.json`. Anchor count is zero for every narrative source.",
        "",
        "| Source ID | Authority | Title | Publication date | Kind/status | Jurisdiction | Currentness | Topics | Raw SHA-256 | Anchors | Redistribution | Acquisition |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    lines += [
        f"| {s['source_id']} | {s['authority']} | [{s['canonical_title']}]({s['official_url']}) | {s['publication_date']} | {s['document_status']} | {s['jurisdiction']} | {s['currentness']} | {', '.join(s['topic_tags'])} | {s['raw_sha256']} | 0 | {s['redistribution_status']} | {s['acquisition_status']} |"
        for s in sources
    ]
    sections = {
        "6. FATF corpus": "Official pages verify Recommendations amended June 2026, 2021 VA/VASP guidance, the seventh targeted update (16 July 2026) and DeFi report (21 July 2026). All four raw download endpoints returned HTTP 403. No raw FATF PDF/version verification is claimed. The 2021 official page warns that it omits later standard revisions; the Recommendations companion is a project curation requirement motivated by that warning, not a legal conflict ruling.",
        "7. OFAC corpus and structured data": "Guidance acquired; the single official virtual-currency FAQ topic contains all eight requested IDs (559, 560, 561, 562, 563, 594, 646, 647). SDN and consolidated non-SDN XML acquired separately. OFAC SLS delegates downloads to its exact AWS GovCloud publication bucket; signed query parameters are not retained. This is official service transport, not a mirror. No sanctions screening, ownership inference or narrative flattening.",
        "8. FinCEN guidance and typologies": "FIN-2019-G001; FIN-2019-A003; FIN-2026-Alert005 (3 September 2026); FIN-2025-NTC1 (4 August 2025); digital-asset scam financial trend analysis; Paxful release. The financial trend analysis has an August 2026 cover and a September 3 official release; these dates are not silently equated. Search results also surfaced an obsolete A002 PDF representation; the official A003 landing-page link controls.",
        "9. Enforcement and historical case seeds": "Acquired: Huione infrastructure seizure, 23 June 2026 (SEIZED), and FinCEN Paxful penalty release, 9 December 2025 (PENALTY_ASSESSED). Quarantined: AudiA6 11 June 2026 (CHARGED), July 21 scam civil forfeiture complaints (CIVIL_FORFEITURE_ALLEGED), and historical Carl Force/Silk Road sentencing 19 October 2015 (SENTENCED). These procedural states come from official publication pages; quarantined raw responses cannot ground case statements.",
        "10. Currentness and supersession audit": "Currentness is as-of the 2026-09-05 audit, never eternal validity. Older guidance is HISTORICAL_WITH_CONTEXT. No undocumented supersession edges were invented. Official source/version URLs remain explicit; missing raw FATF versions remain acquisition-blocked.",
        "11. Jurisdiction and legal status": "GLOBAL_STANDARD and US_FEDERAL are distinct. FATF is not directly binding domestic law. Guidance, implementation reports, advisories, alerts, sanctions data and enforcement procedures have separate controlled statuses. A charge or forfeiture allegation is not guilt; a dated release is not the current docket.",
        "12. Acquisition and checksums": f"Snapshot `{snapshot['snapshot_id']}`, date `{snapshot['snapshot_date']}`, fingerprint `{snapshot['fingerprint']}`. Cache reuse checks URL/version/manifest/bytes before network. Existing snapshot mutation is rejected. Failed HTTP and identity checks remain explicit acquisition events. Reproduction must use the lawful local bytes or reacquire exact matching bytes; changed live URLs require a new versioned snapshot.",
        "13. Extraction": "No normalized document artifacts were produced. The acquisition probe uses native PDF text for at most the first five pages (first two for early successful attempts), HTML identity checks, and basic XML root/count/date validation. No OCR, full-document parser pipeline, legal wording cleanup, table reconstruction or section extraction ran. These are Phase 13 tasks.",
        "14. Citation anchors": "Versioned anchor and normalized-document schemas plus synthetic fixture lineage tests are implemented. Real documents anchored: 0; real anchors: 0. Citation readiness is DEFERRED_P079_P082, not passed. The prompt/master-plan conflict is recorded in the source audit. Future anchors must resolve raw hash, exact block hash, page/section and extraction version.",
        "15. Dynamic-source handling": "SDN and consolidated non-SDN retain list names, source format, raw checksums, timestamps and observed Publish_Date values in integrity_facts. Later updates require new snapshots and can invalidate current-status claims. No approximate names/wallet matches, current sanctions assertions or entity-to-label conversion.",
        "16. Licensing and redistribution": "All raw bytes, including quarantined bot pages, are ignored under data/knowledge. No normalized full text is tracked. Current FATF terms license written content under CC BY 4.0 with exceptions; individual third-party rights and historical notices require review. Other per-item redistribution is UNKNOWN. Public availability is not treated as permission.",
        "17. Coverage matrix": "The controlled matrix records candidate and acquired source IDs separately. Authority, jurisdiction and document status join through the source registry. Tags describe publication subjects only; coverage is not retrieval effectiveness.\n\n"
        + "\n".join(
            ["| Topic | Acquired source IDs | State |", "| --- | --- | --- |"]
            + [
                f"| {t} | {', '.join(v['acquired_source_ids']) or 'None'} | {v['status']} |"
                for t, v in coverage["topics"].items()
            ]
        ),
        "18. Corpus quality metrics": "\n".join(
            ["| Metric | Value |", "| --- | --- |"] + [f"| {k} | {v} |" for k, v in quality.items()]
        ),
        "19. Phase 11 compatibility": "The compatibility registry fingerprints six Phase 11 schema/governance artifacts. Future context fields are target_unit, alert_tier, reasons and explanation_status. Scores/probabilities are not query text. No query generator or prompt exists; risk, calibration, confidence, alerts, abstention, rank and tier are immutable.",
        "20. Research and evidence claims": "C12-1 primary provenance PARTIAL; C12-2 real citation anchoring NOT_SUPPORTED; C12-3 structured separation SUPPORTED_IMPLEMENTATION; C12-4 status distinctions SUPPORTED_IMPLEMENTATION; C12-5 complete snapshot reproducibility PARTIAL. H12.1 PARTIAL, H12.2 NOT_SUPPORTED, H12.3/H12.4/H12.6 SUPPORTED_IMPLEMENTATION, H12.5 PARTIAL. No AML detection-performance, retrieval-quality or LLM grounding claims.",
        "21. Limitations": "\n".join("- " + s for s in evidence["limits"]),
        "22. Credit and compute efficiency": "25 bounded acquisition attempts; 19 payload downloads including rejected payloads; one additional discarded connectivity-probe HTML download. Discovery/verification web requests are separate from local corpus downloads. One small pypdf dependency installation; zero corpus LLM calls, embeddings, GPU runs, predictive experiments or raw-data rebuilds. No local sources existed to reuse. Stable manifest replay is offline. Exact Codex credit consumption is unavailable. The first full pytest exposed a data/knowledge discovery regression; it was fixed and justifies one full-suite rerun. See phase_12_verification.md for exact results.",
        "23. Task ledger": f"P001-P200 remain exactly once. Counts: {dict(counts)}; total {len(tasks)}. Only P069-P078 change state. Prior MDA-E/MDA-F/Phase 11 work stays unstaged and uncommitted. docs/master_execution_plan.md is generated from YAML. The 11 registered predictive datasets and 13 role records are unchanged; the knowledge folder is explicitly excluded as infrastructure, and source documents never become labels.",
        "24. Phase 13 readiness": "Not authorized to start in this turn; acquisition gaps must first be resolved through official access. Then use frozen sources, metadata, taxonomy, rights flags and structured manifests for the exact next tasks:\n\n"
        + "\n".join(
            f"- {t['id']}: {t['canonical_title']} (planned)" for t in tasks if t["phase"] == 13
        )
        + "\n\nNormalized manifests and real anchors are absent by the master-plan boundary. Do not start P084+ embeddings/retrieval or generative reporting.",
    }
    for title, body in sections.items():
        lines.extend(["", "## " + title, "", body])
    lines += [
        "",
        "## Repository changes and reproduction",
        "",
        "```text",
        "src/cetra_aml/knowledge/{acquisition,provenance}.py",
        "src/cetra_aml/schemas/{phase12,experiment_result}.schema.json",
        "knowledge_registry/phase12_{candidates,sources,snapshot,taxonomy,coverage,case_compatibility}.json",
        "evaluation_registry/phase12_{acquisition_events,experiment_records,corpus_evidence}.json",
        "scripts/{build_phase12_corpus,validate_phase12,report_phase12}.py",
        "tests/test_phase12.py",
        "docs/{phase_12_report,phase_12_verification,knowledge_corpus_contract}.md",
        "```",
        "",
        "Also changed: data_registry/dataset_roles.yaml (knowledge infrastructure only), src/cetra_aml/data/local.py (discovery exclusion), .gitignore, pyproject.toml, planning/master_work_breakdown.yaml, generated docs/master_execution_plan.md, research_registry/source_audit.yaml, research_registry/evidence_matrix.yaml, root/compatibility project-status pages and docs/README.md. Exact commands/results and initial/final worktree audit are in phase_12_verification.md.",
        "",
        'Clean-clone setup: `py -3.11 -m venv .venv`, then `.\\.venv\\Scripts\\python.exe -m pip install -e ".[dev,knowledge]"`; `.\\.venv\\Scripts\\python.exe scripts/validate_phase12.py` verifies tracked contracts offline. Full historical-suite prerequisites remain in pyproject.toml/Makefile. `--real-local` requires the matching lawfully held ignored source files. On this frozen v1, build_phase12_corpus.py performs verification only; it cannot silently replace missing or updated evidence. A new acquisition snapshot needs new versioned registry paths.',
        "",
        "Phase 1 implemented contracts only: no real data integration, training, retrieval index, generated report or dashboard. This historical statement does not negate the later phases already present. Phase 12 adds no predictive integration, training, retrieval, investigation report or dashboard.",
    ]
    (ROOT / "docs/phase_12_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
