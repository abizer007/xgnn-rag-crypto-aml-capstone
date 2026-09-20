# Phase16 Stage A verification

Final targeted checks below were executed. The Phase16 require-ready invocation is expected to fail at the human gate; it is not a scientific-artifact failure. No full repository suite, Phase11 validation, CPU smoke invocation or Python3.11 run was performed for Stage A. Phase15/16 offline tests run on CPU. Historical Phase13/14 validators were not rerun: their three expected P094+ progression failures are preserved in docs/phase_15_verification.md as LEGACY_PROGRESSION_GUARD_EXPECTED_FAILURE.

Earlier checks: initial 20 Phase16 fixtures passed; then 41 Phase15/16 tests passed. Initial Ruff found 9 issues (8 auto-fixed; one broad exception assertion fixed explicitly). Initial mypy found two type issues, subsequently corrected. Initial preparation completed 144 secondary run records and froze the package but its activity recorder failed: null peak_vram rejected by experiment schema. The logger was fixed and cached replay passed; original component runtime/GPU statistics remain in phase16_secondary_retrieval.json. Initial full-process runtime/RAM are UNAVAILABLE, not invented.

Prework git status, git status --short, git diff --stat and git diff --check ran; existing dirty work was preserved. Git warned that the global ignore file was inaccessible. No reset/clean/restore/stage/commit/push ran. Some exploratory Python reads failed on default Windows encoding, JSON-vs-YAML format, or the ledger field name; corrected reads used UTF-8, YAML and canonical_title. These were inspection errors, not artifact changes.

## D:\Capstone\.venv\Scripts\python.exe -m ruff format --check src\cetra_aml\knowledge\human_protocol.py src\cetra_aml\knowledge\human_retrieval.py src\cetra_aml\knowledge\human_metrics.py src\cetra_aml\knowledge\human_annotation.py src\cetra_aml\knowledge\human_evaluation.py src\cetra_aml\knowledge\human_validation.py src\cetra_aml\knowledge\human_reporting.py scripts\annotate_phase16.py scripts\run_phase16_evaluation.py scripts\validate_phase16.py tests/test_phase16.py

Exit 0

```text
11 files already formatted

```

## D:\Capstone\.venv\Scripts\python.exe -m ruff check src\cetra_aml\knowledge\human_protocol.py src\cetra_aml\knowledge\human_retrieval.py src\cetra_aml\knowledge\human_metrics.py src\cetra_aml\knowledge\human_annotation.py src\cetra_aml\knowledge\human_evaluation.py src\cetra_aml\knowledge\human_validation.py src\cetra_aml\knowledge\human_reporting.py scripts\annotate_phase16.py scripts\run_phase16_evaluation.py scripts\validate_phase16.py tests/test_phase16.py

Exit 0

```text
All checks passed!

```

## D:\Capstone\.venv\Scripts\python.exe -m mypy src\cetra_aml\knowledge\human_protocol.py src\cetra_aml\knowledge\human_retrieval.py src\cetra_aml\knowledge\human_metrics.py src\cetra_aml\knowledge\human_annotation.py src\cetra_aml\knowledge\human_evaluation.py src\cetra_aml\knowledge\human_validation.py src\cetra_aml\knowledge\human_reporting.py

Exit 0

```text
Success: no issues found in 7 source files

```

## D:\Capstone\.venv\Scripts\python.exe -m pytest tests/test_phase16.py tests/test_phase15.py tests/test_phase15_preflight.py -q

Exit 0

```text
............................................                             [100%]
44 passed in 2.10s

```

## D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase15.py

Exit 0

```text
{"status": "READY", "queries": 48, "method_runs": 228, "parent_bindings_checked": 22, "orphan_ids": 0, "anchor_failures": 0, "source_checksum_mismatches": 0, "leakage_violations": 0}

```

## D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase15.py --real-local --require-ready

Exit 0

```text
{"status": "READY", "queries": 48, "method_runs": 228, "parent_bindings_checked": 25, "orphan_ids": 0, "anchor_failures": 0, "source_checksum_mismatches": 0, "leakage_violations": 0}

```

