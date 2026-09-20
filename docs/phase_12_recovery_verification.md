# Phase 12R verification

All final checks below succeeded. Full suite run once in final verification: **340 passed, four existing dependency warnings, 79.05 seconds**. Focused development checks: 14 passed (one readiness test excluded before freezing), then 44 passed after freeze. Initial development lint/type errors were corrected before the final successful run.

| Command actually run | Exit | Seconds |
|---|---:|---:|
| `.\.venv\Scripts\python.exe -m ruff format --check src tests scripts` | 0 | 0.382 |
| `.\.venv\Scripts\python.exe -m ruff check src tests scripts` | 0 | 0.359 |
| `.\.venv\Scripts\python.exe -m mypy src` | 0 | 0.982 |
| `.\.venv\Scripts\python.exe -m pytest` | 0 | 86.398 |
| `.\.venv\Scripts\python.exe scripts/validate_master_plan.py` | 0 | 0.704 |
| `.\.venv\Scripts\python.exe scripts/render_master_plan.py --check` | 0 | 0.476 |
| `.\.venv\Scripts\python.exe scripts/validate_dataset_registry.py` | 0 | 0.353 |
| `.\.venv\Scripts\python.exe scripts/validate_evidence_matrix.py` | 0 | 0.34 |
| `.\.venv\Scripts\python.exe scripts/validate_phase11.py` | 0 | 13.625 |
| `.\.venv\Scripts\python.exe scripts/validate_phase12.py` | 0 | 1.403 |
| `.\.venv\Scripts\python.exe scripts/validate_phase12.py --real-local` | 0 | 3.823 |
| `.\.venv\Scripts\python.exe scripts/validate_phase12.py --real-local --require-ready` | 0 | 2.1 |
| `.\.venv\Scripts\python.exe -m pytest tests/test_smoke_graph.py -q` | 0 | 1.78 |
| `git diff --check` | 0 | 0.073 |

Exact final output:

```text
.\.venv\Scripts\python.exe -m ruff format --check src tests scripts
160 files already formatted
```

```text
.\.venv\Scripts\python.exe -m ruff check src tests scripts
All checks passed!
```

```text
.\.venv\Scripts\python.exe -m mypy src
Success: no issues found in 84 source files
```

```text
.\.venv\Scripts\python.exe -m pytest
============================= test session starts =============================
platform win32 -- Python 3.12.14, pytest-9.1.1, pluggy-1.6.0
rootdir: D:\Capstone
configfile: pyproject.toml
testpaths: tests
plugins: cov-7.1.0
collected 340 items

tests\test_data_integration.py ............                              [  3%]
tests\test_data_phase2.py ...............................                [ 12%]
tests\test_mda_b.py .........................                            [ 20%]
tests\test_mda_c.py ............                                         [ 23%]
tests\test_mda_d.py ..........                                           [ 26%]
tests\test_mda_e.py ...............                                      [ 30%]
tests\test_mda_f.py .............                                        [ 34%]
tests\test_multi_dataset_activation_a.py .....                           [ 36%]
tests\test_phase11.py ................                                   [ 40%]
tests\test_phase12.py .........................                          [ 48%]
tests\test_phase12_recovery.py ...................                       [ 53%]
tests\test_phase3.py ........................                            [ 60%]
tests\test_phase4.py ........                                            [ 63%]
tests\test_phase5.py ..................                                  [ 68%]
tests\test_phase6.py ................                                    [ 73%]
tests\test_phase7.py ........................                            [ 80%]
tests\test_phase8.py ..........................................          [ 92%]
tests\test_phase9a.py .......                                            [ 94%]
tests\test_plan_contract.py .......                                      [ 96%]
tests\test_registries_and_hygiene.py ...                                 [ 97%]
tests\test_schemas.py .....                                              [ 99%]
tests\test_smoke_graph.py ...                                            [100%]

============================== warnings summary ===============================
tests/test_mda_e.py::test_feature_only_control_trains_without_topology
  D:\Capstone\.venv\Lib\site-packages\joblib\externals\loky\backend\context.py:131: UserWarning: Could not find the number of physical cores for the following reason:
  [WinError 2] The system cannot find the file specified
  Returning the number of logical cores instead. You can silence this warning by setting LOKY_MAX_CPU_COUNT to the number of cores you want to use.
    warnings.warn(

tests/test_phase6.py::test_temporal_models_forward_backward_sparse_contract[temporal_transformer]
tests/test_phase6.py::test_temporal_models_forward_backward_sparse_contract[wavelet_temporal]
tests/test_phase6.py::test_event_batches_are_causally_isolated
  D:\Capstone\.venv\Lib\site-packages\torch\nn\modules\transformer.py:392: UserWarning: enable_nested_tensor is True, but self.use_nested_tensor is False because encoder_layer.norm_first was True
    warnings.warn(

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
================= 340 passed, 4 warnings in 79.05s (0:01:19) ==================
```

```text
.\.venv\Scripts\python.exe scripts/validate_master_plan.py
Master plan valid: P001-P200 exactly once; 24 phases; references and artifacts resolve.
```

```text
.\.venv\Scripts\python.exe scripts/render_master_plan.py --check
Generated master documentation matches the YAML ledger.
```

```text
.\.venv\Scripts\python.exe scripts/validate_dataset_registry.py
Dataset registry valid: all 11 sources, access/licence states, dedicated adapters and cards are explicit; no acquisition is claimed.
```

```text
.\.venv\Scripts\python.exe scripts/validate_evidence_matrix.py
Evidence matrix valid: P1-P26 and S1 present; third-party PDF exclusion policy verified; local source and duplicate hashes verified where files are lawfully present.
```

