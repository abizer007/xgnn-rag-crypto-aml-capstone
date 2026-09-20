# Phase 13 verification

Commands below were actually executed once in this final verification pass. Full pytest executions: 1. All commands run offline from D:/Capstone with the existing virtual environment.

Development checks: initial Phase 13 fixture run 21 passed / 1 failed (blank PDF Contents handling); corrected targeted run 22 passed; expanded runs 32 passed and then 34 passed. Phase 12/12R targeted tests: 44 passed. Changed-module mypy and Ruff checks passed after fixes. One real parse build and one cached replay succeeded with identical fingerprints. No network, acquisition or predictive model workflow was executed.

## .venv/Scripts/python.exe -m ruff format --check src tests scripts

Exit: 0; elapsed: 0.406 seconds.

```text
167 files already formatted
```

## .venv/Scripts/python.exe -m ruff check src tests scripts

Exit: 0; elapsed: 0.356 seconds.

```text
All checks passed!
```

## .venv/Scripts/python.exe -m mypy src

Exit: 0; elapsed: 12.412 seconds.

```text
Success: no issues found in 87 source files
```

## .venv/Scripts/python.exe -m pytest

Exit: 0; elapsed: 70.587 seconds.

```text
============================= test session starts =============================
platform win32 -- Python 3.12.14, pytest-9.1.1, pluggy-1.6.0
rootdir: D:\Capstone
configfile: pyproject.toml
testpaths: tests
plugins: cov-7.1.0
collected 374 items

tests\test_data_integration.py ............                              [  3%]
tests\test_data_phase2.py ...............................                [ 11%]
tests\test_mda_b.py .........................                            [ 18%]
tests\test_mda_c.py ............                                         [ 21%]
tests\test_mda_d.py ..........                                           [ 24%]
tests\test_mda_e.py ...............                                      [ 28%]
tests\test_mda_f.py .............                                        [ 31%]
tests\test_multi_dataset_activation_a.py .....                           [ 32%]
tests\test_phase11.py ................                                   [ 37%]
tests\test_phase12.py .........................                          [ 43%]
tests\test_phase12_recovery.py ...................                       [ 48%]
tests\test_phase13.py ..................................                 [ 58%]
tests\test_phase3.py ........................                            [ 64%]
tests\test_phase4.py ........                                            [ 66%]
tests\test_phase5.py ..................                                  [ 71%]
tests\test_phase6.py ................                                    [ 75%]
tests\test_phase7.py ........................                            [ 82%]
tests\test_phase8.py ..........................................          [ 93%]
tests\test_phase9a.py .......                                            [ 95%]
tests\test_plan_contract.py .......                                      [ 97%]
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
================= 374 passed, 4 warnings in 67.42s (0:01:07) ==================
```

## .venv/Scripts/python.exe scripts/validate_master_plan.py

Exit: 0; elapsed: 0.497 seconds.

```text
Master plan valid: P001-P200 exactly once; 24 phases; references and artifacts resolve.
```

## .venv/Scripts/python.exe scripts/render_master_plan.py --check

Exit: 0; elapsed: 0.392 seconds.

```text
Generated master documentation matches the YAML ledger.
```

## .venv/Scripts/python.exe scripts/validate_dataset_registry.py

Exit: 0; elapsed: 0.116 seconds.

```text
Dataset registry valid: all 11 sources, access/licence states, dedicated adapters and cards are explicit; no acquisition is claimed.
```

## .venv/Scripts/python.exe scripts/validate_evidence_matrix.py

Exit: 0; elapsed: 0.171 seconds.

```text
Evidence matrix valid: P1-P26 and S1 present; third-party PDF exclusion policy verified; local source and duplicate hashes verified where files are lawfully present.
```

## .venv/Scripts/python.exe scripts/validate_phase11.py

Exit: 0; elapsed: 2.217 seconds.

```text
Phase 11 validation PASS (tracked evidence/offline)
```

## .venv/Scripts/python.exe scripts/validate_phase12.py --require-ready

Exit: 0; elapsed: 1.208 seconds.

```text
Phase 12 validation PASS (tracked contracts/offline); KB-PATH-4, corpus NOT grounding-ready.
Phase 12R PASS: SOURCE_FOUNDATION_READY; 18 sources; v1 preserved; Phase 13 unstarted; grounding not evaluated.
```

## .venv/Scripts/python.exe scripts/validate_phase13.py

