# Phase 15C final verification

Exactly one final full-suite invocation. Each command below was actually executed. Canonical inference counts exclude offline synthetic test fixtures.

The Phase14 real-local validator also passed before ledger promotion. After promotion, frozen Phase13/14 validators reject P094+ progression; those files remain unchanged. These failures are not represented as passes.

## D:\Capstone\.venv\Scripts\python.exe -m ruff format --check src tests scripts

Exit 0; 0.414 seconds.

```text
183 files already formatted
```

## D:\Capstone\.venv\Scripts\python.exe -m ruff check src tests scripts

Exit 0; 0.347 seconds.

```text
All checks passed!
```

## D:\Capstone\.venv\Scripts\python.exe -m mypy src

Exit 0; 8.155 seconds.

```text
Success: no issues found in 95 source files
```

## D:\Capstone\.venv\Scripts\python.exe -m pytest

Exit 0; 64.778 seconds.

```text
============================= test session starts =============================
platform win32 -- Python 3.12.14, pytest-9.1.1, pluggy-1.6.0
rootdir: D:\Capstone
configfile: pyproject.toml
testpaths: tests
plugins: cov-7.1.0, anyio-4.15.1
collected 448 items

tests\test_data_integration.py ............                              [  2%]
tests\test_data_phase2.py ...............................                [  9%]
tests\test_mda_b.py .........................                            [ 15%]
tests\test_mda_c.py ............                                         [ 17%]
tests\test_mda_d.py ..........                                           [ 20%]
tests\test_mda_e.py ...............                                      [ 23%]
tests\test_mda_f.py .............                                        [ 26%]
tests\test_multi_dataset_activation_a.py .....                           [ 27%]
tests\test_phase11.py ................                                   [ 31%]
tests\test_phase12.py .........................                          [ 36%]
tests\test_phase12_recovery.py ...................                       [ 40%]
tests\test_phase13.py ...................................                [ 48%]
tests\test_phase14.py .................................................. [ 59%]
                                                                         [ 59%]
tests\test_phase14_registry.py ..                                        [ 60%]
tests\test_phase15.py ...............                                    [ 63%]
tests\test_phase15_preflight.py ......                                   [ 64%]
tests\test_phase3.py ........................                            [ 70%]
tests\test_phase4.py ........                                            [ 72%]
tests\test_phase5.py ..................                                  [ 76%]
tests\test_phase6.py ................                                    [ 79%]
tests\test_phase7.py ........................                            [ 85%]
tests\test_phase8.py ..........................................          [ 94%]
tests\test_phase9a.py .......                                            [ 95%]
tests\test_plan_contract.py .......                                      [ 97%]
tests\test_registries_and_hygiene.py ...                                 [ 98%]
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
================= 448 passed, 4 warnings in 62.52s (0:01:02) ==================
```

## D:\Capstone\.venv\Scripts\python.exe scripts/validate_master_plan.py

Exit 0; 0.509 seconds.

```text
Master plan valid: P001-P200 exactly once; 24 phases; references and artifacts resolve.
```

## D:\Capstone\.venv\Scripts\python.exe scripts/render_master_plan.py --check

Exit 0; 0.417 seconds.

```text
Generated master documentation matches the YAML ledger.
```

## D:\Capstone\.venv\Scripts\python.exe scripts/validate_dataset_registry.py

Exit 0; 0.126 seconds.

```text
Dataset registry valid: all 11 sources, access/licence states, dedicated adapters and cards are explicit; no acquisition is claimed.
```

## D:\Capstone\.venv\Scripts\python.exe scripts/validate_evidence_matrix.py

Exit 0; 0.153 seconds.

```text
Evidence matrix valid: P1-P26 and S1 present; third-party PDF exclusion policy verified; local source and duplicate hashes verified where files are lawfully present.
```

## D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase11.py

Exit 0; 2.475 seconds.

```text
Phase 11 validation PASS (tracked evidence/offline)
```

## D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase13.py

Exit 1; 1.200 seconds.

```text
Traceback (most recent call last):
  File "D:\Capstone\scripts\validate_phase13.py", line 35, in <module>
    json.dumps(validate(real_local=args.real_local, require_ready=args.require_ready), indent=2)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Capstone\src\cetra_aml\knowledge\corpus_quality.py", line 302, in validate
    require(
  File "D:\Capstone\src\cetra_aml\knowledge\provenance.py", line 32, in require
    raise ValueError(message)
ValueError: P094+ executed
```

