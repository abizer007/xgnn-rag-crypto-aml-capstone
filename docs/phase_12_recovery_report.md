# Phase 12R recovery handoff

1. **Recovery status:** SOURCE_FOUNDATION_READY. All seven formerly unavailable identities recovered. No Phase 13 execution.

2. **Manual FATF files:** four files validated from native title/version and citing reference; exact earlier browser download time UNKNOWN.

| Source / filename | Pages | SHA-256 | Identity |
|---|---:|---|---|
| FATF_UPDATE_2026 / 7th-targeted-update-on-implementation-fatf-standards-vas-vasps-2026.pdf.coredownload (1).pdf | 34 | `fbe6ed7c80df0c80c4c40b3a3a68ebab0e1f18160065603d36af4a251b049587` | PASSED |
| FATF_REC_2026 / fatf-recommendations-2012.pdf | 151 | `3c2553430fdff2c181c1e4c590373c1ad36c5adba36eda50c82a2bbb219f5919` | PASSED |
| FATF_DEFI_2026 / targeted-report-decentralised-finance-2026.pdf.coredownload.pdf | 49 | `d3f22954e130c8ead813d2755a6590d35bb4130c8ebecebe85742f44fb0d992e` | PASSED |
| FATF_VASP_2021 / Updated-Guidance-VA-VASP.pdf.coredownload.inline.pdf | 111 | `85240528438654b9adb9d0272675afdd3d4b16962ba0298a7569a4097197371c` | PASSED |

3. **Duplicates:** zero. The update filename contains `(1)` but no second identical file was discovered. Originals retained.

4. **FATF completeness:** REC updated June 2026; VASP October 2021 (historical with REC companion); UPDATE July 2026; DEFI July 2026. All four acquired.

5. **DOJ recovery:** official News API. Full title, UTC date, canonical article URL and UUID must match; full bodies remain in ignored hashed JSON envelopes.

| Source | Date | UUID | Procedure |
|---|---|---|---|
| DOJ_AUDIA6_2026 | 2026-06-11 | `39d0fe1d-8be2-4a1a-83c1-8501c4f9b51b` | CHARGED |
| DOJ_SCAM_FORFEITURE_2026 | 2026-07-21 | `b0214ad3-df1f-4beb-8496-da814fcb628c` | CIVIL_FORFEITURE_ALLEGED |
| DOJ_FORCE_2015 | 2015-10-19 | `f2474d88-eb48-4a7b-8920-73dd0b20a2cb` | SENTENCED |

AudiA6 exact-title query returned zero; one bounded query returned two records. Only the exact matching UUID is admitted. The unrelated record is transport content, not a source. Old bot payloads remain quarantined with explicit replacement links in the recovery audit.

6. **v1 preservation:** `phase12-corpus-v1-2026-09-05`; fingerprint `817b31d6847ba371de6411e3642b3ab92c955530f258e357d1d9d67e984ab0f2` unchanged. Original manifests, snapshot, evidence, reports and quarantined bytes retained. Historical validator bytes archived for original evidence-hash checks.

7. **v2 snapshot:** `phase12-corpus-v2-2026-09-06`; fingerprint `6ef2e7f66749a308e67398997daab579039021df8539c106923c6b181eb6cec1`. Supersedes v1 for `MANUAL_OFFICIAL_FATF_RECOVERY_AND_DOJ_API_RECOVERY`.

8. **Inventory:** 18 acquired = 16 narrative + 2 structured. Eleven reused by unchanged path/hash, four manual recoveries, three API recoveries. Active blocked/quarantined = 0/0; historical quarantine = 3.