Exit: 0; elapsed: 1.097 seconds.

```text
{
  "status": "PASS",
  "mode": "tracked-offline",
  "corpus_path": "CORPUS-PATH-2",
  "quality_status": "READY_WITH_LIMITED_STRUCTURE",
  "quality": {
    "narrative_sources_expected": 16,
    "narrative_sources_parsed": 16,
    "structured_sources_expected": 2,
    "structured_sources_parsed": 2,
    "source_parse_success_rate": 1.0,
    "pages_processed": 457,
    "native_text_pages": 454,
    "empty_pages": 3,
    "ocr_pages": 0,
    "raw_blocks": 3682,
    "normalized_blocks": 3682,
    "chunks": 603,
    "anchors": 3682,
    "mean_chunk_words": 302.60033167495857,
    "median_chunk_words": 396,
    "p5_chunk_words": 9,
    "p95_chunk_words": 552,
    "min_chunk_words": 2,
    "max_chunk_words": 824,
    "hard_max_violations": 0,
    "oversize_atomic_blocks": 0,
    "orphan_chunks": 0,
    "orphan_anchors": 0,
    "duplicate_chunk_ids": 0,
    "duplicate_anchor_ids": 0,
    "raw_duplicate_documents": [],
    "exact_duplicate_normalized_documents": [],
    "exact_duplicate_chunks": [
      [
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00003:1ce2061d2860f201",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00013:1ce2061d2860f201"
      ],
      [
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00005:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00007:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00017:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00019:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00033:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00042:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00049:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00051:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00058:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00068:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00071:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00078:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00111:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00124:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00126:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00128:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00143:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00146:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00148:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00150:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00152:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00154:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00156:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00158:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00170:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00180:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00186:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00198:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00222:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00224:dcfc321897489b6a"
      ]
    ],
    "chunks_missing_source_checksum": 0,
    "chunks_missing_authority": 0,
    "chunks_missing_jurisdiction": 0,
    "doj_chunks_missing_procedural_status": 0,
    "pdf_chunks_missing_page": 0,
    "structured_records_missing_timestamp": 0,
    "chunk_anchor_coverage_percent": 100.0,
    "pdf_page_coverage_percent": 100.0,
    "section_coverage_percent": 85.24046434494196,
    "publication_date_coverage_percent": 60.69651741293532,
    "normalized_block_coverage": 1.0,
    "total_overlap_words": 0
  }
}
```

## .venv/Scripts/python.exe scripts/validate_phase13.py --real-local --require-ready

Exit: 0; elapsed: 5.838 seconds.

```text
{
  "status": "PASS",
  "mode": "real-local",
  "corpus_path": "CORPUS-PATH-2",
  "quality_status": "READY_WITH_LIMITED_STRUCTURE",
  "quality": {
    "narrative_sources_expected": 16,
    "narrative_sources_parsed": 16,
    "structured_sources_expected": 2,
    "structured_sources_parsed": 2,
    "source_parse_success_rate": 1.0,
    "pages_processed": 457,
    "native_text_pages": 454,
    "empty_pages": 3,
    "ocr_pages": 0,
    "raw_blocks": 3682,
    "normalized_blocks": 3682,
    "chunks": 603,
    "anchors": 3682,
    "mean_chunk_words": 302.60033167495857,
    "median_chunk_words": 396,
    "p5_chunk_words": 9,
    "p95_chunk_words": 552,
    "min_chunk_words": 2,
    "max_chunk_words": 824,
    "hard_max_violations": 0,
    "oversize_atomic_blocks": 0,
    "orphan_chunks": 0,
    "orphan_anchors": 0,
    "duplicate_chunk_ids": 0,
    "duplicate_anchor_ids": 0,
    "raw_duplicate_documents": [],
    "exact_duplicate_normalized_documents": [],
    "exact_duplicate_chunks": [
      [
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00003:1ce2061d2860f201",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00013:1ce2061d2860f201"
      ],
      [
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00005:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00007:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00017:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00019:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00033:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00042:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00049:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00051:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00058:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00068:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00071:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00078:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00111:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00124:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00126:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00128:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00143:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00146:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00148:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00150:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00152:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00154:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00156:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00158:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00170:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00180:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00186:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00198:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00222:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00224:dcfc321897489b6a"
      ]
    ],
    "chunks_missing_source_checksum": 0,
    "chunks_missing_authority": 0,
    "chunks_missing_jurisdiction": 0,
    "doj_chunks_missing_procedural_status": 0,
    "pdf_chunks_missing_page": 0,
    "structured_records_missing_timestamp": 0,
    "chunk_anchor_coverage_percent": 100.0,
    "pdf_page_coverage_percent": 100.0,
    "section_coverage_percent": 85.24046434494196,
    "publication_date_coverage_percent": 60.69651741293532,
    "normalized_block_coverage": 1.0,
    "total_overlap_words": 0
  }
}
```

