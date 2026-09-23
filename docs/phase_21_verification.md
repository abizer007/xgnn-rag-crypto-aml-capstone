# Phase 21 verification

## Outcome

The original full suite returned **638 passed, 2 failed, 3 skipped**. Both failing tests were corrected with narrow compatibility changes and passing targeted reruns. A second full suite was not run. The scientific environment remains unchanged.

- Generated Phase19 investigation packages are now explicitly classified as infrastructure, not an unregistered dataset.
- The hygiene check excludes the existing `.venv-dashboard` runtime, while retaining project data restrictions.
- Phase3 checks source URLs in README or its explicitly linked dataset catalog; an unlinked catalog or missing source still fails.
- Phase20 default validation retains its historical whole-ledger boundary and rejects later Phase21 progression (`OUT_OF_SCOPE_LEDGER_MUTATION`). No Phase20 evidence was rewritten to make it pass.
- Full Phase21 scientific readiness is deliberately rejected. Predictive/statistical readiness and full scientific readiness are separate.
- Three dashboard tests were skipped because plotly is not installed in the scientific `.venv`. No installation was attempted.

## Exact command receipts

The JSON record preserves complete stdout/stderr and timings, including original failures and subsequent passes. The table follows execution order.

| # | Command | Exit | Interpretation |
|---|---|---:|---|
| 1 | `D:\Capstone\.venv\Scripts\python.exe -m ruff format --check src tests scripts` | 0 | passed |
| 2 | `D:\Capstone\.venv\Scripts\python.exe -m ruff check src tests scripts` | 0 | passed |
| 3 | `D:\Capstone\.venv\Scripts\python.exe -m mypy src` | 0 | passed |
| 4 | `D:\Capstone\.venv\Scripts\python.exe -m pytest -q` | 1 | failed; see retained output and follow-up receipts |
| 5 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_master_plan.py` | 0 | passed |
| 6 | `D:\Capstone\.venv\Scripts\python.exe scripts/render_master_plan.py --check` | 0 | passed |
| 7 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_dataset_registry.py` | 0 | passed |
| 8 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_evidence_matrix.py` | 0 | passed |
| 9 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase3.py` | 1 | failed; see retained output and follow-up receipts |
| 10 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase5.py` | 0 | passed |
| 11 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase6.py` | 0 | passed |
| 12 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_multi_dataset_activation_b.py` | 0 | passed |
| 13 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_multi_dataset_activation_d.py` | 0 | passed |
| 14 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase11.py` | 0 | passed |
| 15 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase15.py` | 0 | passed |
| 16 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase19.py` | 0 | passed |
| 17 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase20.py` | 1 | failed; see retained output and follow-up receipts |
| 18 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase21.py` | 0 | passed |
| 19 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase21.py --real-local --require-predictive-ready --require-statistical-ready` | 0 | passed |
| 20 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase21.py --require-scientific-ready` | 1 | expected scientific-readiness rejection |
| 21 | `D:\Capstone\.venv\Scripts\python.exe -m pytest tests/test_smoke_graph.py -q` | 0 | passed |
| 22 | `git diff --check` | 0 | passed |
| 23 | `D:\Capstone\.venv\Scripts\python.exe -m ruff format --check src tests scripts` | 0 | passed |
| 24 | `D:\Capstone\.venv\Scripts\python.exe -m ruff check src tests scripts` | 0 | passed |
| 25 | `D:\Capstone\.venv\Scripts\python.exe -m mypy src` | 0 | passed |
| 26 | `D:\Capstone\.venv\Scripts\python.exe -m pytest tests/test_phase3.py tests/test_registries_and_hygiene.py tests/test_phase21.py -q` | 0 | passed |
| 27 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase3.py` | 1 | failed; see retained output and follow-up receipts |
| 28 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_dataset_registry.py` | 0 | passed |
| 29 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_master_plan.py` | 0 | passed |
| 30 | `D:\Capstone\.venv\Scripts\python.exe scripts/render_master_plan.py --check` | 0 | passed |
| 31 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_evidence_matrix.py` | 0 | passed |
| 32 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase21.py --real-local --require-predictive-ready --require-statistical-ready` | 0 | passed |
| 33 | `git diff --check` | 0 | passed |
| 34 | `D:\Capstone\.venv\Scripts\python.exe -m ruff format --check src tests scripts` | 0 | passed |
| 35 | `D:\Capstone\.venv\Scripts\python.exe -m ruff check src tests scripts` | 0 | passed |
| 36 | `D:\Capstone\.venv\Scripts\python.exe -m mypy src` | 0 | passed |
| 37 | `D:\Capstone\.venv\Scripts\python.exe -m pytest tests/test_phase3.py tests/test_registries_and_hygiene.py tests/test_phase21.py -q` | 0 | passed |
| 38 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase3.py` | 0 | passed |
| 39 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_dataset_registry.py` | 0 | passed |
| 40 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_master_plan.py` | 0 | passed |
| 41 | `D:\Capstone\.venv\Scripts\python.exe scripts/render_master_plan.py --check` | 0 | passed |
| 42 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_evidence_matrix.py` | 0 | passed |
| 43 | `D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase21.py --real-local --require-predictive-ready --require-statistical-ready` | 0 | passed |
| 44 | `git diff --check` | 0 | passed |

