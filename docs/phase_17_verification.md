# Phase 17 verification

Successful validation does not imply successful real report generation.

## Commands actually run

### .venv/Scripts/python.exe -m ruff format src/cetra_aml/knowledge/grounded_generation.py src/cetra_aml/knowledge/grounded_providers.py

Exit code: 0; elapsed 1.162 seconds.

```text
2 files reformatted
```

### .venv/Scripts/python.exe -m ruff format --check

Exit code: 0; elapsed 0.860 seconds.

```text
327 files already formatted
```

### .venv/Scripts/python.exe -m ruff check

Exit code: 0; elapsed 0.680 seconds.

```text
All checks passed!
```

### .venv/Scripts/python.exe -m mypy src/cetra_aml/knowledge/grounded_context.py src/cetra_aml/knowledge/grounded_generation.py src/cetra_aml/knowledge/grounded_providers.py src/cetra_aml/knowledge/grounded_fixtures.py src/cetra_aml/knowledge/grounded_run.py src/cetra_aml/knowledge/grounded_validation.py

Exit code: 0; elapsed 5.042 seconds.

```text
Success: no issues found in 6 source files
```

### .venv/Scripts/python.exe -m pytest tests/test_phase17.py tests/test_phase11.py tests/test_phase13.py tests/test_phase15.py tests/test_phase15_preflight.py tests/test_schemas.py tests/test_plan_contract.py -q

Exit code: 0; elapsed 30.487 seconds.

```text
........................................................................ [ 61%]
.............................................                            [100%]
117 passed in 26.49s
```

### .venv/Scripts/python.exe scripts/validate_master_plan.py

Exit code: 0; elapsed 0.651 seconds.

```text
Master plan valid: P001-P200 exactly once; 24 phases; references and artifacts resolve.
```

### .venv/Scripts/python.exe scripts/render_master_plan.py --check

Exit code: 0; elapsed 0.682 seconds.

```text
Generated master documentation matches the YAML ledger.
```

### .venv/Scripts/python.exe scripts/validate_dataset_registry.py

Exit code: 0; elapsed 0.260 seconds.

```text
Dataset registry valid: all 11 sources, access/licence states, dedicated adapters and cards are explicit; no acquisition is claimed.
```

### .venv/Scripts/python.exe scripts/validate_evidence_matrix.py

Exit code: 0; elapsed 0.240 seconds.

```text
Evidence matrix valid: P1-P26 and S1 present; third-party PDF exclusion policy verified; local source and duplicate hashes verified where files are lawfully present.
```

### .venv/Scripts/python.exe scripts/validate_phase15.py

Exit code: 0; elapsed 1.192 seconds.

```text
{"status": "READY", "queries": 48, "method_runs": 228, "parent_bindings_checked": 22, "orphan_ids": 0, "anchor_failures": 0, "source_checksum_mismatches": 0, "leakage_violations": 0}
```

### .venv/Scripts/python.exe -m pytest tests/test_smoke_graph.py -q

Exit code: 0; elapsed 1.532 seconds.

```text
...                                                                      [100%]
3 passed in 0.52s
```

### .venv/Scripts/python.exe -m ruff format src/cetra_aml/knowledge/grounded_run.py

Exit code: 0; elapsed 0.542 seconds.

```text
1 file reformatted
```

### .venv/Scripts/python.exe -m ruff format --check

Exit code: 0; elapsed 0.926 seconds.

```text
328 files already formatted
```

### .venv/Scripts/python.exe -m ruff check

Exit code: 0; elapsed 0.430 seconds.

```text
All checks passed!
```

### .venv/Scripts/python.exe -m mypy src/cetra_aml/knowledge/grounded_context.py src/cetra_aml/knowledge/grounded_generation.py src/cetra_aml/knowledge/grounded_providers.py src/cetra_aml/knowledge/grounded_fixtures.py src/cetra_aml/knowledge/grounded_run.py src/cetra_aml/knowledge/grounded_validation.py

Exit code: 0; elapsed 5.516 seconds.

```text
Success: no issues found in 6 source files
```

### .venv/Scripts/python.exe -m pytest tests/test_phase17.py -q

Exit code: 0; elapsed 1.398 seconds.

```text
....................................                                     [100%]
36 passed in 0.68s
```

### .venv/Scripts/python.exe scripts/validate_master_plan.py

Exit code: 0; elapsed 0.640 seconds.

```text
Master plan valid: P001-P200 exactly once; 24 phases; references and artifacts resolve.
```

### .venv/Scripts/python.exe scripts/render_master_plan.py --check