## D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase16.py

Exit 0

```text
{
  "status": "PHASE16_HUMAN_JUDGMENTS_REQUIRED",
  "stage": "ANNOTATION_REQUIRED",
  "protocol_fingerprint": "7155775ed2c9cf1e2debfc0a6ccd6427e342535ee9eba893428147daa540ecab",
  "counts": {
    "PRIMARY": 734,
    "DEPTH_AUDIT": 150,
    "SENSITIVITY": 362,
    "CORPUS_VERSION": 119
  },
  "total_items": 1365,
  "annotations_observed": "NOT_INSPECTED_OFFLINE",
  "P103_P108": {
    "P103": "planned",
    "P104": "planned",
    "P105": "planned",
    "P106": "planned",
    "P107": "planned",
    "P108": "planned"
  },
  "legacy": "LEGACY_PROGRESSION_GUARD_EXPECTED_FAILURE; historical Phase13/14 semantics preserved"
}

```

## D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase16.py --real-local

Exit 0

```text
{
  "status": "PHASE16_HUMAN_JUDGMENTS_REQUIRED",
  "stage": "ANNOTATION_REQUIRED",
  "protocol_fingerprint": "7155775ed2c9cf1e2debfc0a6ccd6427e342535ee9eba893428147daa540ecab",
  "counts": {
    "PRIMARY": 734,
    "DEPTH_AUDIT": 150,
    "SENSITIVITY": 362,
    "CORPUS_VERSION": 119
  },
  "total_items": 1365,
  "annotations_observed": {
    "ANN_A": 0,
    "ANN_B": 0
  },
  "P103_P108": {
    "P103": "planned",
    "P104": "planned",
    "P105": "planned",
    "P106": "planned",
    "P107": "planned",
    "P108": "planned"
  },
  "legacy": "LEGACY_PROGRESSION_GUARD_EXPECTED_FAILURE; historical Phase13/14 semantics preserved"
}

```

## D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase16.py --real-local --require-ready

Exit 1 (expected human gate)

```text
Traceback (most recent call last):
  File "D:\Capstone\scripts\validate_phase16.py", line 15, in <module>
    validate(
  File "D:\Capstone\src\cetra_aml\knowledge\human_validation.py", line 132, in validate
    validate_annotations(root)
  File "D:\Capstone\src\cetra_aml\knowledge\human_annotation.py", line 128, in validate_annotations
    rows = {a: raw_records(a, items, protocol, root, complete=True) for a in ("ANN_A", "ANN_B")}
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Capstone\src\cetra_aml\knowledge\human_annotation.py", line 75, in raw_records
    require(not complete, GATE)
  File "D:\Capstone\src\cetra_aml\knowledge\provenance.py", line 32, in require
    raise ValueError(message)
ValueError: PHASE16_HUMAN_JUDGMENTS_REQUIRED

```

## D:\Capstone\.venv\Scripts\python.exe scripts/validate_master_plan.py

Exit 0

```text
Master plan valid: P001-P200 exactly once; 24 phases; references and artifacts resolve.

```

## D:\Capstone\.venv\Scripts\python.exe scripts/render_master_plan.py --check

Exit 0

```text
Generated master documentation matches the YAML ledger.

```

## D:\Capstone\.venv\Scripts\python.exe scripts/validate_dataset_registry.py

Exit 0

```text
Dataset registry valid: all 11 sources, access/licence states, dedicated adapters and cards are explicit; no acquisition is claimed.

```

## D:\Capstone\.venv\Scripts\python.exe scripts/validate_evidence_matrix.py

Exit 0

```text
Evidence matrix valid: P1-P26 and S1 present; third-party PDF exclusion policy verified; local source and duplicate hashes verified where files are lawfully present.

```

## git diff --check

Exit 0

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

## git diff --cached --stat

Exit 0

```text
warning: unable to access 'C:\Users\abize/.config/git/ignore': Permission denied

```

