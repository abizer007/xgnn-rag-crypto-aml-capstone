# Phase 13 deterministic corpus handoff

Decision: **CORPUS-PATH-2 — READY_WITH_LIMITED_STRUCTURE**.

## Scope and task status

- P079 — PDF, HTML and Structured-Document Parsing: complete
- P080 — Document Cleaning and Deduplication: complete
- P081 — AML-Specific Chunking Strategy: complete
- P082 — Page, Section, Jurisdiction and Date Metadata Extraction: complete
- P083 — Knowledge-Corpus Quality Validation: complete

## Frozen lineage

The immutable text snapshot retains its initial conservative SOURCE_PARSE_BLOCKED status. The separately versioned, checksum-bound page assessment resolves all three non-substantive native-text gaps; current readiness is determined by the validator and evidence, without rewriting text or anchors.

Parent: `phase12-corpus-v2-2026-09-06`; 18 sources = 16 narrative + 2 structured.
Parent fingerprint: `6ef2e7f66749a308e67398997daab579039021df8539c106923c6b181eb6cec1`.
Derived: `phase13-normalized-corpus-v1-2026-09-06`.
Derived fingerprint: `5baaa3694d50a0ee77d420e5777af5c0449760979dbd3ff42530d8cac29637dd`.
Parser fingerprint: `daf4cb5fc97d74344601019463bbe39877d6461226758290531ad7c2a1f43a28`.
Normalization fingerprint: `aa0c10ee377ddf267c7b17a54dac5d4f05ee6cec4b57f3b5c4fd93a2cbb63f86`.
Chunk policy fingerprint: `750f1b830f21fba410935ec1ab36fefdce59de9531c3ea35c21421bdb56766e2`.

v1/v2 source bytes and historical evidence remain unchanged. Updated Phase 12 validators use checksum-verified archived versions for historical implementation checks and require matching new phase evidence for ledger progression.

## Narrative corpus statistics

| Source | Authority | Format | Pages | Raw blocks | Normalized blocks | Chunks | Anchors | Words | Mean words | Quality flags |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| FATF_REC_2026 | FATF | application/pdf | 151 | 1212 | 1212 | 229 | 1212 | 53834 | 235.08 | SECTION_STRUCTURE_LIMITED, TABLE_STRUCTURE_LIMITED, FIGURE_SEMANTICS_NOT_EXTRACTED |
| FATF_VASP_2021 | FATF | application/pdf | 111 | 757 | 757 | 166 | 757 | 52828 | 318.24 | SECTION_STRUCTURE_LIMITED, TABLE_STRUCTURE_LIMITED, FIGURE_SEMANTICS_NOT_EXTRACTED |
| FATF_UPDATE_2026 | FATF | application/pdf | 34 | 340 | 340 | 38 | 340 | 11570 | 304.47 | SECTION_STRUCTURE_LIMITED, TABLE_STRUCTURE_LIMITED, FIGURE_SEMANTICS_NOT_EXTRACTED |
| FATF_DEFI_2026 | FATF | application/pdf | 49 | 423 | 423 | 38 | 423 | 18426 | 484.89 | SECTION_STRUCTURE_LIMITED, TABLE_STRUCTURE_LIMITED, FIGURE_SEMANTICS_NOT_EXTRACTED |
| OFAC_VC_GUIDANCE_2021 | OFAC | application/pdf | 28 | 77 | 77 | 13 | 77 | 6555 | 504.23 | SECTION_STRUCTURE_LIMITED, TABLE_STRUCTURE_LIMITED, FIGURE_SEMANTICS_NOT_EXTRACTED, NATIVE_TEXT_LIMITED |
| OFAC_VC_FAQS | OFAC | text/html | 0 | 8 | 8 | 8 | 8 | 1415 | 176.88 | PASS |
| FINCEN_CVC_GUIDANCE_2019 | FinCEN | application/pdf | 30 | 256 | 256 | 27 | 256 | 12559 | 465.15 | SECTION_STRUCTURE_LIMITED, TABLE_STRUCTURE_LIMITED, FIGURE_SEMANTICS_NOT_EXTRACTED |
| FINCEN_CVC_ADVISORY_2019 | FinCEN | application/pdf | 12 | 126 | 126 | 10 | 126 | 4559 | 455.90 | SECTION_STRUCTURE_LIMITED, TABLE_STRUCTURE_LIMITED, FIGURE_SEMANTICS_NOT_EXTRACTED |
| FINCEN_SCAM_ALERT_2026 | FinCEN | application/pdf | 16 | 173 | 173 | 38 | 173 | 5782 | 152.16 | SECTION_STRUCTURE_LIMITED, TABLE_STRUCTURE_LIMITED, FIGURE_SEMANTICS_NOT_EXTRACTED |
| FINCEN_KIOSK_2025 | FinCEN | application/pdf | 12 | 129 | 129 | 13 | 129 | 5932 | 456.31 | SECTION_STRUCTURE_LIMITED, TABLE_STRUCTURE_LIMITED, FIGURE_SEMANTICS_NOT_EXTRACTED |
| FINCEN_SCAM_TRENDS_2026 | FinCEN | application/pdf | 14 | 88 | 88 | 9 | 88 | 4559 | 506.56 | SECTION_STRUCTURE_LIMITED, TABLE_STRUCTURE_LIMITED, FIGURE_SEMANTICS_NOT_EXTRACTED |
| FINCEN_PAXFUL_2025 | FinCEN | text/html | 0 | 14 | 14 | 3 | 14 | 698 | 232.67 | PASS |
| DOJ_HUIONE_2026 | DOJ | text/html | 0 | 34 | 34 | 4 | 34 | 924 | 231.00 | PASS |
| DOJ_AUDIA6_2026 | DOJ | application/json | 0 | 18 | 18 | 2 | 18 | 638 | 319.00 | PASS |
| DOJ_SCAM_FORFEITURE_2026 | DOJ | application/json | 0 | 15 | 15 | 2 | 15 | 766 | 383.00 | PASS |
| DOJ_FORCE_2015 | DOJ | application/json | 0 | 12 | 12 | 3 | 12 | 1423 | 474.33 | PASS |

