# Phase 12 verification and worktree audit

Final handoff assembled 2026-09-06T05:11:33.084733+00:00. Source snapshot remains 2026-09-05.

## Final results

**All final commands below exited 0. Full suite: 321 passed, 4 warnings.**

Environment: existing `.venv` is Python 3.12.14, not the requested Python 3.11. pypdf 6.10.0 was installed. Python 3.11 reproduction has not been tested. An append-only environment correction supersedes the erroneous runtime string in the immutable acquisition events; neither event bytes nor snapshot hashes were changed.

| Exact command | Exit | Seconds | Result |
| --- | --- | --- | --- |
| `.\.venv\Scripts\python.exe -m ruff format --check src tests scripts` | 0 | 0.37 | 157 files already formatted |
| `.\.venv\Scripts\python.exe -m ruff check src tests scripts` | 0 | 0.487 | All checks passed! |
| `.\.venv\Scripts\python.exe -m mypy src` | 0 | 14.993 | Success: no issues found in 83 source files |
| `.\.venv\Scripts\python.exe -m pytest` | 0 | 77.8 | 321 passed, 4 warnings in 72.95s (0:01:12) |
| `.\.venv\Scripts\python.exe scripts/validate_master_plan.py` | 0 | 0.543 | Master plan valid: P001-P200 exactly once; 24 phases; references and artifacts resolve. |
| `.\.venv\Scripts\python.exe scripts/render_master_plan.py --check` | 0 | 0.513 | Generated master documentation matches the YAML ledger. |
| `.\.venv\Scripts\python.exe scripts/validate_dataset_registry.py` | 0 | 0.169 | Dataset registry valid: all 11 sources, access/licence states, dedicated adapters and cards are explicit; no acquisition is claimed. |
| `.\.venv\Scripts\python.exe scripts/validate_evidence_matrix.py` | 0 | 0.183 | Evidence matrix valid: P1-P26 and S1 present; third-party PDF exclusion policy verified; local source and duplicate hashes verified where files are lawfully present. |
| `.\.venv\Scripts\python.exe scripts/validate_phase11.py` | 0 | 2.724 | Phase 11 validation PASS (tracked evidence/offline) |
| `.\.venv\Scripts\python.exe scripts/validate_phase12.py` | 0 | 0.917 | Phase 12 validation PASS (tracked contracts/offline); KB-PATH-4, corpus NOT grounding-ready. |
| `.\.venv\Scripts\python.exe scripts/validate_phase12.py --real-local` | 0 | 1.797 | Phase 12 validation PASS (real-local hashes); KB-PATH-4, corpus NOT grounding-ready. |
| `.\.venv\Scripts\python.exe -m pytest tests/test_smoke_graph.py -q` | 0 | 0.55 | 3 passed in 0.11s |
| `git diff --check` | 0 | 0.109 | No whitespace errors; Git emitted existing permission/line-ending warnings. |

## Full-suite execution count and regression

Exactly two full pytest executions. The first ran once as requested, returning 319 passed / 1 failed / 4 warnings (78.26 seconds reported by pytest). The genuine regression was `tests/test_phase3.py::test_dataset_roles_cover_every_local_folder_and_nested_care_benchmarks`: the new knowledge directory was treated as an unregistered predictive dataset.

The fix adds `knowledge` to infrastructure folder exclusion in `src/cetra_aml/data/local.py`, updates `data_registry/dataset_roles.yaml`, and adds a regression test proving knowledge files never enter predictive discovery or inventory. The 11 dataset identities and 13 role records are unchanged. The permitted regression rerun returned 321 passed / 4 warnings in 72.95 seconds.

Warnings: one joblib physical-core detection fallback and three existing PyTorch transformer nested-tensor warnings. Phase 12 acquisition itself invokes no model, GPU, embedding or LLM; repository tests exercise their existing tiny model fixtures.

## Targeted development checks actually run

- `python -m pip install pypdf==6.10.0`: success in the existing venv (a pip version-check warning was emitted).
- `python scripts/build_phase12_corpus.py --acquire`: curated initial acquisition; bounded follow-up attempts resolved two PDF identity-probe issues and OFAC transport delegation; source failures were retained.
- `python scripts/build_phase12_corpus.py --freeze`: froze the partial source manifest and snapshot successfully.
- Changed-file Ruff formatting and lint: initial compact-code lint errors were corrected; final changed-file checks passed.
- `python -m mypy src/cetra_aml/knowledge`: initially missing jsonschema stubs; fixed using the same explicit import-untyped annotation as existing governance code. Final result: success, three files.
- `python -m pytest tests/test_phase12.py -q`: 24 passed initially; repeated after cache/schema hardening, 24 passed.
- `python -m pytest tests/test_phase12.py tests/test_phase3.py::test_dataset_roles_cover_every_local_folder_and_nested_care_benchmarks -q`: 26 passed after the discovery regression fix (25 Phase 12 tests plus the affected Phase 3 test).
- `python scripts/validate_phase12.py --real-local`: passed during development and both final verification batches.
- `python scripts/report_phase12.py`: regenerated derived report/evidence; no network or parsing.
- `python scripts/render_master_plan.py`: regenerated all 200 tasks; final --check passed.
- Readiness rejection is covered by a unit test: --require-ready fails intentionally while acquisition/anchor gates remain unmet.

