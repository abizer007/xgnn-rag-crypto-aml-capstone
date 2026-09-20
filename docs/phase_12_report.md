# Phase 12 — authoritative AML source foundation

## 1. Status and exact master-plan tasks

**KB-PATH-4 — ACQUISITION_BLOCKED. Phase 12 is partial; do not start retrieval.**

| Task | Exact title | Status |
| --- | --- | --- |
| P069 | AML Knowledge-Corpus Source Definition | complete |
| P070 | FATF Document Collection | partial |
| P071 | OFAC Guidance and Sanctions Document Collection | partial |
| P072 | Virtual-Asset Regulatory Guidance Collection | partial |
| P073 | Public Enforcement-Case Collection | partial |
| P074 | Cryptocurrency Laundering-Typology Collection | partial |
| P075 | Public Threat-Intelligence Report Collection | partial |
| P076 | Historical Cryptocurrency Crime-Case Collection | partial |
| P077 | Knowledge-Corpus Licensing and Provenance Audit | partial |
| P078 | Document Versioning and Checksum Registry | partial |

P069 defines the source contract completely. P070 has four blocked FATF downloads; P073/P076 have quarantined case pages. P071/P072/P074/P075 have acquired source artifacts, and P077/P078 have audit/versioning implementations, but remain partial while collection and sequential dependency gates are unmet. P066 and all earlier deferred work retain their entering states.

## 2. Governance to evidence grounding

GOV-PATH-3 supplies frozen model-specific governance. This phase prepares independent official context for future HIGH_RISK, LOW_CONFIDENCE, ABSTENTION and manual review. No individual test case or score was inspected to select sources.

## 3. Corpus design

Predeclared 16 narrative publications and two structured resources. No crawl, academic-paper substitution, external LLM calls, model loading or generated summaries. Acquisition validates format and a bounded identity probe only. Full parsing, cleaning and page/section extraction belong to P079/P080/P082.

## 4. Authority hierarchy

FATF international standards; OFAC US sanctions guidance/data; FinCEN US guidance/advisories/alerts; DOJ US case releases. The corpus is operational evidence, separate from academic research and predictive labels.

## 5. Canonical source inventory

These are acquisition candidates and verified raw sources, **not an admitted grounding corpus**. Full URLs, retrieval timestamps, versions, rights flags and raw SHA-256 are in `knowledge_registry/phase12_sources.json`. Anchor count is zero for every narrative source.