## Structured authority snapshots

| Source | Parsed records | Declared records | List timestamp | Status |
|---|---:|---:|---|---|
| OFAC_SDN | 19329 | 19329 | 09/04/2026 | STRUCTURED_SOURCE |
| OFAC_NON_SDN | 481 | 481 | 07/27/2026 | STRUCTURED_SOURCE |

UIDs, aliases, programs, addresses, identifiers (including explicitly typed digital currency addresses), remarks and raw field trees remain local. No entity matching or sanctions-status API exists. Field coverage is in the structured-authority manifest.

## Global quality gates

All values are computed from manifests; local validation reconstructs every chunk from normalized blocks and verifies source bytes.

| Metric | Value |
|---|---|
| narrative_sources_expected | 16 |
| narrative_sources_parsed | 16 |
| structured_sources_expected | 2 |
| structured_sources_parsed | 2 |
| source_parse_success_rate | 1.0 |
| pages_processed | 457 |
| native_text_pages | 454 |
| empty_pages | 3 |
| ocr_pages | 0 |
| raw_blocks | 3682 |
| normalized_blocks | 3682 |
| chunks | 603 |
| anchors | 3682 |
| mean_chunk_words | 302.60033167495857 |
| median_chunk_words | 396 |
| p5_chunk_words | 9 |
| p95_chunk_words | 552 |
| min_chunk_words | 2 |
| max_chunk_words | 824 |
| hard_max_violations | 0 |
| oversize_atomic_blocks | 0 |
| orphan_chunks | 0 |
| orphan_anchors | 0 |
| duplicate_chunk_ids | 0 |
| duplicate_anchor_ids | 0 |
| raw_duplicate_documents | 0 |
| exact_duplicate_normalized_documents | 0 |
| exact_duplicate_chunks | 2 |
| chunks_missing_source_checksum | 0 |
| chunks_missing_authority | 0 |
| chunks_missing_jurisdiction | 0 |
| doj_chunks_missing_procedural_status | 0 |
| pdf_chunks_missing_page | 0 |
| structured_records_missing_timestamp | 0 |
| chunk_anchor_coverage_percent | 100.0 |
| pdf_page_coverage_percent | 100.0 |
| section_coverage_percent | 85.24046434494196 |
| publication_date_coverage_percent | 60.69651741293532 |
| normalized_block_coverage | 1.0 |
| total_overlap_words | 0 |
| source_identity_mismatches | 0 |
| chunk_source_checksum_failures | 0 |
| procedural_status_inheritance_failures | 0 |
| dates_missing_when_parent_present | 0 |
| anchor_resolution_failures | 0 |
| authority_inheritance_failures | 0 |
| jurisdiction_inheritance_failures | 0 |

## Cleaning, deduplication and structural limits