| Source | Acquisition method | Raw path |
|---|---|---|
| FATF_REC_2026 | MANUAL_OFFICIAL_BROWSER_DOWNLOAD | `data/knowledge/phase12-corpus-v2-2026-09-06/FATF_REC_2026.raw` |
| FATF_VASP_2021 | MANUAL_OFFICIAL_BROWSER_DOWNLOAD | `data/knowledge/phase12-corpus-v2-2026-09-06/FATF_VASP_2021.raw` |
| FATF_UPDATE_2026 | MANUAL_OFFICIAL_BROWSER_DOWNLOAD | `data/knowledge/phase12-corpus-v2-2026-09-06/FATF_UPDATE_2026.raw` |
| FATF_DEFI_2026 | MANUAL_OFFICIAL_BROWSER_DOWNLOAD | `data/knowledge/phase12-corpus-v2-2026-09-06/FATF_DEFI_2026.raw` |
| OFAC_VC_GUIDANCE_2021 | REUSE_V1_BY_CHECKSUM | `data/knowledge/phase12-corpus-v1-2026-09-05/OFAC_VC_GUIDANCE_2021.raw` |
| OFAC_VC_FAQS | REUSE_V1_BY_CHECKSUM | `data/knowledge/phase12-corpus-v1-2026-09-05/OFAC_VC_FAQS.raw` |
| FINCEN_CVC_GUIDANCE_2019 | REUSE_V1_BY_CHECKSUM | `data/knowledge/phase12-corpus-v1-2026-09-05/FINCEN_CVC_GUIDANCE_2019.raw` |
| FINCEN_CVC_ADVISORY_2019 | REUSE_V1_BY_CHECKSUM | `data/knowledge/phase12-corpus-v1-2026-09-05/FINCEN_CVC_ADVISORY_2019.raw` |
| FINCEN_SCAM_ALERT_2026 | REUSE_V1_BY_CHECKSUM | `data/knowledge/phase12-corpus-v1-2026-09-05/FINCEN_SCAM_ALERT_2026.raw` |
| FINCEN_KIOSK_2025 | REUSE_V1_BY_CHECKSUM | `data/knowledge/phase12-corpus-v1-2026-09-05/FINCEN_KIOSK_2025.raw` |
| FINCEN_SCAM_TRENDS_2026 | REUSE_V1_BY_CHECKSUM | `data/knowledge/phase12-corpus-v1-2026-09-05/FINCEN_SCAM_TRENDS_2026.raw` |
| FINCEN_PAXFUL_2025 | REUSE_V1_BY_CHECKSUM | `data/knowledge/phase12-corpus-v1-2026-09-05/FINCEN_PAXFUL_2025.raw` |
| DOJ_HUIONE_2026 | REUSE_V1_BY_CHECKSUM | `data/knowledge/phase12-corpus-v1-2026-09-05/DOJ_HUIONE_2026.raw` |
| DOJ_AUDIA6_2026 | OFFICIAL_DOJ_NEWS_API | `data/knowledge/phase12-corpus-v2-2026-09-06/api/DOJ_AUDIA6_2026-bounded-query.json` |
| DOJ_SCAM_FORFEITURE_2026 | OFFICIAL_DOJ_NEWS_API | `data/knowledge/phase12-corpus-v2-2026-09-06/api/DOJ_SCAM_FORFEITURE_2026.json` |
| DOJ_FORCE_2015 | OFFICIAL_DOJ_NEWS_API | `data/knowledge/phase12-corpus-v2-2026-09-06/api/DOJ_FORCE_2015.json` |
| OFAC_SDN | REUSE_V1_BY_CHECKSUM | `data/knowledge/phase12-corpus-v1-2026-09-05/OFAC_SDN.raw` |
| OFAC_NON_SDN | REUSE_V1_BY_CHECKSUM | `data/knowledge/phase12-corpus-v1-2026-09-05/OFAC_NON_SDN.raw` |

9. **P070–P078 reassessment:**

- P069: complete — Predeclared primary-only source selection and bounded 18-source inventory retained.
- P070: complete — All four required FATF versions verified from native cover and citing reference; historical 2021 companion preserved.
- P071: complete — OFAC guidance, FAQs and two dated structured lists reused with unchanged checksums.
- P072: complete — Six FinCEN official sources reused with unchanged identity and provenance.
- P073: complete — Four DOJ records acquired: one reused, three exact official API identities recovered; procedural status retained.
- P074: complete — Controlled 23-topic taxonomy retained; coverage recomputed from accepted source content and bounded FATF probes.
- P075: complete — Official threat-pattern evidence retained, including FinCEN trend analysis; no model-derived source selection.
- P076: complete — Historical Force/Silk Road sentencing record recovered by exact title, date, URL and UUID.
- P077: complete — Local research processing and provenance reviewed separately from unresolved redistribution; both Git permissions false.
- P078: complete — Immutable v2 membership and checksums frozen with supersession link; v1 evidence and quarantine preserved.

10. **Coverage:** v1 19/23 → v2 23/23 controlled topics, source-content coverage only. FATF tags retained only when observed within the bounded eight-page probe; Recommendations no longer asserts Travel Rule coverage from an uninspected page. Other accepted sources cover that topic. No retrieval-quality claim.