Exit code: 0; elapsed 0.469 seconds.

```text
Generated master documentation matches the YAML ledger.
```

### .venv/Scripts/python.exe scripts/validate_dataset_registry.py

Exit code: 0; elapsed 0.199 seconds.

```text
Dataset registry valid: all 11 sources, access/licence states, dedicated adapters and cards are explicit; no acquisition is claimed.
```

### .venv/Scripts/python.exe scripts/validate_evidence_matrix.py

Exit code: 0; elapsed 0.211 seconds.

```text
Evidence matrix valid: P1-P26 and S1 present; third-party PDF exclusion policy verified; local source and duplicate hashes verified where files are lawfully present.
```

### .venv/Scripts/python.exe scripts/validate_phase15.py

Exit code: 0; elapsed 1.889 seconds.

```text
{"status": "READY", "queries": 48, "method_runs": 228, "parent_bindings_checked": 22, "orphan_ids": 0, "anchor_failures": 0, "source_checksum_mismatches": 0, "leakage_violations": 0}
```

### .venv/Scripts/python.exe scripts/validate_phase17.py

Exit code: 0; elapsed 0.489 seconds.

```text
{
  "status": "VALID_PARTIAL_PARALLEL_ENGINEERING",
  "artifacts_checked": 13,
  "real_local_reports_verified": 0,
  "phase18": "NOT_READY_FINAL_RETRIEVER_PENDING"
}
```

### .venv/Scripts/python.exe scripts/validate_phase17.py --real-local

Exit code: 0; elapsed 1.094 seconds.

```text
{
  "status": "VALID_PARTIAL_PARALLEL_ENGINEERING",
  "artifacts_checked": 13,
  "real_local_reports_verified": 0,
  "phase18": "NOT_READY_FINAL_RETRIEVER_PENDING"
}
```

### git diff --check

Exit code: 0; elapsed 0.138 seconds.

```text
warning: in the working copy of '.gitignore', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'Makefile', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'PROJECT_STATUS.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'README.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'data_registry/dataset_cards/elliptic2.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'docs/PROJECT_STATUS.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'docs/README.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'docs/master_execution_plan.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'evaluation_registry/prediction_tasks/elliptic2_subgraph_v1.yaml', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'planning/master_work_breakdown.yaml', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'pyproject.toml', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'research_registry/source_audit.yaml', LF will be replaced by CRLF the next time Git touches it
```

### git diff --cached --stat

Exit code: 0; elapsed 0.081 seconds.

```text
warning: unable to access 'C:\Users\abize/.config/git/ignore': Permission denied
```

## Development failures and real model commands

- `scripts/run_phase17.py --prepare`: preparation artifacts frozen; initial logger failed its null-RAM schema check. Corrected; original missing timing is not invented.
- `scripts/run_phase17.py --local`: failed before generation because psutil was absent. Preserved activity record.
- `python -m pip install accelerate==1.10.1 --no-deps` and `python -m pip install psutil==7.1.3 --no-deps`: succeeded; `python -m pip check`: no broken requirements.
- One official pinned snapshot_download: completed; twelve file hashes registered; no repeated acquisition.
- `scripts/run_phase17.py --local --run-id phase17-provisional-v1-runtime-ready`: fixture success, six AcceleratorError failures, zero real reports. Orchestration exit 0 records GEN-PATH-3, not generation success.
- `scripts/diagnose_phase17.py`: one unchanged-context diagnostic, CUDA error: out of memory. Diagnostic exit 0 records failure evidence, not generation success.
- CPU-only exact tokenizer context replay: 6 identical hashes, 24 passages mechanically resolved; fixture citation resolved 1.
- Early targeted tests: 26 passed; later affected tests: 98 passed; final combined run: 117 passed; final Phase17-only tests after failure-handling corrections: 36 passed. Counts are separate invocations, not additive coverage.
- Early strict mypy found one Any return; corrected. Early format check found test formatting only; corrected. Ruff auto-fixes were limited to new Phase17 files.

## Not run

FULL_SUITE_NOT_RERUN_PARALLEL_ENGINEERING. No Python 3.11 run. No actual API call. No further real-model run after the one diagnostic. No CPU offload, quantization, semantic evaluation, Phase16 judgments, Phase18 work, or legacy Phase13/14 progression validators.

## Worktree

Existing dirty work retained. All sprint changes unstaged/uncommitted; no reset, clean, restore, stage, commit or push. Git emitted existing global-ignore permission and CRLF conversion warnings; diff whitespace check still exited 0.