Removal audit counts: `{'REPEATED_FOOTER': 185, 'PAGE_NUMBER': 108, 'SCRIPT_STYLE': 10, 'HTML_NAVIGATION': 27}`. Raw extracted text is retained unchanged. NFC/whitespace normalization, soft-hyphen repair and visible-hyphen line-wrap joins do not paraphrase text. Synthetic regressions cover AML/CFT, VA-enabled, risk-based, cross-border and peer-to-peer.

HTML/API uses exact article/FAQ selectors, native headings/lists/tables, node locators and source-registry metadata. All DOJ chunks preserve procedural status. OFAC FAQs remain separate Q+A atomic units. FinCEN RED_FLAG roles require an explicit red-flag heading. FATF Recommendation metadata requires explicit Recommendation syntax; full legal hierarchy/numbered Recommendation coverage is NOT proven. PDF tables retain extracted text; row/column geometry and figure semantics remain limited. Repeated copyright/page-number elements are audited; other repeated text is retained conservatively.

Exact raw/normalized/chunk duplicate groups are reported, without cross-publication paragraph deletion. No fuzzy comparison or automatic alternate-publication merging is attempted. Chunks use recognized sections and whole blocks, target 450 words, no overlap, explicit short-section and oversized-atomic exceptions. No block is dropped or padded. There is no semantic completeness claim for unrecognized PDF structure.

Physical pages and printed labels are distinct. Unknown labels/dates remain unknown. The local review directory contains deterministic first/middle/last chunks per narrative source, with **human review pending**. No LLM reviewed or rewrote source evidence. Only the three native-text gaps were visually inspected (cover, branding, decorative map); no full layout or semantic corpus review is claimed.

## Determinism and compute

Successful recorded builds: 2. Repeat-build fingerprint parity: **True**.

| Run | Parsed | Cache reused | Seconds | Python allocation peak MiB |
|---|---:|---:|---:|---:|
| phase13-20260906T111220791686 (SUCCEEDED) | 18 | 0 | 376.885 | 1159.166 |
| phase13-20260906T112406194067 (SUCCEEDED) | 0 | 18 | 33.497 | 559.655 |

Pipeline network calls, downloads, LLM calls, embeddings, GPU runs, model inference and OCR calls: **0**. These counts exclude the coding assistant conversation. Codex credits are not measured. Peak memory is tracemalloc Python allocations, not process RSS. Actual runtime: Python 3.12.14; Python 3.11 validation not run. No multiprocessing or dependency installation.

## Research claims and limitations

- C13-1: SUPPORTED_IMPLEMENTATION — All required narratives parse without generative processing.
- C13-2: SUPPORTED_IMPLEMENTATION — Every narrative chunk has exact local anchor lineage.
- C13-3: SUPPORTED_IMPLEMENTATION — Authority, jurisdiction, dates, currentness and procedural metadata survive normalization.
- C13-4: PARTIAL — Structural chunks preserve recognized section boundaries with explicit atomic size exceptions.
- C13-5: SUPPORTED_IMPLEMENTATION — OFAC structured snapshots remain separate from narrative evidence.
- C13-6: SUPPORTED_IMPLEMENTATION — Frozen corpus passes deterministic provenance gates; retrieval quality remains untested.

Corpus integrity is mechanically tested. Retrieval accuracy, grounding performance, hallucination reduction, investigator usefulness and full semantic preservation are not evaluated. Limited PDF structure must be considered before defining retrieval evaluation units. Rights conflicts, third-party redistribution review, unknown source dates and academic DOI/title issues remain unresolved in the source audit. P066 and earlier model limitations are unchanged.

## Rights and storage

Metadata manifests/schemas/statistics are reviewable Git candidates. Full source text, normalized evidence, chunks, OFAC records and review/removal text stay under ignored `data/knowledge/`. Raw/normalized Git permission remains false; no files were staged, committed or pushed.

## Ledger and datasets

Exact P001-P200 counts: `{'complete': 63, 'PARTIAL': 4, 'planned': 132, 'partial': 1}`. All 200 canonical IDs and titles are preserved.
Registered datasets unchanged: elliptic, elliptic_plus_plus, amlsim, ibm_aml_synthetic, elliptic2, ethereum_fraud, amlworld, ieee_cis, paysim, yelpchi, amazon_fraud_graph.

complete: P001, P002, P003, P004, P005, P006, P007, P008, P011, P012, P015, P016, P017, P018, P019, P020, P021, P022, P023, P024, P025, P026, P027, P028, P029, P030, P031, P032, P033, P034, P035, P036, P037, P038, P039, P040, P041, P042, P046, P050, P060, P061, P062, P063, P064, P065, P067, P068, P069, P070, P071, P072, P073, P074, P075, P076, P077, P078, P079, P080, P081, P082, P083