## Final scoped checks

```text
D:\Capstone\.venv\Scripts\python.exe -m ruff format --check src tests scripts
Exit: 0
268 files already formatted

```

```text
D:\Capstone\.venv\Scripts\python.exe -m ruff check src tests scripts
Exit: 0
All checks passed!

```

```text
D:\Capstone\.venv\Scripts\python.exe -m mypy src
Exit: 0
Success: no issues found in 153 source files

```

```text
D:\Capstone\.venv\Scripts\python.exe -m pytest tests/test_phase3.py tests/test_registries_and_hygiene.py tests/test_phase21.py -q
Exit: 0
...............................................                          [100%]
47 passed in 36.37s

```

```text
D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase3.py
Exit: 0
Phase 3 validation passed: 13 roles, 60 raw inventory records, 4 immutable splits, 12 features, 12 artifacts and motif library valid; real AMLSim validation=executed.

```

```text
D:\Capstone\.venv\Scripts\python.exe scripts/validate_dataset_registry.py
Exit: 0
Dataset registry valid: all 11 sources, access/licence states, dedicated adapters and cards are explicit; no acquisition is claimed.

```

```text
D:\Capstone\.venv\Scripts\python.exe scripts/validate_master_plan.py
Exit: 0
Master plan valid: P001-P200 exactly once; 24 phases; references and artifacts resolve.

```

```text
D:\Capstone\.venv\Scripts\python.exe scripts/render_master_plan.py --check
Exit: 0
Generated master documentation matches the YAML ledger.

```

```text
D:\Capstone\.venv\Scripts\python.exe scripts/validate_evidence_matrix.py
Exit: 0
Evidence matrix valid: P1-P26 and S1 present; third-party PDF exclusion policy verified; local source and duplicate hashes verified where files are lawfully present.

```

```text
D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase21.py --real-local --require-predictive-ready --require-statistical-ready
Exit: 0
{"status": "PASS", "real_local": true, "prediction_sets": 46, "five_seed_studies": 7, "comparisons": 5, "scientific_ready": false}

```

```text
git diff --check
Exit: 0


```

## Commands not run

No second full repository pytest; no Phase16 human-label validator; no Phase22 work; no new downloads or environment installation. Training and statistical execution receipts are separately retained in `phase21_runs/`, `phase21_seed_runs/`, and `phase21_statistics_runs/`.

## Worktree

Earlier Phase21 progress is in externally created commit `e56f40a`. This agent did not create that commit. Follow-up changes remain unstaged and uncommitted.