## .venv/Scripts/python.exe -m pytest tests/test_smoke_graph.py -q

Exit: 0; elapsed: 0.460 seconds.

```text
...                                                                      [100%]
3 passed in 0.10s
```

## git status

Exit: 0; elapsed: 0.243 seconds.

```text
warning: unable to access 'C:\Users\abize/.config/git/ignore': Permission denied
warning: unable to access 'C:\Users\abize/.config/git/ignore': Permission denied
On branch main
Your branch is up to date with 'origin/main'.

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   .gitignore
	modified:   Makefile
	modified:   PROJECT_STATUS.md
	modified:   README.md
	modified:   data_registry/dataset_cards/elliptic2.md
	modified:   data_registry/dataset_roles.yaml
	modified:   docs/PROJECT_STATUS.md
	modified:   docs/README.md
	modified:   docs/master_execution_plan.md
	modified:   evaluation_registry/prediction_tasks/elliptic2_subgraph_v1.yaml
	modified:   planning/master_work_breakdown.yaml
	modified:   pyproject.toml
	modified:   research_registry/evidence_matrix.yaml
	modified:   research_registry/source_audit.yaml
	modified:   scripts/validate_phase9a.py
	modified:   src/cetra_aml/data/local.py
	modified:   src/cetra_aml/models/subgraph.py
	modified:   src/cetra_aml/schemas/experiment_result.schema.json

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	configs/models/mda_e/
	configs/models/mda_f/
	docs/knowledge_corpus_contract.md
	docs/knowledge_preparation_contract.md
	docs/knowledge_recovery_contract.md
	docs/mda_e_compute_optimization.md
	docs/mda_e_elliptic2_contract.md
	docs/mda_e_graph_utility_protocol.md
	docs/mda_e_report.md
	docs/mda_f_feature_provenance_audit.md
	docs/mda_f_report.md
	docs/mda_f_topology_free_semantics.md
	docs/mda_f_verification.md
	docs/phase_11_report.md
	docs/phase_11_verification.md
	docs/phase_12_recovery_report.md
	docs/phase_12_recovery_verification.md
	docs/phase_12_report.md
	docs/phase_12_verification.md
	docs/phase_13_report.md
	docs/phase_13_verification.md
	docs/risk_governance_contract.md
	docs/topology_free_elliptic2_contract.md
	evaluation_registry/ethereum_validation_prediction_recovery.yaml
	evaluation_registry/mda_e_artifact_registry.yaml
	evaluation_registry/mda_e_component_incidence_manifest.json
	evaluation_registry/mda_e_compute_completion.json
	evaluation_registry/mda_e_context_manifest.json
	evaluation_registry/mda_e_development_progress.yaml
	evaluation_registry/mda_e_elliptic2_feature_registry.yaml
	evaluation_registry/mda_e_evidence.json
	evaluation_registry/mda_e_fast_path_parity.json
	evaluation_registry/mda_e_firewall.yaml
	evaluation_registry/mda_e_graph_utility.json
	evaluation_registry/mda_e_hypotheses.yaml
	evaluation_registry/mda_e_index_manifest.json
	evaluation_registry/mda_e_packed_cache_manifest.json
	evaluation_registry/mda_e_performance_profile.json
	evaluation_registry/mda_e_preprocessing.json
	evaluation_registry/mda_f_compute_audit.json
	evaluation_registry/mda_f_cross_dataset_evidence.yaml
	evaluation_registry/mda_f_edge_isolation.json
	evaluation_registry/mda_f_evidence.json
	evaluation_registry/mda_f_experiment_records.json
	evaluation_registry/mda_f_f0_canonical_result.json
	evaluation_registry/mda_f_f1_canonical_result.json
	evaluation_registry/mda_f_feature_provenance.yaml
	evaluation_registry/mda_f_frozen_configs.yaml
	evaluation_registry/mda_f_hypotheses.yaml
	evaluation_registry/mda_f_predictive_concentration.json
	evaluation_registry/mda_f_representation_audit.json
	evaluation_registry/mda_f_test_exposure_audit.yaml
	evaluation_registry/mda_f_test_firewall.yaml
	evaluation_registry/phase11_abstention.json
	evaluation_registry/phase11_alert_capacity.json
	evaluation_registry/phase11_artifact_audit.yaml
	evaluation_registry/phase11_calibration_firewall.yaml
	evaluation_registry/phase11_calibration_results.json
	evaluation_registry/phase11_escalation_contract.yaml
	evaluation_registry/phase11_evidence.json
	evaluation_registry/phase11_experiment_records.json
	evaluation_registry/phase11_governance_policies.yaml
	evaluation_registry/phase11_hypotheses.yaml
	evaluation_registry/phase11_model_eligibility.yaml
	evaluation_registry/phase11_protocol.yaml
	evaluation_registry/phase11_reliability.json
	evaluation_registry/phase11_validation_diagnostics.json
	evaluation_registry/phase11_verification.json
	evaluation_registry/phase12_acquisition_events.json
	evaluation_registry/phase12_corpus_evidence.json
	evaluation_registry/phase12_environment_correction.json
	evaluation_registry/phase12_experiment_records.json
	evaluation_registry/phase12_recovery_audit.json
	evaluation_registry/phase12_recovery_evidence.json
	evaluation_registry/phase12_recovery_experiment_records.json
	evaluation_registry/phase13_evidence.json
	evaluation_registry/phase13_hypotheses.yaml
	evaluation_registry/phase13_runs/
	evaluation_registry/research_claims_mda_e.yaml
	evaluation_registry/research_claims_mda_f.yaml
	evaluation_registry/research_claims_phase11.yaml
	evaluation_registry/research_claims_phase13.yaml
	knowledge_registry/
	scripts/audit_mda_e_sources.py
	scripts/build_mda_e_component_incidence.py
	scripts/build_phase12_corpus.py
	scripts/build_phase13_corpus.py
	scripts/complete_mda_e.py
	scripts/execute_mda_e.py
	scripts/export_gephi_presentation.py
	scripts/finalize_mda_e.py
	scripts/finalize_mda_e_blocked.py
	scripts/profile_mda_e.py
	scripts/recover_phase12.py
	scripts/register_mda_f_experiments.py
	scripts/report_mda_f.py
	scripts/report_phase12.py
	scripts/report_phase13.py
	scripts/resume_mda_e_index.py
	scripts/run_mda_e.py
	scripts/run_mda_f.py
	scripts/validate_gephi_exports.py
	scripts/validate_mda_e.py
	scripts/validate_mda_f.py
	scripts/validate_phase11.py
	scripts/validate_phase12.py
	scripts/validate_phase13.py
	src/cetra_aml/data/mda_e.py
	src/cetra_aml/data/mda_e_packed.py
	src/cetra_aml/evaluation/mda_e.py
	src/cetra_aml/evaluation/mda_f.py
	src/cetra_aml/governance.py
	src/cetra_aml/governance_reporting.py
	src/cetra_aml/knowledge/acquisition.py
	src/cetra_aml/knowledge/corpus_quality.py
	src/cetra_aml/knowledge/parsing.py
	src/cetra_aml/knowledge/preparation.py
	src/cetra_aml/knowledge/provenance.py
	src/cetra_aml/knowledge/recovery.py
	src/cetra_aml/schemas/mda_e_evidence.schema.json
	src/cetra_aml/schemas/mda_f_evidence.schema.json
	src/cetra_aml/schemas/phase11_case.schema.json
	src/cetra_aml/schemas/phase11_evidence.schema.json
	src/cetra_aml/schemas/phase12.schema.json
	src/cetra_aml/schemas/phase12_recovery.schema.json
	src/cetra_aml/schemas/phase13.schema.json
	tests/test_mda_e.py
	tests/test_mda_f.py
	tests/test_phase11.py
	tests/test_phase12.py
	tests/test_phase12_recovery.py
	tests/test_phase13.py

no changes added to commit (use "git add" and/or "git commit -a")
```

