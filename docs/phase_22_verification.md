# Phase22 verification and worktree handoff

All checks below were actually executed. Nonzero exits are preserved.

| # | Command | Exit | Seconds |
|---:|---|---:|---:|
| 1 | `.\.venv\Scripts\python.exe -m ruff format --check src tests scripts` | 0 | 0.615 |
| 2 | `.\.venv\Scripts\python.exe -m ruff check src tests scripts` | 0 | 0.408 |
| 3 | `.\.venv\Scripts\python.exe -m mypy src` | 0 | 6.276 |
| 4 | `.\.venv\Scripts\python.exe -m pytest tests/test_phase22.py -q` | 0 | 5.389 |
| 5 | `.\.venv\Scripts\python.exe -m pytest tests/test_phase5.py tests/test_phase6.py tests/test_phase7.py tests/test_phase8.py tests/test_phase11.py tests/test_phase21.py tests/test_smoke_graph.py -q` | 0 | 13.940 |
| 6 | `.\.venv\Scripts\python.exe scripts/validate_master_plan.py` | 0 | 0.735 |
| 7 | `.\.venv\Scripts\python.exe scripts/render_master_plan.py --check` | 0 | 0.550 |
| 8 | `.\.venv\Scripts\python.exe scripts/validate_dataset_registry.py` | 0 | 0.191 |
| 9 | `.\.venv\Scripts\python.exe scripts/validate_evidence_matrix.py` | 0 | 0.215 |
| 10 | `.\.venv\Scripts\python.exe -c from cetra_aml.data.real_pipeline import validate_amlsim_splits; from pathlib import Path; print(validate_amlsim_splits(Path.cwd()))` | 1 | 0.382 |
| 11 | `.\.venv\Scripts\python.exe scripts/validate_phase21.py` | 1 | 4.123 |
| 12 | `.\.venv\Scripts\python.exe -c from cetra_aml.data.real_pipeline import validate_amlsim_splits; print(validate_amlsim_splits())` | 0 | 0.698 |
| 13 | `.\.venv\Scripts\python.exe -m ruff format --check src tests scripts` | 0 | 0.422 |
| 14 | `.\.venv\Scripts\python.exe -m ruff check src tests scripts` | 0 | 0.521 |
| 15 | `.\.venv\Scripts\python.exe -m mypy src` | 0 | 2.407 |
| 16 | `.\.venv\Scripts\python.exe -m pytest -q` | 1 | 86.198 |
| 17 | `.\.venv\Scripts\python.exe scripts/run_phase22.py --report` | 1 | 16.884 |
| 18 | `.\.venv\Scripts\python.exe scripts/render_master_plan.py` | 0 | 0.479 |
| 19 | `.\.venv\Scripts\python.exe -m ruff format --check src tests scripts` | 0 | 0.448 |
| 20 | `.\.venv\Scripts\python.exe -m ruff check src tests scripts` | 0 | 0.436 |
| 21 | `.\.venv\Scripts\python.exe -m mypy src` | 0 | 75.474 |
| 22 | `.\.venv\Scripts\python.exe -m pytest tests/test_phase12.py tests/test_registries_and_hygiene.py tests/test_phase22.py -q` | 0 | 6.393 |
| 23 | `.\.venv\Scripts\python.exe scripts/validate_master_plan.py` | 0 | 0.501 |
| 24 | `.\.venv\Scripts\python.exe scripts/render_master_plan.py --check` | 0 | 0.411 |
| 25 | `.\.venv\Scripts\python.exe scripts/validate_dataset_registry.py` | 0 | 0.134 |
| 26 | `.\.venv\Scripts\python.exe scripts/validate_evidence_matrix.py` | 0 | 0.189 |
| 27 | `.\.venv\Scripts\python.exe scripts/validate_phase21.py` | 1 | 2.857 |
| 28 | `.\.venv\Scripts\python.exe scripts/validate_phase22.py` | 0 | 2.149 |
| 29 | `.\.venv\Scripts\python.exe scripts/validate_phase22.py --real-local` | 0 | 14.036 |
| 30 | `.\.venv\Scripts\python.exe scripts/validate_phase22.py --require-core-ablation-ready` | 1 | 2.163 |
| 31 | `.\.venv\Scripts\python.exe scripts/validate_phase22.py --require-statistical-ready` | 1 | 2.179 |
| 32 | `.\.venv\Scripts\python.exe scripts/validate_phase22.py --require-scientific-ready` | 1 | 2.181 |
| 33 | `.\.venv\Scripts\python.exe tmp/phase22/check_phase21_historical.py` | 1 | 20.779 |
| 34 | `.\.venv\Scripts\python.exe scripts/run_phase22.py --report` | 0 | 30.264 |
| 35 | `.\.venv\Scripts\python.exe scripts/render_master_plan.py --check` | 0 | 0.475 |
| 36 | `.\.venv\Scripts\python.exe -m ruff format --check src tests scripts` | 0 | 1.392 |
| 37 | `.\.venv\Scripts\python.exe -m ruff check src tests scripts` | 0 | 0.367 |
| 38 | `.\.venv\Scripts\python.exe -m mypy src` | 0 | 58.559 |
| 39 | `.\.venv\Scripts\python.exe -m pytest tests/test_phase12.py tests/test_registries_and_hygiene.py tests/test_phase22.py -q` | 0 | 30.542 |
| 40 | `.\.venv\Scripts\python.exe -m pytest -q` | 0 | 85.135 |
| 41 | `git diff --check` | 0 | 0.069 |
| 42 | `git status --short` | 0 | 0.158 |
| 43 | `git log -1 --oneline` | 0 | 0.083 |
| 44 | `.\.venv\Scripts\python.exe scripts/validate_phase22.py --require-scientific-ready` | 1 | 14.718 |
| 45 | `git diff --check` | 0 | 0.060 |
| 46 | `git status --short` | 0 | 0.057 |
| 47 | `git log -1 --oneline` | 0 | 0.043 |