| Source ID | Authority | Title | Publication date | Kind/status | Jurisdiction | Currentness | Topics | Raw SHA-256 | Anchors | Redistribution | Acquisition |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FATF_REC_2026 | FATF | [The FATF Recommendations](https://www.fatf-gafi.org/content/dam/fatf-gafi/recommendations/fatf-recommendations-2012.pdf) | UNKNOWN | INTERNATIONAL_STANDARD | GLOBAL_STANDARD | CURRENT_AS_OF_SNAPSHOT | AML, CFT, RISK_BASED_APPROACH, TRAVEL_RULE, REGULATORY_SUPERVISION | UNKNOWN | 0 | UNKNOWN | ACQUISITION_BLOCKED |
| FATF_VASP_2021 | FATF | [Updated Guidance for a Risk-Based Approach to Virtual Assets and Virtual Asset Service Providers](https://www.fatf-gafi.org/content/dam/fatf-gafi/guidance/Updated-Guidance-VA-VASP.pdf.coredownload.inline.pdf) | 2021-10-28 | OFFICIAL_GUIDANCE | GLOBAL_STANDARD | HISTORICAL_WITH_CONTEXT | AML, VIRTUAL_ASSET, VASP, RISK_BASED_APPROACH, TRAVEL_RULE, P2P, REGULATORY_SUPERVISION | UNKNOWN | 0 | UNKNOWN | ACQUISITION_BLOCKED |
| FATF_UPDATE_2026 | FATF | [Seventh Targeted Update on Implementation of the FATF Standards on Virtual Assets and Virtual Asset Service Providers](https://www.fatf-gafi.org/content/dam/fatf-gafi/reports/7th-targeted-update-on-implementation-fatf-standards-vas-vasps-2026.pdf.coredownload.pdf) | 2026-07-16 | IMPLEMENTATION_REPORT | GLOBAL_STANDARD | CURRENT_AS_OF_SNAPSHOT | AML, VIRTUAL_ASSET, VASP, TRAVEL_RULE, REGULATORY_SUPERVISION | UNKNOWN | 0 | UNKNOWN | ACQUISITION_BLOCKED |
| FATF_DEFI_2026 | FATF | [Targeted Report on Regulatory Challenges from Decentralised Finance (DeFi)](https://www.fatf-gafi.org/content/dam/fatf-gafi/reports/targeted-report-decentralised-finance-2026.pdf.coredownload.pdf) | 2026-07-21 | IMPLEMENTATION_REPORT | GLOBAL_STANDARD | CURRENT_AS_OF_SNAPSHOT | DEFI, VIRTUAL_ASSET, RANSOMWARE, LAUNDERING_SERVICE, REGULATORY_SUPERVISION | UNKNOWN | 0 | UNKNOWN | ACQUISITION_BLOCKED |
| OFAC_VC_GUIDANCE_2021 | OFAC | [Sanctions Compliance Guidance for the Virtual Currency Industry](https://ofac.treasury.gov/system/files/126/virtual_currency_guidance_brochure.pdf) | 2021-10-15 | OFFICIAL_GUIDANCE | US_FEDERAL | HISTORICAL_WITH_CONTEXT | SANCTIONS, VIRTUAL_ASSET, RISK_BASED_APPROACH | ad028f6af192b7c87cf48bab16a8229b963090218bd72c7e291bb57d4ca8baa2 | 0 | UNKNOWN | ACQUIRED |
| OFAC_VC_FAQS | OFAC | [Questions on Virtual Currency](https://ofac.treasury.gov/faqs/topic/1626) | UNKNOWN | OFFICIAL_GUIDANCE | US_FEDERAL | PENDING_VERIFICATION | SANCTIONS, VIRTUAL_ASSET | e4da34d6ad355a631351556bba9af0fa9042ea0f09d3d9a0fa8c7f267c199937 | 0 | UNKNOWN | ACQUIRED |
| FINCEN_CVC_GUIDANCE_2019 | FinCEN | [Application of FinCEN's Regulations to Certain Business Models Involving Convertible Virtual Currencies](https://www.fincen.gov/system/files/2019-05/FinCEN%20CVC%20Guidance%20FINAL.pdf) | 2019-05-09 | OFFICIAL_GUIDANCE | US_FEDERAL | HISTORICAL_WITH_CONTEXT | AML, CVC, VASP, P2P, REGULATORY_SUPERVISION | 3f96bf947503c529de44cee9856939100a7d313dad75463b69064d5882bf1db7 | 0 | UNKNOWN | ACQUIRED |
| FINCEN_CVC_ADVISORY_2019 | FinCEN | [Advisory on Illicit Activity Involving Convertible Virtual Currency](https://www.fincen.gov/system/files/advisory/2019-05-10/FinCEN%20Advisory%20CVC%20FINAL%20508.pdf) | 2019-05-09 | OFFICIAL_ADVISORY | US_FEDERAL | HISTORICAL_WITH_CONTEXT | CVC, SANCTIONS_EVASION, DARKNET, P2P, CVC_KIOSK, RED_FLAG, SUSPICIOUS_ACTIVITY_REPORTING | 228e69fc0219ac2504fa5029e8bac88611e7832f4d2872ef013f0f49da61ba7b | 0 | UNKNOWN | ACQUIRED |
| FINCEN_SCAM_ALERT_2026 | FinCEN | [FinCEN Alert on Money Laundering Activity Associated with Digital Asset Investment Scam Centers](https://www.fincen.gov/system/files/2026-08/FinCEN-Alert-Scam-Centers.pdf) | 2026-09-03 | OFFICIAL_ALERT | US_FEDERAL | CURRENT_AS_OF_SNAPSHOT | SCAM_CENTER, INVESTMENT_SCAM, PIG_BUTCHERING, RED_FLAG, SUSPICIOUS_ACTIVITY_REPORTING | f4f28995f714476a454bc8e1235cc304b462ab830cc730aeff7dc75590e89e92 | 0 | UNKNOWN | ACQUIRED |
| FINCEN_KIOSK_2025 | FinCEN | [FinCEN Notice on the Use of Convertible Virtual Currency Kiosks for Scam Payments and Other Illicit Activity](https://www.fincen.gov/system/files/shared/FinCEN-Notice-CVCKIOSK.pdf) | 2025-08-04 | OFFICIAL_ADVISORY | US_FEDERAL | HISTORICAL_WITH_CONTEXT | CVC_KIOSK, CVC, RED_FLAG, SUSPICIOUS_ACTIVITY_REPORTING | c5d0876efb58ba90f6658f824a3411c58f58e707541b2d70945d65e732ed8852 | 0 | UNKNOWN | ACQUIRED |
| FINCEN_SCAM_TRENDS_2026 | FinCEN | [Financial Trend Analysis: Digital Asset Investment Scams: 2023-2025 Threat Pattern and Trend Information](https://www.fincen.gov/system/files/2026-08/FinCEN-FTA-Digital-Asset-Investment-Scams.pdf) | 2026-09-03 | IMPLEMENTATION_REPORT | US_FEDERAL | PENDING_VERIFICATION | SCAM_CENTER, INVESTMENT_SCAM, PIG_BUTCHERING | 65d2f3f9d48a50345ac3954c507561f1ccbc310adacff81a295469a2e2670533 | 0 | UNKNOWN | ACQUIRED |
| FINCEN_PAXFUL_2025 | FinCEN | [FinCEN Assesses $3.5 Million Penalty Against Paxful for Facilitating Suspicious Activity Involving Illicit Actors](https://www.fincen.gov/news/news-releases/fincen-assesses-35-million-penalty-against-paxful-facilitating-suspicious) | 2025-12-09 | ENFORCEMENT_ACTION | US_FEDERAL | HISTORICAL_WITH_CONTEXT | ENFORCEMENT, CASE_EXAMPLE, P2P, CVC, REGULATORY_SUPERVISION | 4d0ce234c50b2cea13d087264e29c36512b16374edd0408745b286331a5f3c44 | 0 | UNKNOWN | ACQUIRED |
| DOJ_HUIONE_2026 | DOJ | [Justice Department Seizes Backend Infrastructure Used by the Huione Group for Money Laundering Services](https://www.justice.gov/opa/pr/justice-department-seizes-backend-infrastructure-used-huione-group-money-laundering-services) | 2026-06-23 | OFFICIAL_PRESS_RELEASE | US_FEDERAL | PENDING_VERIFICATION | ENFORCEMENT, CASE_EXAMPLE, LAUNDERING_SERVICE, SCAM_CENTER | 5e9dca342f23873365aed88dcea759ade2e8bfad96ec9c15dcc0d011e0500de8 | 0 | UNKNOWN | ACQUIRED |
| DOJ_AUDIA6_2026 | DOJ | [Two Charged in Connection With Cryptocurrency Money Laundering Service That Allegedly Laundered Over $389 Million in Unlawful Transactions](https://www.justice.gov/usao-edpa/pr/two-charged-connection-cryptocurrency-money-laundering-service-allegedly-laundered) | 2026-06-11 | CHARGING_DOCUMENT_SUMMARY | US_FEDERAL | PENDING_VERIFICATION | ENFORCEMENT, CASE_EXAMPLE, LAUNDERING_SERVICE | fc5071ef050b1c9d3a8a878b5293adedbc70b5d9097c1b4732293348f15f7c4b | 0 | UNKNOWN | QUARANTINED_SOURCE |
| DOJ_SCAM_FORFEITURE_2026 | DOJ | [Investigations into Cryptocurrency Scams Result in Seizure of More Than $25 Million](https://www.justice.gov/usao-dc/pr/investigations-cryptocurrency-scams-result-seizure-more-25-million) | 2026-07-21 | FORFEITURE_ACTION | US_FEDERAL | PENDING_VERIFICATION | ENFORCEMENT, CASE_EXAMPLE, INVESTMENT_SCAM, SCAM_CENTER | f4bb5672deef01b896afdcef4c581b64832acc73df8151cc5fe4a5e6d02a5e07 | 0 | UNKNOWN | QUARANTINED_SOURCE |
| DOJ_FORCE_2015 | DOJ | [Former Silk Road Task Force Agent Sentenced To 78 Months In Prison For Extortion, Money Laundering, And Obstruction](https://www.justice.gov/usao-ndca/pr/former-silk-road-task-force-agent-sentenced-78-months-prison-extortion-money-laundering) | 2015-10-19 | ENFORCEMENT_ACTION | US_FEDERAL | HISTORICAL_WITH_CONTEXT | ENFORCEMENT, CASE_EXAMPLE, DARKNET | 062328c7344c0c8946a755ccd967563eabf65292c0a2ee61747cf99926709a0f | 0 | UNKNOWN | QUARANTINED_SOURCE |
| OFAC_SDN | OFAC | [OFAC Specially Designated Nationals and Blocked Persons List](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN.XML) | UNKNOWN | SANCTIONS_DATA | US_FEDERAL | DYNAMIC_SNAPSHOT_ONLY | SANCTIONS | a6fe1073e4cc3a9ea9b827f63f5ab56b80933603a8af791b21d7cacbf99da598 | 0 | UNKNOWN | ACQUIRED |
| OFAC_NON_SDN | OFAC | [OFAC Consolidated Non-SDN Sanctions List](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/CONSOLIDATED.XML) | UNKNOWN | SANCTIONS_DATA | US_FEDERAL | DYNAMIC_SNAPSHOT_ONLY | SANCTIONS | eb7707fde936d3c1660dea589948763cef25faf5e96d24d54a91fe8d3b591955 | 0 | UNKNOWN | ACQUIRED |

## 6. FATF corpus

Official pages verify Recommendations amended June 2026, 2021 VA/VASP guidance, the seventh targeted update (16 July 2026) and DeFi report (21 July 2026). All four raw download endpoints returned HTTP 403. No raw FATF PDF/version verification is claimed. The 2021 official page warns that it omits later standard revisions; the Recommendations companion is a project curation requirement motivated by that warning, not a legal conflict ruling.

## 7. OFAC corpus and structured data

Guidance acquired; the single official virtual-currency FAQ topic contains all eight requested IDs (559, 560, 561, 562, 563, 594, 646, 647). SDN and consolidated non-SDN XML acquired separately. OFAC SLS delegates downloads to its exact AWS GovCloud publication bucket; signed query parameters are not retained. This is official service transport, not a mirror. No sanctions screening, ownership inference or narrative flattening.

## 8. FinCEN guidance and typologies

FIN-2019-G001; FIN-2019-A003; FIN-2026-Alert005 (3 September 2026); FIN-2025-NTC1 (4 August 2025); digital-asset scam financial trend analysis; Paxful release. The financial trend analysis has an August 2026 cover and a September 3 official release; these dates are not silently equated. Search results also surfaced an obsolete A002 PDF representation; the official A003 landing-page link controls.

## 9. Enforcement and historical case seeds

Acquired: Huione infrastructure seizure, 23 June 2026 (SEIZED), and FinCEN Paxful penalty release, 9 December 2025 (PENALTY_ASSESSED). Quarantined: AudiA6 11 June 2026 (CHARGED), July 21 scam civil forfeiture complaints (CIVIL_FORFEITURE_ALLEGED), and historical Carl Force/Silk Road sentencing 19 October 2015 (SENTENCED). These procedural states come from official publication pages; quarantined raw responses cannot ground case statements.

## 10. Currentness and supersession audit

Currentness is as-of the 2026-09-05 audit, never eternal validity. Older guidance is HISTORICAL_WITH_CONTEXT. No undocumented supersession edges were invented. Official source/version URLs remain explicit; missing raw FATF versions remain acquisition-blocked.

## 11. Jurisdiction and legal status

GLOBAL_STANDARD and US_FEDERAL are distinct. FATF is not directly binding domestic law. Guidance, implementation reports, advisories, alerts, sanctions data and enforcement procedures have separate controlled statuses. A charge or forfeiture allegation is not guilt; a dated release is not the current docket.

## 12. Acquisition and checksums

Snapshot `phase12-corpus-v1-2026-09-05`, date `2026-09-05`, fingerprint `817b31d6847ba371de6411e3642b3ab92c955530f258e357d1d9d67e984ab0f2`. Cache reuse checks URL/version/manifest/bytes before network. Existing snapshot mutation is rejected. Failed HTTP and identity checks remain explicit acquisition events. Reproduction must use the lawful local bytes or reacquire exact matching bytes; changed live URLs require a new versioned snapshot.

## 13. Extraction

No normalized document artifacts were produced. The acquisition probe uses native PDF text for at most the first five pages (first two for early successful attempts), HTML identity checks, and basic XML root/count/date validation. No OCR, full-document parser pipeline, legal wording cleanup, table reconstruction or section extraction ran. These are Phase 13 tasks.

## 14. Citation anchors

Versioned anchor and normalized-document schemas plus synthetic fixture lineage tests are implemented. Real documents anchored: 0; real anchors: 0. Citation readiness is DEFERRED_P079_P082, not passed. The prompt/master-plan conflict is recorded in the source audit. Future anchors must resolve raw hash, exact block hash, page/section and extraction version.

## 15. Dynamic-source handling

SDN and consolidated non-SDN retain list names, source format, raw checksums, timestamps and observed Publish_Date values in integrity_facts. Later updates require new snapshots and can invalidate current-status claims. No approximate names/wallet matches, current sanctions assertions or entity-to-label conversion.

## 16. Licensing and redistribution

All raw bytes, including quarantined bot pages, are ignored under data/knowledge. No normalized full text is tracked. Current FATF terms license written content under CC BY 4.0 with exceptions; individual third-party rights and historical notices require review. Other per-item redistribution is UNKNOWN. Public availability is not treated as permission.

## 17. Coverage matrix

The controlled matrix records candidate and acquired source IDs separately. Authority, jurisdiction and document status join through the source registry. Tags describe publication subjects only; coverage is not retrieval effectiveness.

| Topic | Acquired source IDs | State |
| --- | --- | --- |
| AML | FINCEN_CVC_GUIDANCE_2019 | ACQUIRED_SOURCE_COVERAGE |
| CASE_EXAMPLE | FINCEN_PAXFUL_2025, DOJ_HUIONE_2026 | ACQUIRED_SOURCE_COVERAGE |
| CFT | None | ACQUISITION_GAP |
| CVC | FINCEN_CVC_GUIDANCE_2019, FINCEN_CVC_ADVISORY_2019, FINCEN_KIOSK_2025, FINCEN_PAXFUL_2025 | ACQUIRED_SOURCE_COVERAGE |
| CVC_KIOSK | FINCEN_CVC_ADVISORY_2019, FINCEN_KIOSK_2025 | ACQUIRED_SOURCE_COVERAGE |
| DARKNET | FINCEN_CVC_ADVISORY_2019 | ACQUIRED_SOURCE_COVERAGE |
| DEFI | None | ACQUISITION_GAP |
| ENFORCEMENT | FINCEN_PAXFUL_2025, DOJ_HUIONE_2026 | ACQUIRED_SOURCE_COVERAGE |
| INVESTMENT_SCAM | FINCEN_SCAM_ALERT_2026, FINCEN_SCAM_TRENDS_2026 | ACQUIRED_SOURCE_COVERAGE |
| LAUNDERING_SERVICE | DOJ_HUIONE_2026 | ACQUIRED_SOURCE_COVERAGE |
| P2P | FINCEN_CVC_GUIDANCE_2019, FINCEN_CVC_ADVISORY_2019, FINCEN_PAXFUL_2025 | ACQUIRED_SOURCE_COVERAGE |
| PIG_BUTCHERING | FINCEN_SCAM_ALERT_2026, FINCEN_SCAM_TRENDS_2026 | ACQUIRED_SOURCE_COVERAGE |
| RANSOMWARE | None | ACQUISITION_GAP |
| RED_FLAG | FINCEN_CVC_ADVISORY_2019, FINCEN_SCAM_ALERT_2026, FINCEN_KIOSK_2025 | ACQUIRED_SOURCE_COVERAGE |
| REGULATORY_SUPERVISION | FINCEN_CVC_GUIDANCE_2019, FINCEN_PAXFUL_2025 | ACQUIRED_SOURCE_COVERAGE |
| RISK_BASED_APPROACH | OFAC_VC_GUIDANCE_2021 | ACQUIRED_SOURCE_COVERAGE |
| SANCTIONS | OFAC_VC_GUIDANCE_2021, OFAC_VC_FAQS, OFAC_SDN, OFAC_NON_SDN | ACQUIRED_SOURCE_COVERAGE |
| SANCTIONS_EVASION | FINCEN_CVC_ADVISORY_2019 | ACQUIRED_SOURCE_COVERAGE |
| SCAM_CENTER | FINCEN_SCAM_ALERT_2026, FINCEN_SCAM_TRENDS_2026, DOJ_HUIONE_2026 | ACQUIRED_SOURCE_COVERAGE |
| SUSPICIOUS_ACTIVITY_REPORTING | FINCEN_CVC_ADVISORY_2019, FINCEN_SCAM_ALERT_2026, FINCEN_KIOSK_2025 | ACQUIRED_SOURCE_COVERAGE |
| TRAVEL_RULE | None | ACQUISITION_GAP |
| VASP | FINCEN_CVC_GUIDANCE_2019 | ACQUIRED_SOURCE_COVERAGE |
| VIRTUAL_ASSET | OFAC_VC_GUIDANCE_2021, OFAC_VC_FAQS | ACQUIRED_SOURCE_COVERAGE |

## 18. Corpus quality metrics

| Metric | Value |
| --- | --- |
| candidate_sources | 18 |
| candidate_narrative_documents | 16 |
| acquired_sources | 11 |
| acquired_narrative_documents | 9 |
| canonical_grounding_documents | 0 |
| structured_dynamic_resources | 2 |
| official_primary_percentage_acquired | 100.0 |
| authorities_acquired | {'OFAC': 4, 'FinCEN': 6, 'DOJ': 1} |
| topic_coverage_count | 19 |
| topic_count | 23 |
| documents_with_anchors | 0 |
| anchor_count | 0 |
| sources_with_unresolved_redistribution | 18 |
| quarantined_sources | 3 |
| failed_acquisitions | 4 |
| duplicate_exclusions | 0 |
| acquisition_attempts | 25 |
| pipeline_payload_downloads | 19 |
| connectivity_probe_payload_downloads | 1 |
| sources_reused | 0 |
| llm_calls | 0 |
| embedding_calls | 0 |
| gpu_runs | 0 |
| predictive_model_runs | 0 |
| raw_large_data_rebuilds | 0 |

## 19. Phase 11 compatibility

The compatibility registry fingerprints six Phase 11 schema/governance artifacts. Future context fields are target_unit, alert_tier, reasons and explanation_status. Scores/probabilities are not query text. No query generator or prompt exists; risk, calibration, confidence, alerts, abstention, rank and tier are immutable.

## 20. Research and evidence claims

C12-1 primary provenance PARTIAL; C12-2 real citation anchoring NOT_SUPPORTED; C12-3 structured separation SUPPORTED_IMPLEMENTATION; C12-4 status distinctions SUPPORTED_IMPLEMENTATION; C12-5 complete snapshot reproducibility PARTIAL. H12.1 PARTIAL, H12.2 NOT_SUPPORTED, H12.3/H12.4/H12.6 SUPPORTED_IMPLEMENTATION, H12.5 PARTIAL. No AML detection-performance, retrieval-quality or LLM grounding claims.

## 21. Limitations

- FATF HTTP 403; no mirror substitution.
- Three DOJ HTTP 200 responses are bot-verification HTML, not publication bytes.
- P079/P080/P082/P083 belong to Phase 13; no normalized corpus or real citation anchors produced.
- Authority/currentness metadata does not establish universal legal applicability.
- Case procedural status is as reported at publication, not a current docket adjudication.
- OFAC snapshots cannot answer current sanctions status or approximate matches.
- No detection, retrieval or LLM-grounding evaluation claim.
- Actual verification environment: Python 3.12.14; Python 3.11 not tested. See append-only environment correction.
- No full-text redistribution; per-item rights review remains pending.
- Peak RAM was not measured; null is explicitly gated to source acquisition records.
- Network reacquisition cannot guarantee historical bytes; fail closed on checksum drift.

## 22. Credit and compute efficiency

25 bounded acquisition attempts; 19 payload downloads including rejected payloads; one additional discarded connectivity-probe HTML download. Discovery/verification web requests are separate from local corpus downloads. One small pypdf dependency installation; zero corpus LLM calls, embeddings, GPU runs, predictive experiments or raw-data rebuilds. No local sources existed to reuse. Stable manifest replay is offline. Exact Codex credit consumption is unavailable. The first full pytest exposed a data/knowledge discovery regression; it was fixed and justifies one full-suite rerun. See phase_12_verification.md for exact results.

## 23. Task ledger

P001-P200 remain exactly once. Counts: {'complete': 49, 'PARTIAL': 4, 'planned': 137, 'partial': 10}; total 200. Only P069-P078 change state. Prior MDA-E/MDA-F/Phase 11 work stays unstaged and uncommitted. docs/master_execution_plan.md is generated from YAML. The 11 registered predictive datasets and 13 role records are unchanged; the knowledge folder is explicitly excluded as infrastructure, and source documents never become labels.

## 24. Phase 13 readiness

Not authorized to start in this turn; acquisition gaps must first be resolved through official access. Then use frozen sources, metadata, taxonomy, rights flags and structured manifests for the exact next tasks:

- P079: PDF, HTML and Structured-Document Parsing (planned)
- P080: Document Cleaning and Deduplication (planned)
- P081: AML-Specific Chunking Strategy (planned)
- P082: Page, Section, Jurisdiction and Date Metadata Extraction (planned)
- P083: Knowledge-Corpus Quality Validation (planned)

Normalized manifests and real anchors are absent by the master-plan boundary. Do not start P084+ embeddings/retrieval or generative reporting.

## Repository changes and reproduction

```text
src/cetra_aml/knowledge/{acquisition,provenance}.py
src/cetra_aml/schemas/{phase12,experiment_result}.schema.json
knowledge_registry/phase12_{candidates,sources,snapshot,taxonomy,coverage,case_compatibility}.json
evaluation_registry/phase12_{acquisition_events,experiment_records,corpus_evidence}.json
scripts/{build_phase12_corpus,validate_phase12,report_phase12}.py
tests/test_phase12.py
docs/{phase_12_report,phase_12_verification,knowledge_corpus_contract}.md
```

Also changed: data_registry/dataset_roles.yaml (knowledge infrastructure only), src/cetra_aml/data/local.py (discovery exclusion), .gitignore, pyproject.toml, planning/master_work_breakdown.yaml, generated docs/master_execution_plan.md, research_registry/source_audit.yaml, research_registry/evidence_matrix.yaml, root/compatibility project-status pages and docs/README.md. Exact commands/results and initial/final worktree audit are in phase_12_verification.md.

Clean-clone setup: `py -3.11 -m venv .venv`, then `.\.venv\Scripts\python.exe -m pip install -e ".[dev,knowledge]"`; `.\.venv\Scripts\python.exe scripts/validate_phase12.py` verifies tracked contracts offline. Full historical-suite prerequisites remain in pyproject.toml/Makefile. `--real-local` requires the matching lawfully held ignored source files. On this frozen v1, build_phase12_corpus.py performs verification only; it cannot silently replace missing or updated evidence. A new acquisition snapshot needs new versioned registry paths.

Phase 1 implemented contracts only: no real data integration, training, retrieval index, generated report or dashboard. This historical statement does not negate the later phases already present. Phase 12 adds no predictive integration, training, retrieval, investigation report or dashboard.