## git status --short

Exit: 0; elapsed: 0.050 seconds.

```text
warning: unable to access 'C:\Users\abize/.config/git/ignore': Permission denied
warning: unable to access 'C:\Users\abize/.config/git/ignore': Permission denied
 M .gitignore
 M Makefile
 M PROJECT_STATUS.md
 M README.md
 M data_registry/dataset_cards/elliptic2.md
 M data_registry/dataset_roles.yaml
 M docs/PROJECT_STATUS.md
 M docs/README.md
 M docs/master_execution_plan.md
 M evaluation_registry/prediction_tasks/elliptic2_subgraph_v1.yaml
 M planning/master_work_breakdown.yaml
 M pyproject.toml
 M research_registry/evidence_matrix.yaml
 M research_registry/source_audit.yaml
 M scripts/validate_phase9a.py
 M src/cetra_aml/data/local.py
 M src/cetra_aml/models/subgraph.py
 M src/cetra_aml/schemas/experiment_result.schema.json
?? configs/models/mda_e/
?? configs/models/mda_f/
?? docs/knowledge_corpus_contract.md
?? docs/knowledge_preparation_contract.md
?? docs/knowledge_recovery_contract.md
?? docs/mda_e_compute_optimization.md
?? docs/mda_e_elliptic2_contract.md
?? docs/mda_e_graph_utility_protocol.md
?? docs/mda_e_report.md
?? docs/mda_f_feature_provenance_audit.md
?? docs/mda_f_report.md
?? docs/mda_f_topology_free_semantics.md
?? docs/mda_f_verification.md
?? docs/phase_11_report.md
?? docs/phase_11_verification.md
?? docs/phase_12_recovery_report.md
?? docs/phase_12_recovery_verification.md
?? docs/phase_12_report.md
?? docs/phase_12_verification.md
?? docs/phase_13_report.md
?? docs/phase_13_verification.md
?? docs/risk_governance_contract.md
?? docs/topology_free_elliptic2_contract.md
?? evaluation_registry/ethereum_validation_prediction_recovery.yaml
?? evaluation_registry/mda_e_artifact_registry.yaml
?? evaluation_registry/mda_e_component_incidence_manifest.json
?? evaluation_registry/mda_e_compute_completion.json
?? evaluation_registry/mda_e_context_manifest.json
?? evaluation_registry/mda_e_development_progress.yaml
?? evaluation_registry/mda_e_elliptic2_feature_registry.yaml
?? evaluation_registry/mda_e_evidence.json
?? evaluation_registry/mda_e_fast_path_parity.json
?? evaluation_registry/mda_e_firewall.yaml
?? evaluation_registry/mda_e_graph_utility.json
?? evaluation_registry/mda_e_hypotheses.yaml
?? evaluation_registry/mda_e_index_manifest.json
?? evaluation_registry/mda_e_packed_cache_manifest.json
?? evaluation_registry/mda_e_performance_profile.json
?? evaluation_registry/mda_e_preprocessing.json
?? evaluation_registry/mda_f_compute_audit.json
?? evaluation_registry/mda_f_cross_dataset_evidence.yaml
?? evaluation_registry/mda_f_edge_isolation.json
?? evaluation_registry/mda_f_evidence.json
?? evaluation_registry/mda_f_experiment_records.json
?? evaluation_registry/mda_f_f0_canonical_result.json
?? evaluation_registry/mda_f_f1_canonical_result.json
?? evaluation_registry/mda_f_feature_provenance.yaml
?? evaluation_registry/mda_f_frozen_configs.yaml
?? evaluation_registry/mda_f_hypotheses.yaml
?? evaluation_registry/mda_f_predictive_concentration.json
?? evaluation_registry/mda_f_representation_audit.json
?? evaluation_registry/mda_f_test_exposure_audit.yaml
?? evaluation_registry/mda_f_test_firewall.yaml
?? evaluation_registry/phase11_abstention.json
?? evaluation_registry/phase11_alert_capacity.json
?? evaluation_registry/phase11_artifact_audit.yaml
?? evaluation_registry/phase11_calibration_firewall.yaml
?? evaluation_registry/phase11_calibration_results.json
?? evaluation_registry/phase11_escalation_contract.yaml
?? evaluation_registry/phase11_evidence.json
?? evaluation_registry/phase11_experiment_records.json
?? evaluation_registry/phase11_governance_policies.yaml
?? evaluation_registry/phase11_hypotheses.yaml
?? evaluation_registry/phase11_model_eligibility.yaml
?? evaluation_registry/phase11_protocol.yaml
?? evaluation_registry/phase11_reliability.json
?? evaluation_registry/phase11_validation_diagnostics.json
?? evaluation_registry/phase11_verification.json
?? evaluation_registry/phase12_acquisition_events.json
?? evaluation_registry/phase12_corpus_evidence.json
?? evaluation_registry/phase12_environment_correction.json
?? evaluation_registry/phase12_experiment_records.json
?? evaluation_registry/phase12_recovery_audit.json
?? evaluation_registry/phase12_recovery_evidence.json
?? evaluation_registry/phase12_recovery_experiment_records.json
?? evaluation_registry/phase13_evidence.json
?? evaluation_registry/phase13_hypotheses.yaml
?? evaluation_registry/phase13_runs/
?? evaluation_registry/research_claims_mda_e.yaml
?? evaluation_registry/research_claims_mda_f.yaml
?? evaluation_registry/research_claims_phase11.yaml
?? evaluation_registry/research_claims_phase13.yaml
?? knowledge_registry/
?? scripts/audit_mda_e_sources.py
?? scripts/build_mda_e_component_incidence.py
?? scripts/build_phase12_corpus.py
?? scripts/build_phase13_corpus.py
?? scripts/complete_mda_e.py
?? scripts/execute_mda_e.py
?? scripts/export_gephi_presentation.py
?? scripts/finalize_mda_e.py
?? scripts/finalize_mda_e_blocked.py
?? scripts/profile_mda_e.py
?? scripts/recover_phase12.py
?? scripts/register_mda_f_experiments.py
?? scripts/report_mda_f.py
?? scripts/report_phase12.py
?? scripts/report_phase13.py
?? scripts/resume_mda_e_index.py
?? scripts/run_mda_e.py
?? scripts/run_mda_f.py
?? scripts/validate_gephi_exports.py
?? scripts/validate_mda_e.py
?? scripts/validate_mda_f.py
?? scripts/validate_phase11.py
?? scripts/validate_phase12.py
?? scripts/validate_phase13.py
?? src/cetra_aml/data/mda_e.py
?? src/cetra_aml/data/mda_e_packed.py
?? src/cetra_aml/evaluation/mda_e.py
?? src/cetra_aml/evaluation/mda_f.py
?? src/cetra_aml/governance.py
?? src/cetra_aml/governance_reporting.py
?? src/cetra_aml/knowledge/acquisition.py
?? src/cetra_aml/knowledge/corpus_quality.py
?? src/cetra_aml/knowledge/parsing.py
?? src/cetra_aml/knowledge/preparation.py
?? src/cetra_aml/knowledge/provenance.py
?? src/cetra_aml/knowledge/recovery.py
?? src/cetra_aml/schemas/mda_e_evidence.schema.json
?? src/cetra_aml/schemas/mda_f_evidence.schema.json
?? src/cetra_aml/schemas/phase11_case.schema.json
?? src/cetra_aml/schemas/phase11_evidence.schema.json
?? src/cetra_aml/schemas/phase12.schema.json
?? src/cetra_aml/schemas/phase12_recovery.schema.json
?? src/cetra_aml/schemas/phase13.schema.json
?? tests/test_mda_e.py
?? tests/test_mda_f.py
?? tests/test_phase11.py
?? tests/test_phase12.py
?? tests/test_phase12_recovery.py
?? tests/test_phase13.py
```