## D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase14.py

Exit 1; 0.875 seconds.

```text
Traceback (most recent call last):
  File "D:\Capstone\scripts\validate_phase14.py", line 14, in <module>
    json.dumps(validate(real_local=args.real_local, require_ready=args.require_ready), indent=2)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Capstone\src\cetra_aml\knowledge\retrieval_validation.py", line 251, in validate
    require(
  File "D:\Capstone\src\cetra_aml\knowledge\provenance.py", line 32, in require
    raise ValueError(message)
ValueError: P094+ executed
```

## D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase14.py --real-local --require-ready

Exit 1; 1.415 seconds.

```text
Traceback (most recent call last):
  File "D:\Capstone\scripts\validate_phase14.py", line 14, in <module>
    json.dumps(validate(real_local=args.real_local, require_ready=args.require_ready), indent=2)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Capstone\src\cetra_aml\knowledge\retrieval_validation.py", line 251, in validate
    require(
  File "D:\Capstone\src\cetra_aml\knowledge\provenance.py", line 32, in require
    raise ValueError(message)
ValueError: P094+ executed
```

## D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase15.py

Exit 0; 0.940 seconds.

```text
{"status": "READY", "queries": 48, "method_runs": 228, "parent_bindings_checked": 22, "orphan_ids": 0, "anchor_failures": 0, "source_checksum_mismatches": 0, "leakage_violations": 0}
```

## D:\Capstone\.venv\Scripts\python.exe scripts/validate_phase15.py --real-local --require-ready

Exit 0; 1.895 seconds.

```text
{"status": "READY", "queries": 48, "method_runs": 228, "parent_bindings_checked": 25, "orphan_ids": 0, "anchor_failures": 0, "source_checksum_mismatches": 0, "leakage_violations": 0}
```

## D:\Capstone\.venv\Scripts\python.exe -m pytest tests/test_smoke_graph.py -q

Exit 0; 0.647 seconds.

```text
...                                                                      [100%]
3 passed in 0.11s
```

## git diff --check

Exit 0; 0.070 seconds.

```text
warning: in the working copy of '.gitignore', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'Makefile', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'PROJECT_STATUS.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'data_registry/dataset_cards/elliptic2.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'docs/PROJECT_STATUS.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'docs/master_execution_plan.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'evaluation_registry/prediction_tasks/elliptic2_subgraph_v1.yaml', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'planning/master_work_breakdown.yaml', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'pyproject.toml', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'research_registry/source_audit.yaml', LF will be replaced by CRLF the next time Git touches it
```

## git status --short

Exit 0; 0.197 seconds.