PARTIAL: P009, P010, P013, P014

planned: P043, P044, P045, P047, P048, P049, P051, P052, P053, P054, P055, P056, P057, P058, P059, P084, P085, P086, P087, P088, P089, P090, P091, P092, P093, P094, P095, P096, P097, P098, P099, P100, P101, P102, P103, P104, P105, P106, P107, P108, P109, P110, P111, P112, P113, P114, P115, P116, P117, P118, P119, P120, P121, P122, P123, P124, P125, P126, P127, P128, P129, P130, P131, P132, P133, P134, P135, P136, P137, P138, P139, P140, P141, P142, P143, P144, P145, P146, P147, P148, P149, P150, P151, P152, P153, P154, P155, P156, P157, P158, P159, P160, P161, P162, P163, P164, P165, P166, P167, P168, P169, P170, P171, P172, P173, P174, P175, P176, P177, P178, P179, P180, P181, P182, P183, P184, P185, P186, P187, P188, P189, P190, P191, P192, P193, P194, P195, P196, P197, P198, P199, P200

partial: P066

## Next phase — not executed

- P084 — Sentence-Transformer Embedding Pipeline (planned)
- P085 — FAISS Vector Index Development (planned)
- P086 — ChromaDB Vector Index Alternative (planned)
- P087 — BM25 Lexical Retrieval Baseline (planned)
- P088 — Dense Semantic Retrieval Baseline (planned)
- P089 — Hybrid Lexical-Semantic Retrieval (planned)
- P090 — Metadata-Filtered Retrieval (planned)
- P091 — Jurisdiction-Aware Retrieval (planned)
- P092 — Date- and Version-Aware Retrieval (planned)
- P093 — Cross-Encoder Reranking (planned)

The handoff is the frozen document/chunk/anchor/structured manifests, parser/chunk fingerprints, quality evidence and inherited rights/currentness metadata. No Phase 14 artifact exists in this derived snapshot. Full PDF structural fidelity remains a limitation; retrieval development must not treat heuristic structure as an authoritative legal hierarchy.

## Repository changes and reproduction

```text
src/cetra_aml/knowledge/{parsing,preparation,corpus_quality}.py
src/cetra_aml/schemas/{phase13,phase13_acceptance}.schema.json
src/cetra_aml/schemas/phase13_acceptance.schema.json
scripts/{build_phase13_corpus,validate_phase13,report_phase13}.py
tests/test_phase13.py
knowledge_registry/phase13_*.{json,yaml}
knowledge_registry/history/phase12r_*.py.txt
evaluation_registry/{phase13_*,research_claims_phase13.yaml}
docs/{phase_13_report,knowledge_preparation_contract}.md
planning/master_work_breakdown.yaml -> docs/master_execution_plan.md
data/knowledge/phase13-*/ (local, ignored)
```

Changed shared files: Phase 12 validator/recovery compatibility, source audit, ledger, generated master plan and project status documentation. Existing dirty files are preserved. Exact final commands/results are recorded in [verification](phase_13_verification.md).

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -e ".[dev,knowledge,phase4,phase5,phase6,phase7,phase8,explainability]"
.venv/Scripts/python.exe -m pytest tests/test_phase13.py -q
.venv/Scripts/python.exe scripts/validate_phase13.py
# Restore exact lawful local paths/checksums for the following commands:
.venv/Scripts/python.exe scripts/build_phase13_corpus.py --real-local
.venv/Scripts/python.exe scripts/validate_phase13.py --real-local --require-ready
```

Install commands above are clean-clone instructions, not commands run in this phase. A clean clone has no restricted full text. Phase 1 itself implements no real data integration, training, retrieval index, generated investigation report or dashboard; subsequent phase evidence is separate.

## Final verification outcome

All required checks passed. The single full repository pytest execution passed 374 tests
with 4 existing library warnings in 67.42 seconds. After the final status-message/schema
follow-up, 79 affected tests passed (35 Phase 13 and 44 Phase 12/12R). CPU smoke: 3 passed.
Ruff format: 167 files; Ruff lint: pass; strict mypy: 87 source files. Master ledger/render,
dataset registry, evidence matrix, Phase 11, Phase 12 ready gate, Phase 13 tracked and
real-local ready gates all passed. Final git diff --check passed. The full suite was not
repeated. Exact commands, timing and output are in phase_13_verification.md.