## git diff --stat

Exit: 0; elapsed: 0.066 seconds.

```text
warning: in the working copy of '.gitignore', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'Makefile', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'data_registry/dataset_cards/elliptic2.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'docs/master_execution_plan.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'evaluation_registry/prediction_tasks/elliptic2_subgraph_v1.yaml', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'planning/master_work_breakdown.yaml', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'pyproject.toml', LF will be replaced by CRLF the next time Git touches it
 .gitignore                                         |   1 +
 Makefile                                           |  20 +-
 PROJECT_STATUS.md                                  |  69 +++-
 README.md                                          |  48 ++-
 data_registry/dataset_cards/elliptic2.md           |   8 +-
 data_registry/dataset_roles.yaml                   |   2 +-
 docs/PROJECT_STATUS.md                             |  29 +-
 docs/README.md                                     |  24 +-
 docs/master_execution_plan.md                      | 114 +++---
 .../prediction_tasks/elliptic2_subgraph_v1.yaml    |   4 +-
 planning/master_work_breakdown.yaml                | 417 +++++++++++++++------
 pyproject.toml                                     |   1 +
 research_registry/evidence_matrix.yaml             |  13 +
 research_registry/source_audit.yaml                | 189 ++++++++++
 scripts/validate_phase9a.py                        |   8 +-
 src/cetra_aml/data/local.py                        |  12 +-
 src/cetra_aml/models/subgraph.py                   |  71 ++++
 .../schemas/experiment_result.schema.json          |  31 +-
 18 files changed, 850 insertions(+), 211 deletions(-)
```