All shorthand `python` commands above used `.\.venv\Scripts\python.exe`. The exact final command forms are in the table. No model experiments, calibration reruns, MDA-E/MDA-F runs, dataset rebuilds, OCR, indexing, embeddings, retrieval or investigation-report generation were performed.

One temporary documentation updater hit a Windows default-encoding read error; it was resumed with explicit UTF-8. No existing academic evidence records were rewritten.

## Initial and final worktree safety

Initial audits: `git status --branch --short`, `git status --short`, `git diff --stat`, and `git diff --check`. Existing MDA-E/MDA-F/Phase 11 work was already dirty and untracked. The initial diff check passed.

Final audits: `git status --short`, `git status --porcelain=v1`, `git diff --stat`, `git diff --cached --name-only`, and `git diff --check`. Nothing is staged; no reset, clean, commit or push was performed. `git check-ignore` confirmed the local knowledge raw files are ignored.

Baseline content-hash comparison found 6 intentional edits to already-dirty status/ledger/audit documents and zero unexpected changes to pre-existing work. Frozen Phase 11 schema/governance hashes pass independently.

Git warned about an inaccessible user-level ignore file and LF/CRLF conversion. One intermediate diff also emitted non-monotonic temporary pack-index warnings; later status and diff checks succeeded. No Git object/index repair was attempted.

## Major changes

Created:

- `src/cetra_aml/knowledge/acquisition.py` and `provenance.py`: bounded official acquisition, redirect allowlisting, cache/hash integrity, source validation and future anchor contracts.
- `src/cetra_aml/schemas/phase12.schema.json`: strict source, structured-resource, snapshot, taxonomy, compatibility, coverage, evidence, correction and future normalized/anchor definitions.
- `knowledge_registry/phase12_candidates.json`, `phase12_sources.json`, `phase12_snapshot.json`, `phase12_taxonomy.json`, `phase12_coverage.json`, `phase12_case_compatibility.json`.
- `evaluation_registry/phase12_acquisition_events.json`, `phase12_experiment_records.json`, `phase12_corpus_evidence.json`, `phase12_environment_correction.json`.
- `scripts/build_phase12_corpus.py`, `validate_phase12.py`, `report_phase12.py`; `tests/test_phase12.py`.
- `docs/knowledge_corpus_contract.md`, `phase_12_report.md`, `phase_12_verification.md`.

Changed:

- `.gitignore` and `pyproject.toml`: ignored local corpus and pinned optional PDF dependency.
- `src/cetra_aml/schemas/experiment_result.schema.json`: narrowly gated nullable unmeasured RAM for source-only activity; predictive records cannot use that exception.
- `src/cetra_aml/data/local.py`, `data_registry/dataset_roles.yaml`: source corpus excluded from predictive dataset discovery/inventory.
- `planning/master_work_breakdown.yaml` and generated `docs/master_execution_plan.md`: only P069-P078 statuses/artifacts updated.
- `research_registry/source_audit.yaml` and `evidence_matrix.yaml`: scope/source/runtime conflicts and separate operational registry pointer.
- `PROJECT_STATUS.md`, `docs/PROJECT_STATUS.md`, `docs/README.md`: current partial Phase 12 handoff.

## Registered datasets and unresolved issues

Dataset IDs remain: elliptic, elliptic_plus_plus, amlsim, ibm_aml_synthetic, elliptic2, ethereum_fraud, amlworld, ieee_cis, paysim, yelpchi, amazon_fraud_graph. These are registered contracts, not a claim that all are fully integrated. No dataset labels or splits changed.

New source issues SRC-PHASE12-001 through SRC-PHASE12-006 cover the Phase 13 parsing boundary; FATF/DOJ acquisition failures; currentness/version discrepancies; redistribution/official transport; unavailable peak RAM; and the corrected Python runtime. Earlier source issues remain unchanged.

## Reproduction and checks not run

For metadata-only verification in a clean clone:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev,knowledge]"
.\.venv\Scripts\python.exe scripts/validate_phase12.py
```

Python 3.11 is the requested target, but only the existing 3.12.14 environment was actually tested. Full-suite prerequisites are documented in Makefile/pyproject.toml; do not infer they were reinstalled. For local checksum verification, supply the matching lawful ignored source files and run the --real-local command in the table. Live OFAC updates or missing original bytes may prevent exact restoration; a new snapshot must not overwrite v1.

Not run: Python 3.11 checks; full local Phase 11 replay (tracked validator passed); retrieval/grounding evaluation; full document normalization, OCR or real anchor production; training, calibration or predictive experiment reruns; Git commit/push.

Phase 1 remains contracts-only: no real data integration, training, retrieval index, generated report or dashboard was implemented in that phase. Phase 12 provides a partial acquisition foundation only.