## Interpretation and disclosed failures

- 60 new CUDA model fits, 10 exact historical seed42 fit reuses, 4 new contrastive pretraining stages; zero failed experiment cells and zero OOM. Training command: .\.venv\Scripts\python.exe scripts/run_phase22.py --train --resume; exit 0. Per-cell experiment-schema receipts are authoritative.
- Early preflight failed because Phase15 has no phase15_evidence.json; fixed before protocol freeze and before canonical execution.
- Initial Phase22 tests: 21 passed. Early related Phase5-8/11/21/CPU tests: 137 passed. Later targeted receipt includes the historical checksum regression test.
- Initial full suite: 2 failed, 661 passed, 3 skipped. Failures: pre-existing mutable Phase12 input checksums and missing narrow aggregate-CSV exception. Both repaired; original failures remain in checks.
- A targeted intermediate Phase12 rerun found the second pre-existing changed input src/cetra_aml/data/local.py: 1 failed, 49 passed. Exact historical bytes for both changed inputs were recovered and verified without rewriting original evidence.
- One full-suite invocation was interrupted before producing a receipt when the task continued; no outcome is claimed for it. The final completed invocation is the authoritative complete-suite result.
- One report rerun encountered Windows file replacement WinError 5 on an unchanged ledger. Reporting now skips no-op ledger writes; the successful rerun receipt is retained.
- Phase21 original validator first failed its historical ledger guard. After the aggregate-CSV hygiene test extension, it fails the frozen implementation checksum on that intentionally changed test. Its exact original bytes are archived against the unchanged Phase21 hash. A separate diagnostic resolving only that historical test reaches the same unchanged ledger guard. Neither check is reported as a pass.
- Phase22 core-ready, statistical-ready and scientific-ready nonzero exits reflect real component coverage, unavailable dependence groups, and upstream human/provider evidence gaps. They are not passing gates.
- CuBLAS warnings preclude bitwise CUDA reproducibility claims. No architecture or hyperparameter was changed to rescue an outcome. Three Plotly-dependent UI tests may skip in the scientific environment; no package install was performed.
- No staging, commit, push, reset, clean, restore, model/data download, human-label access, provider invocation, or Phase23 execution occurred.

## Changed and created files

Exact path list: `evaluation_registry/phase22_file_manifest.json`.

Additional compatibility changes beyond the Phase22 modules: exact-content checking for four public aggregate CSVs; byte-preserved historical Phase12 input snapshots and validator mappings; original Phase21 hygiene snapshot for diagnostic lineage only. Current user-owned dataset-role and local-loader changes are preserved.

The final report has the readiness matrix, per-task outcomes, all eleven registered datasets, unresolved source issues, limitations, P001-P200 counts and reproduction commands. Phase1 itself implements no real data integration, training, retrieval index, generated report or dashboard.

## Runtime and reproduction

Use the existing `.venv` scientific environment. No dependencies were installed in this task. To reproduce from a clone, first restore the equivalent Python/environment and the exact lawfully held private inputs/checkpoints identified by `phase22_protocol.yaml`; a clone alone cannot supply them. Default fixture tests remain offline and CPU-compatible.

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_phase22.py -q
.\.venv\Scripts\python.exe scripts/validate_phase22.py
.\.venv\Scripts\python.exe scripts/run_phase22.py --train --resume
.\.venv\Scripts\python.exe scripts/run_phase22.py --p179
.\.venv\Scripts\python.exe scripts/run_phase22.py --p185
.\.venv\Scripts\python.exe scripts/run_phase22.py --report
.\.venv\Scripts\python.exe scripts/render_master_plan.py
.\.venv\Scripts\python.exe scripts/validate_phase22.py --real-local
```