## git diff --check

Exit: 0; elapsed: 0.074 seconds.

```text
warning: in the working copy of '.gitignore', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'Makefile', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'data_registry/dataset_cards/elliptic2.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'docs/master_execution_plan.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'evaluation_registry/prediction_tasks/elliptic2_subgraph_v1.yaml', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'planning/master_work_breakdown.yaml', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'pyproject.toml', LF will be replaced by CRLF the next time Git touches it
```

## Not run

Python 3.11 checks (actual Python 3.12.14), full visual/semantic corpus review, OCR, network acquisition, MDA model workflows, Phase 11 calibration, embeddings/retrieval/RAG, staging/commit/push. Three OFAC native-text-gap pages were rendered and inspected only for non-substantive classification. Git line-ending warnings concern existing work; diff --check exit determines whitespace errors.

## Scoped final follow-up

After the single full suite, corrected historical validator wording and added explicit acceptance-registry schemas and a negative-schema regression. Only affected tests/validators and static checks were rerun; no second full pytest run.

### .venv/Scripts/python.exe -m pytest tests/test_phase13.py tests/test_phase12.py tests/test_phase12_recovery.py -q

Exit: 0; elapsed 2.957 seconds.

```text
........................................................................ [ 91%]
.......                                                                  [100%]
79 passed in 2.57s
```