```text
.\.venv\Scripts\python.exe scripts/validate_phase11.py
Phase 11 validation PASS (tracked evidence/offline)
```

```text
.\.venv\Scripts\python.exe scripts/validate_phase12.py
Phase 12 validation PASS (tracked contracts/offline); KB-PATH-4, corpus NOT grounding-ready.
Phase 12R PASS: SOURCE_FOUNDATION_READY; 18 sources; v1 preserved; Phase 13 unstarted; grounding not evaluated.
```

```text
.\.venv\Scripts\python.exe scripts/validate_phase12.py --real-local
Phase 12 validation PASS (real-local hashes); KB-PATH-4, corpus NOT grounding-ready.
Phase 12R PASS: SOURCE_FOUNDATION_READY; 18 sources; v1 preserved; Phase 13 unstarted; grounding not evaluated.
```

```text
.\.venv\Scripts\python.exe scripts/validate_phase12.py --real-local --require-ready
Phase 12 validation PASS (real-local hashes); KB-PATH-4, corpus NOT grounding-ready.
Phase 12R PASS: SOURCE_FOUNDATION_READY; 18 sources; v1 preserved; Phase 13 unstarted; grounding not evaluated.
```

```text
.\.venv\Scripts\python.exe -m pytest tests/test_smoke_graph.py -q
...                                                                      [100%]
3 passed in 0.14s
```

```text
git diff --check
warning: in the working copy of '.gitignore', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'Makefile', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'data_registry/dataset_cards/elliptic2.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'docs/master_execution_plan.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'evaluation_registry/prediction_tasks/elliptic2_subgraph_v1.yaml', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'pyproject.toml', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'research_registry/source_audit.yaml', LF will be replaced by CRLF the next time Git touches it
```

The v1 validator intentionally prints its historical KB-PATH-4 state first. The subsequent Phase 12R gate reports current SOURCE_FOUNDATION_READY; this is not a current acquisition failure. Grounding remains unavailable until later parsing/anchors.

Actual runtime: Python 3.12.14. Python 3.11 verification was not run. No real model experiment, Phase 13 parsing, OCR, embeddings, LLM pipeline calls, vector indexing, generated investigation report, CUDA or dashboard checks were run or claimed. The full offline suite includes existing small CPU model fixtures; these are software tests, not new predictive research experiments.

Preservation audit: 130 baseline dirty files; zero missing, zero unexpected changes. The following nine existing files changed intentionally; all other baseline hashes matched:

- `scripts/validate_phase12.py`
- `PROJECT_STATUS.md`
- `README.md`
- `docs/PROJECT_STATUS.md`
- `docs/README.md`
- `docs/master_execution_plan.md`
- `planning/master_work_breakdown.yaml`
- `research_registry/evidence_matrix.yaml`
- `research_registry/source_audit.yaml`

Created Phase 12R files:

- `docs/knowledge_recovery_contract.md`
- `docs/phase_12_recovery_report.md`
- `docs/phase_12_recovery_verification.md`
- `evaluation_registry/phase12_recovery_audit.json`
- `evaluation_registry/phase12_recovery_evidence.json`
- `evaluation_registry/phase12_recovery_experiment_records.json`
- `knowledge_registry/history/phase12_v1_validator.py.txt`
- `knowledge_registry/phase12_v2_coverage.json`
- `knowledge_registry/phase12_v2_snapshot.json`
- `knowledge_registry/phase12_v2_sources.json`
- `scripts/recover_phase12.py`
- `src/cetra_aml/knowledge/recovery.py`
- `src/cetra_aml/schemas/phase12_recovery.schema.json`
- `tests/test_phase12_recovery.py`

Repository tree (relevant additions and authoritative directories):

```text
D:/Capstone/
  src/cetra_aml/knowledge/recovery.py
  src/cetra_aml/schemas/phase12_recovery.schema.json
  scripts/recover_phase12.py
  scripts/validate_phase12.py
  tests/test_phase12_recovery.py
  knowledge_registry/phase12_v2_{sources,snapshot,coverage}.json
  knowledge_registry/history/phase12_v1_validator.py.txt
  evaluation_registry/phase12_recovery_{audit,evidence,experiment_records}.json
  planning/master_work_breakdown.yaml
  research_registry/{source_audit,evidence_matrix}.yaml
  data_registry/  (11 registered datasets, unchanged)
  docs/{knowledge_recovery_contract,phase_12_recovery_report,phase_12_recovery_verification}.md
  data/knowledge/manual_inbox/  (ignored; four original PDFs)
  data/knowledge/phase12-corpus-v1-2026-09-05/  (ignored; preserved)
  data/knowledge/phase12-corpus-v2-2026-09-06/  (ignored; manual copies and API envelopes)
```

Registry dataset names: Elliptic, Elliptic++, Elliptic2, Ethereum fraud, AMLSim, AMLworld, IBM AML synthetic, PaySim, IEEE-CIS, YelpChi, Amazon fraud graph. Registration is not an assertion of acquisition. Existing dataset access, labels and split protocols are unchanged.

Additional commands actually run included bounded native PDF identity probes, four official DOJ API requests (receipts preserved), `ruff check --fix` and `ruff format` on changed Python files, `render_master_plan.py`, focused pytest, `git status`, `git diff --stat`, `git check-ignore`, and checksum preservation comparisons. See recovery audit for per-request provenance. No stage/commit/push/reset/clean operation was performed.

Git emitted local CRLF-conversion notices and a global-ignore permission warning on status inspection. `git diff --check` nevertheless returned zero. Raw knowledge files were confirmed ignored.

Reproduction commands and the complete 18-part source/ledger/readiness handoff are in [the recovery report](phase_12_recovery_report.md). Historical source issues remain in `research_registry/source_audit.yaml`.
