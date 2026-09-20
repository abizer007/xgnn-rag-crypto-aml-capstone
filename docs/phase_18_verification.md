# Phase 18P verification

Final outcomes: 43 Phase18 tests; 67 affected Phase11/15/17 tests; 3 CPU smoke tests. All passed. The scientific-readiness command intentionally exited 1.

FULL_SUITE_NOT_RERUN_PARALLEL_ENGINEERING. No shared/core code materially changed. Commands below use the existing Python 3.12.14 environment; source target remains Python 3.11.

## 1. Exit 0 (expected 0)

```powershell
D:\Capstone\.venv\Scripts\python.exe -m ruff format --check src\cetra_aml\knowledge\report_blinding.py src\cetra_aml\knowledge\report_claims.py src\cetra_aml\knowledge\report_comparison.py src\cetra_aml\knowledge\report_contradiction.py src\cetra_aml\knowledge\report_evaluation_fixtures.py src\cetra_aml\knowledge\report_fixtures.py src\cetra_aml\knowledge\report_metrics.py src\cetra_aml\knowledge\report_regeneration.py src\cetra_aml\knowledge\report_run.py src\cetra_aml\knowledge\report_safety.py src\cetra_aml\knowledge\report_support.py src\cetra_aml\knowledge\report_validation.py tests\test_phase18.py tests\test_phase18_evaluation.py tests\test_phase18_integration.py tests\test_phase18_safety.py scripts/run_phase18.py scripts/validate_phase18.py
```

```text
18 files already formatted
```

## 2. Exit 0 (expected 0)

```powershell
D:\Capstone\.venv\Scripts\python.exe -m ruff check src\cetra_aml\knowledge\report_blinding.py src\cetra_aml\knowledge\report_claims.py src\cetra_aml\knowledge\report_comparison.py src\cetra_aml\knowledge\report_contradiction.py src\cetra_aml\knowledge\report_evaluation_fixtures.py src\cetra_aml\knowledge\report_fixtures.py src\cetra_aml\knowledge\report_metrics.py src\cetra_aml\knowledge\report_regeneration.py src\cetra_aml\knowledge\report_run.py src\cetra_aml\knowledge\report_safety.py src\cetra_aml\knowledge\report_support.py src\cetra_aml\knowledge\report_validation.py tests\test_phase18.py tests\test_phase18_evaluation.py tests\test_phase18_integration.py tests\test_phase18_safety.py scripts/run_phase18.py scripts/validate_phase18.py
```

```text
All checks passed!
```

## 3. Exit 0 (expected 0)

```powershell
D:\Capstone\.venv\Scripts\python.exe -m mypy src\cetra_aml\knowledge\report_blinding.py src\cetra_aml\knowledge\report_claims.py src\cetra_aml\knowledge\report_comparison.py src\cetra_aml\knowledge\report_contradiction.py src\cetra_aml\knowledge\report_evaluation_fixtures.py src\cetra_aml\knowledge\report_fixtures.py src\cetra_aml\knowledge\report_metrics.py src\cetra_aml\knowledge\report_regeneration.py src\cetra_aml\knowledge\report_run.py src\cetra_aml\knowledge\report_safety.py src\cetra_aml\knowledge\report_support.py src\cetra_aml\knowledge\report_validation.py
```

```text
Success: no issues found in 12 source files
```

## 4. Exit 0 (expected 0)

```powershell
D:\Capstone\.venv\Scripts\python.exe -m pytest tests/test_phase18.py tests/test_phase18_safety.py tests/test_phase18_evaluation.py tests/test_phase18_integration.py -q
```

```text
...........................................                              [100%]
43 passed in 2.49s
```

## 5. Exit 0 (expected 0)

```powershell
D:\Capstone\.venv\Scripts\python.exe -m pytest tests/test_phase17.py tests/test_phase15.py tests/test_phase11.py -q
```

```text
...................................................................      [100%]
67 passed in 23.00s
```

## 6. Exit 0 (expected 0)

```powershell
D:\Capstone\.venv\Scripts\python.exe scripts/validate_master_plan.py
```

```text
Master plan valid: P001-P200 exactly once; 24 phases; references and artifacts resolve.
```

## 7. Exit 0 (expected 0)

```powershell
D:\Capstone\.venv\Scripts\python.exe scripts/render_master_plan.py --check
```

```text
Generated master documentation matches the YAML ledger.
```

## 8. Exit 0 (expected 0)

```powershell
D:\Capstone\.venv\Scripts\python.exe scripts/validate_dataset_registry.py
```

```text
Dataset registry valid: all 11 sources, access/licence states, dedicated adapters and cards are explicit; no acquisition is claimed.
```

## 9. Exit 0 (expected 0)