### .venv/Scripts/python.exe -m ruff format --check src tests scripts

Exit: 0; elapsed 0.463 seconds.

```text
167 files already formatted
```

### .venv/Scripts/python.exe -m ruff check src tests scripts

Exit: 0; elapsed 0.358 seconds.

```text
All checks passed!
```

### .venv/Scripts/python.exe -m mypy src

Exit: 0; elapsed 1.026 seconds.

```text
Success: no issues found in 87 source files
```

### .venv/Scripts/python.exe scripts/validate_master_plan.py

Exit: 0; elapsed 0.451 seconds.

```text
Master plan valid: P001-P200 exactly once; 24 phases; references and artifacts resolve.
```

### .venv/Scripts/python.exe scripts/render_master_plan.py --check

Exit: 0; elapsed 0.408 seconds.

```text
Generated master documentation matches the YAML ledger.
```

### .venv/Scripts/python.exe scripts/validate_phase12.py --require-ready

Exit: 0; elapsed 1.221 seconds.

```text
Phase 12 validation PASS (tracked contracts/offline); historical v1 KB-PATH-4; v2 recovery and derived corpus readiness are checked separately.
Phase 12R PASS: SOURCE_FOUNDATION_READY; 18 sources; v1 preserved; historical acquisition-only snapshot; later corpus readiness is validated separately.
```

### .venv/Scripts/python.exe scripts/validate_phase13.py

Exit: 0; elapsed 1.108 seconds.