```text
M .gitignore
 M Makefile
 M PROJECT_STATUS.md
 M README.md
 M data_registry/dataset_cards/elliptic2.md
 M data_registry/dataset_roles.yaml
 M docs/PROJECT_STATUS.md
 M docs/README.md
 M docs/master_execution_plan.md
 M evaluation_registry/metrics.yaml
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
?? configs/retrieval/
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
?? docs/phase_14_report.md
?? docs/phase_14_verification.md
?? docs/phase_15_report.md
?? docs/retrieval_contract.md
?? docs/retrieval_query_contract.md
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
?? evaluation_registry/phase14_evidence.json
?? evaluation_registry/phase14_hypotheses.yaml
?? evaluation_registry/phase14_implementation.json
?? evaluation_registry/phase14_offline_smoke.json
?? evaluation_registry/phase14_retrieval_firewall.yaml
?? evaluation_registry/phase14_runs/
?? evaluation_registry/phase14_verification.json
?? evaluation_registry/phase15_capability_matrix.yaml
?? evaluation_registry/phase15_completion.json
?? evaluation_registry/phase15_hypotheses.yaml
?? evaluation_registry/phase15_preflight.json
?? evaluation_registry/phase15_query_firewall.yaml
?? evaluation_registry/phase15_query_leakage_audit.yaml
?? evaluation_registry/phase15_retrieval_results.json
?? evaluation_registry/phase15_runs/
?? evaluation_registry/phase15_scope_resolution.json
?? evaluation_registry/phase15_verification.json
?? evaluation_registry/phase16_candidate_pool_manifest.json
?? evaluation_registry/research_claims_mda_e.yaml
?? evaluation_registry/research_claims_mda_f.yaml
?? evaluation_registry/research_claims_phase11.yaml
?? evaluation_registry/research_claims_phase13.yaml
?? evaluation_registry/research_claims_phase14.yaml
?? evaluation_registry/research_claims_phase15.yaml
?? knowledge_registry/
?? scripts/audit_mda_e_sources.py
?? scripts/build_mda_e_component_incidence.py
?? scripts/build_phase12_corpus.py
?? scripts/build_phase13_corpus.py
?? scripts/build_phase14_retrieval.py
?? scripts/build_phase15_queries.py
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
?? scripts/validate_phase14.py
?? scripts/validate_phase15.py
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
?? src/cetra_aml/knowledge/query_benchmark.py
?? src/cetra_aml/knowledge/query_execution.py
?? src/cetra_aml/knowledge/query_reporting.py
?? src/cetra_aml/knowledge/query_validation.py
?? src/cetra_aml/knowledge/recovery.py
?? src/cetra_aml/knowledge/retrieval.py
?? src/cetra_aml/knowledge/retrieval_build.py
?? src/cetra_aml/knowledge/retrieval_models.py
?? src/cetra_aml/knowledge/retrieval_validation.py
?? src/cetra_aml/schemas/mda_e_evidence.schema.json
?? src/cetra_aml/schemas/mda_f_evidence.schema.json
?? src/cetra_aml/schemas/phase11_case.schema.json
?? src/cetra_aml/schemas/phase11_evidence.schema.json
?? src/cetra_aml/schemas/phase12.schema.json
?? src/cetra_aml/schemas/phase12_recovery.schema.json
?? src/cetra_aml/schemas/phase13.schema.json
?? src/cetra_aml/schemas/phase13_acceptance.schema.json
?? src/cetra_aml/schemas/phase14_artifacts.schema.json
?? src/cetra_aml/schemas/phase14_result.schema.json
?? src/cetra_aml/schemas/phase15_artifact.schema.json
?? src/cetra_aml/schemas/phase15_completion.schema.json
?? src/cetra_aml/schemas/phase15_preflight.schema.json
?? tests/test_mda_e.py
?? tests/test_mda_f.py
?? tests/test_phase11.py
?? tests/test_phase12.py
?? tests/test_phase12_recovery.py
?? tests/test_phase13.py
?? tests/test_phase14.py
?? tests/test_phase14_registry.py
?? tests/test_phase15.py
?? tests/test_phase15_preflight.py
warning: unable to access 'C:\Users\abize/.config/git/ignore': Permission denied
warning: unable to access 'C:\Users\abize/.config/git/ignore': Permission denied
```

## git diff --stat

Exit 0; 0.069 seconds.

```text
.gitignore                                         |   1 +
 Makefile                                           |  20 +-
 PROJECT_STATUS.md                                  |  92 ++-
 README.md                                          |  50 +-
 data_registry/dataset_cards/elliptic2.md           |   8 +-
 data_registry/dataset_roles.yaml                   |   2 +-
 docs/PROJECT_STATUS.md                             |  52 +-
 docs/README.md                                     |  26 +-
 docs/master_execution_plan.md                      | 210 +++---
 evaluation_registry/metrics.yaml                   |  35 +
 .../prediction_tasks/elliptic2_subgraph_v1.yaml    |   4 +-
 planning/master_work_breakdown.yaml                | 733 +++++++++++++++------
 pyproject.toml                                     |   2 +
 research_registry/evidence_matrix.yaml             |  13 +
 research_registry/source_audit.yaml                | 265 ++++++++
 scripts/validate_phase9a.py                        |   8 +-
 src/cetra_aml/data/local.py                        |  12 +-
 src/cetra_aml/models/subgraph.py                   |  71 ++
 .../schemas/experiment_result.schema.json          |  31 +-
 19 files changed, 1288 insertions(+), 347 deletions(-)
warning: in the working copy of '.gitignore', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'Makefile', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'PROJECT_STATUS.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'data_registry/dataset_cards/elliptic2.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'docs/PROJECT_STATUS.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'docs/master_execution_plan.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'evaluation_registry/prediction_tasks/elliptic2_subgraph_v1.yaml', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'planning/master_work_breakdown.yaml', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'pyproject.toml', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'research_registry/source_audit.yaml', LF will be replaced by CRLF the next time Git touches it
```