```powershell
D:\Capstone\.venv\Scripts\python.exe scripts/validate_evidence_matrix.py
```

```text
Evidence matrix valid: P1-P26 and S1 present; third-party PDF exclusion policy verified; local source and duplicate hashes verified where files are lawfully present.
```

## 10. Exit 0 (expected 0)

```powershell
D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase15.py
```

```text
{"status": "READY", "queries": 48, "method_runs": 228, "parent_bindings_checked": 22, "orphan_ids": 0, "anchor_failures": 0, "source_checksum_mismatches": 0, "leakage_violations": 0}
```

## 11. Exit 0 (expected 0)

```powershell
D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase17.py
```

```text
{
  "status": "VALID_PARTIAL_PARALLEL_ENGINEERING",
  "artifacts_checked": 15,
  "real_local_reports_verified": 0,
  "phase18": "NOT_READY_FINAL_RETRIEVER_PENDING"
}
```

## 12. Exit 0 (expected 0)

```powershell
D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase18.py
```

```text
{
  "status": "ENGINEERING_READY",
  "decision": "SAFETY-PATH-1",
  "scientific_status": "SCIENTIFIC_EVALUATION_PENDING",
  "real_local": false,
  "real_local_scope": "Fixture replay and parent hashes only; no judgments or real generation",
  "engineering_required": false,
  "policy": "knowledge_registry/phase18_policy_registry.yaml",
  "state": {
    "phase": "PHASE_18P",
    "phase16_status": "PHASE16_HUMAN_JUDGMENTS_REQUIRED",
    "phase17_decision": "GEN-PATH-3",
    "real_reports": 0,
    "status_counts_case_sensitive": {
      "complete": 81,
      "PARTIAL": 4,
      "planned": 95,
      "partial": 20
    },
    "tasks": [
      {
        "id": "P116",
        "title": "Unsupported-Claim Detection",
        "status": "partial"
      },
      {
        "id": "P117",
        "title": "Contradiction Detection",
        "status": "partial"
      },
      {
        "id": "P118",
        "title": "Evidence Sufficiency Classification",
        "status": "partial"
      },
      {
        "id": "P119",
        "title": "Hallucination Guardrails",
        "status": "partial"
      },
      {
        "id": "P120",
        "title": "Legal-Conclusion Prevention Rules",
        "status": "partial"
      },
      {
        "id": "P121",
        "title": "Risk-versus-Proof Language Controls",
        "status": "partial"
      },
      {
        "id": "P122",
        "title": "Report Regeneration After Evidence Changes",
        "status": "partial"
      },
      {
        "id": "P123",
        "title": "Citation Precision and Citation Coverage Evaluation",
        "status": "partial"
      },
      {
        "id": "P124",
        "title": "Unsupported-Claim Rate Evaluation",
        "status": "partial"
      },
      {
        "id": "P125",
        "title": "Blinded Investigation-Report Assessment",
        "status": "partial"
      },
      {
        "id": "P126",
        "title": "GNN-Only, LLM-Only and GNN\u2013RAG Comparison",
        "status": "partial"
      }
    ],
    "policy_fingerprint": "814c4d7d2c73ded0f9e9d348923f9d0f4d7ba11bb88ff9a7e6137f50734bfdca",
    "scientific_status": "SCIENTIFIC_EVALUATION_PENDING"
  }
}
```

## 13. Exit 0 (expected 0)

```powershell
D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase18.py --real-local
```

```text
{
  "status": "ENGINEERING_READY",
  "decision": "SAFETY-PATH-1",
  "scientific_status": "SCIENTIFIC_EVALUATION_PENDING",
  "real_local": true,
  "real_local_scope": "Fixture replay and parent hashes only; no judgments or real generation",
  "engineering_required": false,
  "policy": "knowledge_registry/phase18_policy_registry.yaml",
  "state": {
    "phase": "PHASE_18P",
    "phase16_status": "PHASE16_HUMAN_JUDGMENTS_REQUIRED",
    "phase17_decision": "GEN-PATH-3",
    "real_reports": 0,
    "status_counts_case_sensitive": {
      "complete": 81,
      "PARTIAL": 4,
      "planned": 95,
      "partial": 20
    },
    "tasks": [
      {
        "id": "P116",
        "title": "Unsupported-Claim Detection",
        "status": "partial"
      },
      {
        "id": "P117",
        "title": "Contradiction Detection",
        "status": "partial"
      },
      {
        "id": "P118",
        "title": "Evidence Sufficiency Classification",
        "status": "partial"
      },
      {
        "id": "P119",
        "title": "Hallucination Guardrails",
        "status": "partial"
      },
      {
        "id": "P120",
        "title": "Legal-Conclusion Prevention Rules",
        "status": "partial"
      },
      {
        "id": "P121",
        "title": "Risk-versus-Proof Language Controls",
        "status": "partial"
      },
      {
        "id": "P122",
        "title": "Report Regeneration After Evidence Changes",
        "status": "partial"
      },
      {
        "id": "P123",
        "title": "Citation Precision and Citation Coverage Evaluation",
        "status": "partial"
      },
      {
        "id": "P124",
        "title": "Unsupported-Claim Rate Evaluation",
        "status": "partial"
      },
      {
        "id": "P125",
        "title": "Blinded Investigation-Report Assessment",
        "status": "partial"
      },
      {
        "id": "P126",
        "title": "GNN-Only, LLM-Only and GNN\u2013RAG Comparison",
        "status": "partial"
      }
    ],
    "policy_fingerprint": "814c4d7d2c73ded0f9e9d348923f9d0f4d7ba11bb88ff9a7e6137f50734bfdca",
    "scientific_status": "SCIENTIFIC_EVALUATION_PENDING"
  }
}
```