```text
{
  "status": "PASS",
  "mode": "tracked-offline",
  "corpus_path": "CORPUS-PATH-2",
  "quality_status": "READY_WITH_LIMITED_STRUCTURE",
  "quality": {
    "narrative_sources_expected": 16,
    "narrative_sources_parsed": 16,
    "structured_sources_expected": 2,
    "structured_sources_parsed": 2,
    "source_parse_success_rate": 1.0,
    "pages_processed": 457,
    "native_text_pages": 454,
    "empty_pages": 3,
    "ocr_pages": 0,
    "raw_blocks": 3682,
    "normalized_blocks": 3682,
    "chunks": 603,
    "anchors": 3682,
    "mean_chunk_words": 302.60033167495857,
    "median_chunk_words": 396,
    "p5_chunk_words": 9,
    "p95_chunk_words": 552,
    "min_chunk_words": 2,
    "max_chunk_words": 824,
    "hard_max_violations": 0,
    "oversize_atomic_blocks": 0,
    "orphan_chunks": 0,
    "orphan_anchors": 0,
    "duplicate_chunk_ids": 0,
    "duplicate_anchor_ids": 0,
    "raw_duplicate_documents": [],
    "exact_duplicate_normalized_documents": [],
    "exact_duplicate_chunks": [
      [
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00003:1ce2061d2860f201",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00013:1ce2061d2860f201"
      ],
      [
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00005:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00007:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00017:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00019:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00033:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00042:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00049:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00051:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00058:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00068:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00071:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00078:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00111:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00124:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00126:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00128:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00143:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00146:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00148:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00150:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00152:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00154:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00156:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00158:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00170:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00180:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00186:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00198:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00222:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00224:dcfc321897489b6a"
      ]
    ],
    "chunks_missing_source_checksum": 0,
    "chunks_missing_authority": 0,
    "chunks_missing_jurisdiction": 0,
    "doj_chunks_missing_procedural_status": 0,
    "pdf_chunks_missing_page": 0,
    "structured_records_missing_timestamp": 0,
    "chunk_anchor_coverage_percent": 100.0,
    "pdf_page_coverage_percent": 100.0,
    "section_coverage_percent": 85.24046434494196,
    "publication_date_coverage_percent": 60.69651741293532,
    "normalized_block_coverage": 1.0,
    "total_overlap_words": 0
  }
}
```

### .venv/Scripts/python.exe scripts/validate_phase13.py --real-local --require-ready

Exit: 0; elapsed 6.021 seconds.

```text
{
  "status": "PASS",
  "mode": "real-local",
  "corpus_path": "CORPUS-PATH-2",
  "quality_status": "READY_WITH_LIMITED_STRUCTURE",
  "quality": {
    "narrative_sources_expected": 16,
    "narrative_sources_parsed": 16,
    "structured_sources_expected": 2,
    "structured_sources_parsed": 2,
    "source_parse_success_rate": 1.0,
    "pages_processed": 457,
    "native_text_pages": 454,
    "empty_pages": 3,
    "ocr_pages": 0,
    "raw_blocks": 3682,
    "normalized_blocks": 3682,
    "chunks": 603,
    "anchors": 3682,
    "mean_chunk_words": 302.60033167495857,
    "median_chunk_words": 396,
    "p5_chunk_words": 9,
    "p95_chunk_words": 552,
    "min_chunk_words": 2,
    "max_chunk_words": 824,
    "hard_max_violations": 0,
    "oversize_atomic_blocks": 0,
    "orphan_chunks": 0,
    "orphan_anchors": 0,
    "duplicate_chunk_ids": 0,
    "duplicate_anchor_ids": 0,
    "raw_duplicate_documents": [],
    "exact_duplicate_normalized_documents": [],
    "exact_duplicate_chunks": [
      [
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00003:1ce2061d2860f201",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00013:1ce2061d2860f201"
      ],
      [
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00005:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00007:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00017:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00019:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00033:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00042:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00049:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00051:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00058:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00068:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00071:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00078:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00111:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00124:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00126:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00128:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00143:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00146:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00148:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00150:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00152:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00154:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00156:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00158:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00170:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00180:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00186:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00198:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00222:dcfc321897489b6a",
        "phase13-normalized-corpus-v1-2026-09-06:FATF_REC_2026:3c2553430fdff2c1:chunk:00224:dcfc321897489b6a"
      ]
    ],
    "chunks_missing_source_checksum": 0,
    "chunks_missing_authority": 0,
    "chunks_missing_jurisdiction": 0,
    "doj_chunks_missing_procedural_status": 0,
    "pdf_chunks_missing_page": 0,
    "structured_records_missing_timestamp": 0,
    "chunk_anchor_coverage_percent": 100.0,
    "pdf_page_coverage_percent": 100.0,
    "section_coverage_percent": 85.24046434494196,
    "publication_date_coverage_percent": 60.69651741293532,
    "normalized_block_coverage": 1.0,
    "total_overlap_words": 0
  }
}
```

### git diff --check

Exit: 0; elapsed 0.077 seconds.

```text
warning: in the working copy of '.gitignore', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'Makefile', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'data_registry/dataset_cards/elliptic2.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'docs/master_execution_plan.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'evaluation_registry/prediction_tasks/elliptic2_subgraph_v1.yaml', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'planning/master_work_breakdown.yaml', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'pyproject.toml', LF will be replaced by CRLF the next time Git touches it
```