## git status

Exit 0; 0.134 seconds.

```text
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
	modified:   evaluation_registry/metrics.yaml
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
	configs/retrieval/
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
	docs/phase_14_report.md
	docs/phase_14_verification.md
	docs/phase_15_report.md
	docs/retrieval_contract.md
	docs/retrieval_query_contract.md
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
	evaluation_registry/phase14_evidence.json
	evaluation_registry/phase14_hypotheses.yaml
	evaluation_registry/phase14_implementation.json
	evaluation_registry/phase14_offline_smoke.json
	evaluation_registry/phase14_retrieval_firewall.yaml
	evaluation_registry/phase14_runs/
	evaluation_registry/phase14_verification.json
	evaluation_registry/phase15_capability_matrix.yaml
	evaluation_registry/phase15_completion.json
	evaluation_registry/phase15_hypotheses.yaml
	evaluation_registry/phase15_preflight.json
	evaluation_registry/phase15_query_firewall.yaml
	evaluation_registry/phase15_query_leakage_audit.yaml
	evaluation_registry/phase15_retrieval_results.json
	evaluation_registry/phase15_runs/
	evaluation_registry/phase15_scope_resolution.json
	evaluation_registry/phase15_verification.json
	evaluation_registry/phase16_candidate_pool_manifest.json
	evaluation_registry/research_claims_mda_e.yaml
	evaluation_registry/research_claims_mda_f.yaml
	evaluation_registry/research_claims_phase11.yaml
	evaluation_registry/research_claims_phase13.yaml
	evaluation_registry/research_claims_phase14.yaml
	evaluation_registry/research_claims_phase15.yaml
	knowledge_registry/
	scripts/audit_mda_e_sources.py
	scripts/build_mda_e_component_incidence.py
	scripts/build_phase12_corpus.py
	scripts/build_phase13_corpus.py
	scripts/build_phase14_retrieval.py
	scripts/build_phase15_queries.py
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
	scripts/validate_phase14.py
	scripts/validate_phase15.py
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
	src/cetra_aml/knowledge/query_benchmark.py
	src/cetra_aml/knowledge/query_execution.py
	src/cetra_aml/knowledge/query_reporting.py
	src/cetra_aml/knowledge/query_validation.py
	src/cetra_aml/knowledge/recovery.py
	src/cetra_aml/knowledge/retrieval.py
	src/cetra_aml/knowledge/retrieval_build.py
	src/cetra_aml/knowledge/retrieval_models.py
	src/cetra_aml/knowledge/retrieval_validation.py
	src/cetra_aml/schemas/mda_e_evidence.schema.json
	src/cetra_aml/schemas/mda_f_evidence.schema.json
	src/cetra_aml/schemas/phase11_case.schema.json
	src/cetra_aml/schemas/phase11_evidence.schema.json
	src/cetra_aml/schemas/phase12.schema.json
	src/cetra_aml/schemas/phase12_recovery.schema.json
	src/cetra_aml/schemas/phase13.schema.json
	src/cetra_aml/schemas/phase13_acceptance.schema.json
	src/cetra_aml/schemas/phase14_artifacts.schema.json
	src/cetra_aml/schemas/phase14_result.schema.json
	src/cetra_aml/schemas/phase15_artifact.schema.json
	src/cetra_aml/schemas/phase15_completion.schema.json
	src/cetra_aml/schemas/phase15_preflight.schema.json
	tests/test_mda_e.py
	tests/test_mda_f.py
	tests/test_phase11.py
	tests/test_phase12.py
	tests/test_phase12_recovery.py
	tests/test_phase13.py
	tests/test_phase14.py
	tests/test_phase14_registry.py
	tests/test_phase15.py
	tests/test_phase15_preflight.py

no changes added to commit (use "git add" and/or "git commit -a")
warning: unable to access 'C:\Users\abize/.config/git/ignore': Permission denied
warning: unable to access 'C:\Users\abize/.config/git/ignore': Permission denied
```