11. **Licensing/provenance:** local processing PERMITTED_LOCAL_RESEARCH_ONLY; all raw/normalized Git flags false. FATF all-rights-reserved imprints conflict with current web CC BY 4.0 terms; conflict retained, redistribution not resolved. Scoped private research processing does not imply permission to publish copies. Third-party content requires item-level review. [Official FATF terms](https://www.fatf-gafi.org/en/pages/terms-conditions.html); [official DOJ API documentation](https://www.justice.gov/developer/api-documentation/api_v1).

12. **Remaining blockers:** none for source-foundation parsing handoff. Redistribution, item-level third-party permissions, unknown exact publication/effective dates and historical guidance context remain explicit limitations. Existing academic bibliography/DOI conflicts and P066 deferral are unchanged. Dynamic OFAC data are snapshot-specific; no present-day sanctions screening claim.

13. **Phase 13 readiness:** ready to begin deterministic parsing when separately requested. Normalized documents = 0; real anchors = 0; grounding/retrieval not evaluated. P079–P083 remain planned.

14. **Path:** KB-RECOVERY-PATH-1, SOURCE_FOUNDATION_READY.

15. **P001–P200 ledger:** {'complete': 58, 'PARTIAL': 4, 'planned': 137, 'partial': 1}.

complete: P001, P002, P003, P004, P005, P006, P007, P008, P011, P012, P015, P016, P017, P018, P019, P020, P021, P022, P023, P024, P025, P026, P027, P028, P029, P030, P031, P032, P033, P034, P035, P036, P037, P038, P039, P040, P041, P042, P046, P050, P060, P061, P062, P063, P064, P065, P067, P068, P069, P070, P071, P072, P073, P074, P075, P076, P077, P078.

partial: P066.

planned: P043, P044, P045, P047, P048, P049, P051, P052, P053, P054, P055, P056, P057, P058, P059, P079, P080, P081, P082, P083, P084, P085, P086, P087, P088, P089, P090, P091, P092, P093, P094, P095, P096, P097, P098, P099, P100, P101, P102, P103, P104, P105, P106, P107, P108, P109, P110, P111, P112, P113, P114, P115, P116, P117, P118, P119, P120, P121, P122, P123, P124, P125, P126, P127, P128, P129, P130, P131, P132, P133, P134, P135, P136, P137, P138, P139, P140, P141, P142, P143, P144, P145, P146, P147, P148, P149, P150, P151, P152, P153, P154, P155, P156, P157, P158, P159, P160, P161, P162, P163, P164, P165, P166, P167, P168, P169, P170, P171, P172, P173, P174, P175, P176, P177, P178, P179, P180, P181, P182, P183, P184, P185, P186, P187, P188, P189, P190, P191, P192, P193, P194, P195, P196, P197, P198, P199, P200.

16. **Efficiency:** four DOJ API requests total, no FATF downloads, no valid-v1 redownloads. One failed exact query retained; no automatic broad crawl. All later runs use local cache. Pipeline LLM calls = 0, embeddings = 0, GPU = 0, predictive models = 0. These counts concern the research pipeline, not the coding assistant conversation. No credit-usage figure is measured. RAM peak not measured; recorded null with explicit scope. Five acquisition activity records cover four API attempts and one aggregate four-PDF inspection; reuse is captured per source in the registry. Receipt timestamps mark request start; end times derive from measured elapsed time. Actual runtime Python 3.12.14, not 3.11; Python 3.11 checks not run.

17. **Verification:** see [Phase 12R verification](phase_12_recovery_verification.md) for exact commands, exit codes and results.

18. **Authoritative paths:**

- `knowledge_registry/phase12_v2_sources.json`, `phase12_v2_snapshot.json`, `phase12_v2_coverage.json`
- `evaluation_registry/phase12_recovery_evidence.json`, `phase12_recovery_audit.json`, `phase12_recovery_experiment_records.json`
- `docs/knowledge_recovery_contract.md`, this handoff, and recovery verification
- `src/cetra_aml/knowledge/recovery.py`, `schemas/phase12_recovery.schema.json`
- `scripts/recover_phase12.py`, `scripts/validate_phase12.py`, `tests/test_phase12_recovery.py`

Repository tree and changed files are recorded in the verification artifact. No staging, commit, reset, clean or push performed. Prior dirty MDA-E/MDA-F/Phase 11 work is preserved.

Registered datasets are unchanged by recovery; see `data_registry/dataset_roles.yaml` and `data_registry/datasets.yaml`. Knowledge files remain excluded from dataset discovery. Phase 1 itself implements no real data integration, training, retrieval index, generated investigation report or dashboard; later phase evidence is distinct.

Clean-clone reproduction (install the project extras required by existing earlier-phase tests):

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -e ".[dev,knowledge,phase4,phase5,phase6,phase7,phase8,explainability]"
.venv/Scripts/python.exe scripts/validate_phase12.py --require-ready
.venv/Scripts/python.exe -m pytest
```

Tracked/offline validation does not require ignored raw sources. To reproduce local-byte checks, lawfully restore the exact manifest paths/hashes (including original inbox files and API attempts), then run `python scripts/validate_phase12.py --real-local --require-ready`. `python scripts/recover_phase12.py` validates the existing frozen snapshot without network. Local source bytes are intentionally absent from a clean clone.