## 14. Exit 0 (expected 0)

```powershell
D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase18.py --require-engineering-ready
```

```text
{
  "status": "ENGINEERING_READY",
  "decision": "SAFETY-PATH-1",
  "scientific_status": "SCIENTIFIC_EVALUATION_PENDING",
  "real_local": false,
  "real_local_scope": "Fixture replay and parent hashes only; no judgments or real generation",
  "engineering_required": true,
  "policy": "knowledge_registry/phase18_policy_registry.yaml",
  "state": {
    "phase": "PHASE_18P",
    "phase16_status": "PHASE16_HUMAN_JUDGMENTS_REQUIRED",
    "phase17_decision": "GEN-PATH-3",
    "real_reports": 0,
    "status_counts_case_sensitive": {
      "complete": 81,
      "PARTIAL": 4,
      "planned": 95,
      "partial": 20
    },
    "tasks": [
      {
        "id": "P116",
        "title": "Unsupported-Claim Detection",
        "status": "partial"
      },
      {
        "id": "P117",
        "title": "Contradiction Detection",
        "status": "partial"
      },
      {
        "id": "P118",
        "title": "Evidence Sufficiency Classification",
        "status": "partial"
      },
      {
        "id": "P119",
        "title": "Hallucination Guardrails",
        "status": "partial"
      },
      {
        "id": "P120",
        "title": "Legal-Conclusion Prevention Rules",
        "status": "partial"
      },
      {
        "id": "P121",
        "title": "Risk-versus-Proof Language Controls",
        "status": "partial"
      },
      {
        "id": "P122",
        "title": "Report Regeneration After Evidence Changes",
        "status": "partial"
      },
      {
        "id": "P123",
        "title": "Citation Precision and Citation Coverage Evaluation",
        "status": "partial"
      },
      {
        "id": "P124",
        "title": "Unsupported-Claim Rate Evaluation",
        "status": "partial"
      },
      {
        "id": "P125",
        "title": "Blinded Investigation-Report Assessment",
        "status": "partial"
      },
      {
        "id": "P126",
        "title": "GNN-Only, LLM-Only and GNN\u2013RAG Comparison",
        "status": "partial"
      }
    ],
    "policy_fingerprint": "814c4d7d2c73ded0f9e9d348923f9d0f4d7ba11bb88ff9a7e6137f50734bfdca",
    "scientific_status": "SCIENTIFIC_EVALUATION_PENDING"
  }
}
```

## 15. Exit 1 (expected 1)

```powershell
D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase18.py --require-scientific-ready
```

```text
{"status": "FAILED", "reason": "SCIENTIFIC_EVALUATION_PENDING: Phase16 human judgments, selected retriever, successful Phase17 reports, semantic support labels and blinded human assessment required"}
```

## 16. Exit 0 (expected 0)

```powershell
D:\Capstone\.venv\Scripts\python.exe -m pytest tests/test_smoke_graph.py -q
```

```text
...                                                                      [100%]
3 passed in 0.23s
```

## 17. Exit 0 (expected 0)

```powershell
git diff --check
```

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
warning: in the working copy of 'pyproject.toml', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'research_registry/source_audit.yaml', LF will be replaced by CRLF the next time Git touches it
```

## Development failures retained

- Initial run log validation rejected null peak_ram under existing experiment-result conditional schema; corrected to -1 unavailable sentinel.
- Initial root strict mypy found inferred object type in experiment-record dictionary; fixed with explicit dict[str, Any].

## Not run

- full repository pytest (no material shared/core implementation changes)
- legacy Phase13/14 progression validators
- real-local canonical generation or Qwen retry
- real human assessment
- real scientific metric evaluation
- Python 3.11 runtime verification (current .venv Python 3.12.14)
