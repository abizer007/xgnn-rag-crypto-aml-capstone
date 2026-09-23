# Phase23 verification — actual execution receipts

Failed attempts are retained. Durations are measured wall-clock seconds; NOT_RECORDED means unavailable, not zero. Historical expected-failure classifications require exact error confirmation. No Phase24 audit was run.

## Receipt 1

Command: `.\.venv\Scripts\python.exe scripts/run_phase23.py --all`

Exit: `1`; duration: `5.2761058`; classification: `DEVELOPMENT_HISTORY`.

```text
First build failed before writing outputs: KeyError SD in render_figure; blocker diagram incorrectly dispatched to metric renderer. Fixed by stripping figure ID namespace for diagram dispatch.
```

## Receipt 2

Command: `.\.venv\Scripts\python.exe -m mypy src/cetra_aml/publication`

Exit: `1`; duration: `NOT_RECORDED_SEPARATELY`; classification: `DEVELOPMENT_HISTORY`.

```text
documents.py: incompatible assignment list[str] to dict[str,str] fields variable; validation.py: jsonschema import-untyped. Fixed scoped corpus_fields name and repository-consistent import annotation. No dependency installed.
```

## Receipt 3

Command: `.\.venv\Scripts\python.exe -m pytest tests/test_phase23.py -q`

Exit: `0`; duration: `12.37`; classification: `DEVELOPMENT_HISTORY`.

```text
11 passed in 12.37s
```

## Receipt 4

Command: `.\.venv\Scripts\python.exe -m ruff check scripts/report_phase23.py`

Exit: `1`; duration: `NOT_RECORDED_SEPARATELY`; classification: `DEVELOPMENT_HISTORY`.

```text
F821 names data, tables, figures, provenance in f-string tree diagram. Escaped braces. Report command also raised NameError before writing output; fixed before final checks.
```

## Receipt 5

Command: `.\.venv\Scripts\python.exe scripts/run_phase23.py --all`

Exit: `0`; duration: `8.942558699985966`; classification: `ACTUAL_RESULT`.

```text
{
  "schema_version": "1.0.0",
  "decision": "PUBLICATION-PATH-1",
  "decision_name": "PUBLICATION_ARTIFACTS_AND_REPRO_PACKAGE_READY_WITH_SCIENTIFIC_BLOCKERS_DISCLOSED",
  "CORE_RESEARCH_RESULTS_READY_FOR_PUBLICATION_ARTIFACTS": true,
  "FULL_PROJECT_SCIENTIFIC_READY": false,
  "PUBLICATION_ARTIFACTS_READY": true,
  "FULL_SCIENTIFIC_EVIDENCE_COMPLETE": false,
  "protocol_fingerprint": "4c5b501d40f6cad6405281c0958b893608aae974ce2efe2896d95ae90baf7675",
  "table_count": 16,
  "figure_count": 10,
  "model_card_count": 60,
  "dataset_card_count": 11,
  "corpus_card_count": 1,
  "failure_kinds": {
    "SCIENTIFIC_FAILURE": 82,
    "ENGINEERING_BLOCKER": 18,
    "SCIENTIFIC_CONTEXT": 1
  },
  "manual_numeric_values": 0,
  "claim_count": 23,
  "mapped_claims": 23,
  "unmapped_claims": [],
  "task_statuses": {
    "P186": "complete",
    "P187": "complete",
    "P188": "complete",
    "P189": "complete",
    "P190": "complete",
    "P191": "complete",
    "P192": "complete",
    "P193": "complete"
  },
  "phase24_executed": false,
  "readiness_basis": "Subject to strict independent regeneration validator passing; publication readiness does not complete upstream science",
  "firewall": {
    "new_training": false,
    "new_predictive_inference": false,
    "new_retrieval": false,
    "LLM_generation": false,
    "SHAP": false,
    "calibration_fitting": false,
    "bootstrap": false,
    "statistical_testing": false,
    "new_robustness_experiments": false,
    "phase16_partial_labels_accessed": false,
    "manual_numeric_table_entry": false,
    "manual_numeric_figure_entry": false,
    "blocked_metrics_zero_filled": false,
    "negative_results_omitted": false,
    "rights_states_upgraded_without_evidence": false,
    "Phase24_tasks_executed": false
  }
}
```

## Receipt 6

Command: `.\.venv\Scripts\python.exe scripts/validate_phase23.py`

Exit: `1`; duration: `9.435664599994197`; classification: `ACTUAL_RESULT`.

```text
{
  "schema_version": "1.0.0",
  "status": "FAIL",
  "errors": [
    "out-of-scope ledger edit: P112",
    "out-of-scope ledger edit: P126",
    "broken relative link: publication/cards/model_d3570c54fd1d.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_bec75a3f5481.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_3ba4b86947d8.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_d742e386ba5d.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_afcd39424d6d.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_c3a081bffd16.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_b1ef9562c5e2.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_ab7014825e8d.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_7e5abc6a5d51.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_78654425f879.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_10ed2af41e75.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_5fa896f23a56.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_8afac14676b0.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_8ff49ace7a01.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_2d43c2968412.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_171278b5b3fd.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_111089ac5e4e.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_8589d8480761.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_09201c55fe01.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_61f3dc763706.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_d1669d828691.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_8b19d35f1128.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_1d71554b9b5f.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_e22727de57bd.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_05d5bced0a36.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_66bd353c5a1e.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_9253ce213052.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_bbe865631b8b.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_a4c8aea100ed.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_3a95811feba5.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_07eaf55de254.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_8f81090feac5.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_2ae751564ffa.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_916456fcceeb.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_5d831b0f1763.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_1d3b0d9f5860.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_f7b574154446.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_659b6abd2acf.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_e092327dc2bf.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_2d757d37a8e9.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_a9ec59563d10.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_0b519d3d5c3e.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_03c669fbd55b.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_e51156835562.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_feba2cf248d9.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_a1bf00bd8163.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_phase22_gcn.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_phase22_graphsage.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_phase22_gat.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_phase22_gin.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_phase22_skip_gcn.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_phase22_scratch.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_phase22_pretrained.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_phase22_motif_full.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_phase22_no_temporal_channel.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_phase22_no_subgraph_bce.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_phase22_weighted_bce_off.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_phase22_weighted_bce.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_phase22_causal_augmentation_off.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/model_phase22_causal_augmentation.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/dataset_elliptic.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/dataset_elliptic_plus_plus.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/dataset_amlsim.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/dataset_ibm_aml_synthetic.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/dataset_elliptic2.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/dataset_ethereum_fraud.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/dataset_amlworld.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/dataset_ieee_cis.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/dataset_paysim.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/dataset_yelpchi.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/dataset_amazon_fraud_graph.md: ../../docs/phase_23_report.md",
    "broken relative link: publication/cards/knowledge_corpus_card.md: ../../docs/phase_23_report.md"
  ],
  "checked_outputs": 370,
  "local_parents": {
    "verified": [],
    "missing": [],
    "mismatched": []
  },
  "local_state": "NOT_CHECKED",
  "PUBLICATION_ARTIFACTS_READY": false,
  "FULL_SCIENTIFIC_EVIDENCE_COMPLETE": false,
  "phase24_audit": false
}
```

## Receipt 7

Command: `.\.venv\Scripts\python.exe scripts/run_phase23.py --all`

Exit: `0`; duration: `1.924372300010873`; classification: `ACTUAL_RESULT`.

```text
{
  "schema_version": "1.0.0",
  "decision": "PUBLICATION-PATH-1",
  "decision_name": "PUBLICATION_ARTIFACTS_AND_REPRO_PACKAGE_READY_WITH_SCIENTIFIC_BLOCKERS_DISCLOSED",
  "CORE_RESEARCH_RESULTS_READY_FOR_PUBLICATION_ARTIFACTS": true,
  "FULL_PROJECT_SCIENTIFIC_READY": false,
  "PUBLICATION_ARTIFACTS_READY": true,
  "FULL_SCIENTIFIC_EVIDENCE_COMPLETE": false,
  "protocol_fingerprint": "4c5b501d40f6cad6405281c0958b893608aae974ce2efe2896d95ae90baf7675",
  "table_count": 16,
  "figure_count": 10,
  "model_card_count": 60,
  "dataset_card_count": 11,
  "corpus_card_count": 1,
  "failure_kinds": {
    "SCIENTIFIC_FAILURE": 82,
    "ENGINEERING_BLOCKER": 18,
    "SCIENTIFIC_CONTEXT": 1
  },
  "manual_numeric_values": 0,
  "claim_count": 23,
  "mapped_claims": 23,
  "unmapped_claims": [],
  "task_statuses": {
    "P186": "complete",
    "P187": "complete",
    "P188": "complete",
    "P189": "complete",
    "P190": "complete",
    "P191": "complete",
    "P192": "complete",
    "P193": "complete"
  },
  "phase24_executed": false,
  "readiness_basis": "Subject to strict independent regeneration validator passing; publication readiness does not complete upstream science",
  "firewall": {
    "new_training": false,
    "new_predictive_inference": false,
    "new_retrieval": false,
    "LLM_generation": false,
    "SHAP": false,
    "calibration_fitting": false,
    "bootstrap": false,
    "statistical_testing": false,
    "new_robustness_experiments": false,
    "phase16_partial_labels_accessed": false,
    "manual_numeric_table_entry": false,
    "manual_numeric_figure_entry": false,
    "blocked_metrics_zero_filled": false,
    "negative_results_omitted": false,
    "rights_states_upgraded_without_evidence": false,
    "Phase24_tasks_executed": false
  }
}
```

## Receipt 8

Command: `.\.venv\Scripts\python.exe scripts/report_phase23.py`

Exit: `0`; duration: `0.6438566999859177`; classification: `ACTUAL_RESULT`.

```text

```

## Receipt 9

Command: `.\.venv\Scripts\python.exe scripts/validate_phase23.py`

Exit: `0`; duration: `2.3270313999964856`; classification: `ACTUAL_RESULT`.

```text
{
  "schema_version": "1.0.0",
  "status": "PASS",
  "errors": [],
  "checked_outputs": 370,
  "local_parents": {
    "verified": [],
    "missing": [],
    "mismatched": []
  },
  "local_state": "NOT_CHECKED",
  "PUBLICATION_ARTIFACTS_READY": true,
  "FULL_SCIENTIFIC_EVIDENCE_COMPLETE": false,
  "phase24_audit": false
}
```

## Receipt 10

Command: `.\.venv\Scripts\python.exe -m ruff format --check src tests scripts`

Exit: `0`; duration: `0.7510955999896396`; classification: `ACTUAL_RESULT`.

```text
293 files already formatted
```

## Receipt 11

Command: `.\.venv\Scripts\python.exe -m ruff check src tests scripts`

Exit: `0`; duration: `0.9927576000045519`; classification: `ACTUAL_RESULT`.

```text
All checks passed!
```

## Receipt 12

Command: `.\.venv\Scripts\python.exe -m mypy src`

Exit: `0`; duration: `54.16465629998129`; classification: `ACTUAL_RESULT`.

```text
Success: no issues found in 169 source files
```

## Receipt 13

Command: `.\.venv\Scripts\python.exe scripts/run_phase23.py --all`

Exit: `0`; duration: `6.719578799995361`; classification: `ACTUAL_RESULT`.

```text
{
  "schema_version": "1.0.0",
  "decision": "PUBLICATION-PATH-1",
  "decision_name": "PUBLICATION_ARTIFACTS_AND_REPRO_PACKAGE_READY_WITH_SCIENTIFIC_BLOCKERS_DISCLOSED",
  "CORE_RESEARCH_RESULTS_READY_FOR_PUBLICATION_ARTIFACTS": true,
  "FULL_PROJECT_SCIENTIFIC_READY": false,
  "PUBLICATION_ARTIFACTS_READY": true,
  "FULL_SCIENTIFIC_EVIDENCE_COMPLETE": false,
  "protocol_fingerprint": "4c5b501d40f6cad6405281c0958b893608aae974ce2efe2896d95ae90baf7675",
  "table_count": 16,
  "figure_count": 10,
  "model_card_count": 60,
  "dataset_card_count": 11,
  "corpus_card_count": 1,
  "failure_kinds": {
    "SCIENTIFIC_FAILURE": 75,
    "ENGINEERING_BLOCKER": 19,
    "SCIENTIFIC_CONTEXT": 8
  },
  "manual_numeric_values": 0,
  "claim_count": 23,
  "mapped_claims": 23,
  "unmapped_claims": [],
  "task_statuses": {
    "P186": "complete",
    "P187": "complete",
    "P188": "complete",
    "P189": "complete",
    "P190": "complete",
    "P191": "complete",
    "P192": "complete",
    "P193": "complete"
  },
  "phase24_executed": false,
  "readiness_basis": "Subject to strict independent regeneration validator passing; publication readiness does not complete upstream science",
  "firewall": {
    "new_training": false,
    "new_predictive_inference": false,
    "new_retrieval": false,
    "LLM_generation": false,
    "SHAP": false,
    "calibration_fitting": false,
    "bootstrap": false,
    "statistical_testing": false,
    "new_robustness_experiments": false,
    "phase16_partial_labels_accessed": false,
    "manual_numeric_table_entry": false,
    "manual_numeric_figure_entry": false,
    "blocked_metrics_zero_filled": false,
    "negative_results_omitted": false,
    "rights_states_upgraded_without_evidence": false,
    "Phase24_tasks_executed": false
  }
}
```

## Receipt 14

Command: `.\.venv\Scripts\python.exe scripts/validate_phase23.py --real-local`

Exit: `0`; duration: `13.65394990000641`; classification: `ACTUAL_RESULT`.

```text
{
  "schema_version": "1.0.0",
  "status": "PASS",
  "errors": [],
  "checked_outputs": 370,
  "local_parents": {
    "verified": [
      "artifacts/mda_b/mda-b-dev-elliptic-cetra_motif_elliptic-elliptic_stratified_random_v1-c0-s42-8c429ff4a5.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-cetra_motif_elliptic-elliptic_temporal_v1-c0-s42-61c2f1f5af.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-cetra_rare_adapted-elliptic_stratified_random_v1-c0-s42-dadc82dc86.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-cetra_rare_adapted-elliptic_temporal_v1-c0-s42-67f5f8b261.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-cetra_rare_frozen-elliptic_stratified_random_v1-c0-s42-7208c534f6.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-cetra_rare_frozen-elliptic_temporal_v1-c0-s42-1f09532235.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-feature_baseline-elliptic_stratified_random_v1-c1-s42-e731e17aaa.pkl",
      "artifacts/mda_b/mda-b-dev-elliptic-feature_baseline-elliptic_temporal_v1-c1-s42-4a49d2ca99.pkl",
      "artifacts/mda_b/mda-b-dev-elliptic-gat-elliptic_stratified_random_v1-c0-s42-0f18001fa4.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-gat-elliptic_temporal_v1-c0-s42-6a843d78a2.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-gcn-elliptic_stratified_random_v1-c0-s42-8546678dc2.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-gcn-elliptic_temporal_v1-c0-s42-eea7507cf6.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-graphsage-elliptic_stratified_random_v1-c0-s42-83ebc4fa7d.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-graphsage-elliptic_temporal_v1-c0-s42-cd2c909231.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-temporal_gnn-elliptic_stratified_random_v1-c0-s42-f4b4722639.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-temporal_gnn-elliptic_temporal_v1-c0-s42-e5a660d2d9.pt",
      "artifacts/mda_b/mda-b-dev-elliptic_plus_plus-feature_baseline-elliptic_plus_plus_stratified_random_v1-c1-s42-06743aff2b.pkl",
      "artifacts/mda_b/mda-b-dev-elliptic_plus_plus-feature_baseline-elliptic_plus_plus_temporal_v1-c1-s42-6890048e7c.pkl",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-cetra_motif_elliptic-elliptic_stratified_random_v1-8c429ff4a57b-c24e41e4.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-cetra_motif_elliptic-elliptic_temporal_v1-61c2f1f5af31-75c298d6.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-cetra_rare_adapted-elliptic_stratified_random_v1-dadc82dc86e8-4b231d42.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-cetra_rare_adapted-elliptic_temporal_v1-67f5f8b26161-290a3caf.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-cetra_rare_frozen-elliptic_stratified_random_v1-7208c534f6f5-b6558fce.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-cetra_rare_frozen-elliptic_temporal_v1-1f0953223587-f1d402ee.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-feature_baseline-elliptic_stratified_random_v1-e731e17aaa96-ed4f991d.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-feature_baseline-elliptic_temporal_v1-4a49d2ca9969-3311971f.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-gat-elliptic_stratified_random_v1-0f18001fa40e-00a52cd4.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-gat-elliptic_temporal_v1-6a843d78a287-fc3a179f.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-gcn-elliptic_stratified_random_v1-8546678dc2b8-6af9d69e.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-gcn-elliptic_temporal_v1-eea7507cf63d-31165e55.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-graphsage-elliptic_stratified_random_v1-83ebc4fa7d5e-0b63c4c5.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-graphsage-elliptic_temporal_v1-cd2c909231dc-9c6a2ae4.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-temporal_gnn-elliptic_stratified_random_v1-f4b472263923-77e0d9f5.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-temporal_gnn-elliptic_temporal_v1-e5a660d2d9aa-0f147dc7.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic_plus_plus-feature_baseline-elliptic_plus_plus_stratified_random_v1-06743aff2bbd-785265d4.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic_plus_plus-feature_baseline-elliptic_plus_plus_temporal_v1-6890048e7c19-93e1ad84.predictions.npz",
      "artifacts/mda_c/representations_none.npz",
      "artifacts/mda_c/representations_real.npz",
      "artifacts/mda_c/representations_shuffled.npz",
      "artifacts/mda_d/mda-d-elliptic2-boundary_gin-real-c0-s42-3ee13ed6c5.pkl",
      "artifacts/mda_d/mda-d-elliptic2-deepsets-none-c0-s42-ba1ac217ae.pkl",
      "artifacts/mda_d/mda-d-elliptic2-graphsage_subgraph-real-c0-s42-e0a58ec5ed.pkl",
      "artifacts/mda_d/mda-d-elliptic2-summary_hgb-real-c0-s42-e6dba20354.pkl",
      "artifacts/mda_d/mda-d-ethereum_fraud-histogram_gradient_boosting-real-c0-s42-90983d5261.pkl",
      "artifacts/mda_d/mda-d-ethereum_fraud-logistic_regression-real-c0-s42-63902374f9.pkl",
      "artifacts/mda_d/mda-d-ethereum_fraud-mlp-real-c0-s42-d90c480b32.pkl",
      "artifacts/mda_d/mda-d-ethereum_fraud-random_forest-real-c0-s42-017ad7aa20.pkl",
      "artifacts/mda_d/mda-d-test-mda-d-elliptic2-boundary_gin-3ee13ed6c57f-a79ae5a2.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-elliptic2-deepsets-ba1ac217aea6-85c391b1.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-elliptic2-graphsage_subgraph-e0a58ec5edda-c26fd33f.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-elliptic2-summary_hgb-e6dba20354c8-829236ee.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-ethereum_fraud-histogram_gradient_boosting-90983d5261aa-264d90e3.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-ethereum_fraud-logistic_regression-63902374f951-d4a8e2a5.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-ethereum_fraud-mlp-d90c480b32b0-8aafa2ee.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-ethereum_fraud-random_forest-017ad7aa20b3-8b4da759.predictions.npz",
      "artifacts/mda_e/checkpoints/feature_only-hgb.joblib",
      "artifacts/mda_f/checkpoints/node_only-none-s42.pt",
      "artifacts/mda_f/predictions/f0-test.npz",
      "artifacts/mda_f/predictions/f1-test.npz",
      "artifacts/phase21/phase21-robustness-0682c1a2d884140e.npz",
      "artifacts/phase21/phase21-robustness-12615a2abee9d91d.npz",
      "artifacts/phase21/phase21-robustness-26f202ed80d216bd.npz",
      "artifacts/phase21/phase21-robustness-27cfea0be84c50e3.npz",
      "artifacts/phase21/phase21-robustness-3e499aaa508a9c28.npz",
      "artifacts/phase21/phase21-robustness-f816b461307cb5dc.npz",
      "artifacts/phase21/phase21-train-11254b630acef24ee0/checkpoint.pt",
      "artifacts/phase21/phase21-train-11254b630acef24ee0/predictions.npz",
      "artifacts/phase21/phase21-train-1a443dc17ec0801414/checkpoint.pkl",
      "artifacts/phase21/phase21-train-1a443dc17ec0801414/predictions.npz",
      "artifacts/phase21/phase21-train-27d92149602e68d1c7/checkpoint.pkl",
      "artifacts/phase21/phase21-train-27d92149602e68d1c7/predictions.npz",
      "artifacts/phase21/phase21-train-2e4b52bdd1e81f4d7c/checkpoint.pt",
      "artifacts/phase21/phase21-train-2e4b52bdd1e81f4d7c/predictions.npz",
      "artifacts/phase21/phase21-train-3fcfb78427a7d07d7f/checkpoint.pkl",
      "artifacts/phase21/phase21-train-3fcfb78427a7d07d7f/predictions.npz",
      "artifacts/phase21/phase21-train-46531842b95d43c992/checkpoint.pkl",
      "artifacts/phase21/phase21-train-46531842b95d43c992/predictions.npz",
      "artifacts/phase21/phase21-train-4a4c4eb56191ac1c81/checkpoint.pt",
      "artifacts/phase21/phase21-train-4a4c4eb56191ac1c81/predictions.npz",
      "artifacts/phase21/phase21-train-62efea8f818d2fb88b/checkpoint.pt",
      "artifacts/phase21/phase21-train-62efea8f818d2fb88b/predictions.npz",
      "artifacts/phase21/phase21-train-68b9aa62f9c2150e56/checkpoint.pt",
      "artifacts/phase21/phase21-train-68b9aa62f9c2150e56/predictions.npz",
      "artifacts/phase21/phase21-train-765d3ebd9caf1b334c/checkpoint.pt",
      "artifacts/phase21/phase21-train-765d3ebd9caf1b334c/predictions.npz",
      "artifacts/phase21/phase21-train-80e1484b157bfa97b4/checkpoint.pt",
      "artifacts/phase21/phase21-train-80e1484b157bfa97b4/predictions.npz",
      "artifacts/phase21/phase21-train-86d2b9d33c926f4245/checkpoint.pkl",
      "artifacts/phase21/phase21-train-86d2b9d33c926f4245/predictions.npz",
      "artifacts/phase21/phase21-train-87d2806de30d000bf1/checkpoint.pkl",
      "artifacts/phase21/phase21-train-87d2806de30d000bf1/predictions.npz",
      "artifacts/phase21/phase21-train-90c9cf8b56eb41cb20/checkpoint.pt",
      "artifacts/phase21/phase21-train-90c9cf8b56eb41cb20/predictions.npz",
      "artifacts/phase21/phase21-train-96ef876ea541f2dbc5/checkpoint.pkl",
      "artifacts/phase21/phase21-train-96ef876ea541f2dbc5/predictions.npz",
      "artifacts/phase21/phase21-train-9e02badc05983d31a6/checkpoint.pkl",
      "artifacts/phase21/phase21-train-9e02badc05983d31a6/predictions.npz",
      "artifacts/phase21/phase21-train-a8c65557d9e7f97fa2/checkpoint.pkl",
      "artifacts/phase21/phase21-train-a8c65557d9e7f97fa2/predictions.npz",
      "artifacts/phase21/phase21-train-ada733d106e58b9c77/checkpoint.pt",
      "artifacts/phase21/phase21-train-ada733d106e58b9c77/predictions.npz",
      "artifacts/phase21/phase21-train-b4e90f6fecc9ffdd2a/checkpoint.pt",
      "artifacts/phase21/phase21-train-b4e90f6fecc9ffdd2a/predictions.npz",
      "artifacts/phase21/phase21-train-b69b049bdc229c1f4c/checkpoint.pkl",
      "artifacts/phase21/phase21-train-b69b049bdc229c1f4c/predictions.npz",
      "artifacts/phase21/phase21-train-c8bcd5bf38e6342a77/checkpoint.pkl",
      "artifacts/phase21/phase21-train-c8bcd5bf38e6342a77/predictions.npz",
      "artifacts/phase21/phase21-train-c9397a9e88c2f29e19/checkpoint.pkl",
      "artifacts/phase21/phase21-train-c9397a9e88c2f29e19/predictions.npz",
      "artifacts/phase21/phase21-train-cd82c4c3e4bc61b42e/checkpoint.pt",
      "artifacts/phase21/phase21-train-cd82c4c3e4bc61b42e/predictions.npz",
      "artifacts/phase21/phase21-train-dc8b02dc4714b01e78/checkpoint.pt",
      "artifacts/phase21/phase21-train-dc8b02dc4714b01e78/predictions.npz",
      "artifacts/phase21/phase21-train-e06f990ef2f0d7f90e/checkpoint.pt",
      "artifacts/phase21/phase21-train-e06f990ef2f0d7f90e/predictions.npz",
      "artifacts/phase21/phase21-train-e0c47e00adda67f3c4/checkpoint.pt",
      "artifacts/phase21/phase21-train-e0c47e00adda67f3c4/predictions.npz",
      "artifacts/phase21/phase21-train-e7295b9bdbe344fe34/checkpoint.pt",
      "artifacts/phase21/phase21-train-e7295b9bdbe344fe34/predictions.npz",
      "artifacts/phase21/phase21-train-f29c91cae412fc931f/checkpoint.pt",
      "artifacts/phase21/phase21-train-f29c91cae412fc931f/predictions.npz",
      "artifacts/phase22/phase22-072f086960bd45a573b2/checkpoint.pt",
      "artifacts/phase22/phase22-072f086960bd45a573b2/predictions.npz",
      "artifacts/phase22/phase22-072f086960bd45a573b2/subgraph.npz",
      "artifacts/phase22/phase22-0959484f443491644192/checkpoint.pt",
      "artifacts/phase22/phase22-0959484f443491644192/predictions.npz",
      "artifacts/phase22/phase22-0959484f443491644192/pretrained.pt",
      "artifacts/phase22/phase22-0d88ea6b1a81affd813d/checkpoint.pt",
      "artifacts/phase22/phase22-0d88ea6b1a81affd813d/predictions.npz",
      "artifacts/phase22/phase22-139e225e1d059841a7e6/checkpoint.pt",
      "artifacts/phase22/phase22-139e225e1d059841a7e6/predictions.npz",
      "artifacts/phase22/phase22-139e225e1d059841a7e6/subgraph.npz",
      "artifacts/phase22/phase22-153e671b45a9f6399a0e/checkpoint.pt",
      "artifacts/phase22/phase22-153e671b45a9f6399a0e/predictions.npz",
      "artifacts/phase22/phase22-153e671b45a9f6399a0e/subgraph.npz",
      "artifacts/phase22/phase22-1c91e45aab22bcf86987/checkpoint.pt",
      "artifacts/phase22/phase22-1c91e45aab22bcf86987/predictions.npz",
      "artifacts/phase22/phase22-1c91e45aab22bcf86987/subgraph.npz",
      "artifacts/phase22/phase22-1d4bec6d5a9997f72f36/checkpoint.pt",
      "artifacts/phase22/phase22-1d4bec6d5a9997f72f36/predictions.npz",
      "artifacts/phase22/phase22-1e28d85968ffbe145fb5/checkpoint.pt",
      "artifacts/phase22/phase22-1e28d85968ffbe145fb5/predictions.npz",
      "artifacts/phase22/phase22-1e28d85968ffbe145fb5/subgraph.npz",
      "artifacts/phase22/phase22-221755088a33432a0f0c/checkpoint.pt",
      "artifacts/phase22/phase22-221755088a33432a0f0c/predictions.npz",
      "artifacts/phase22/phase22-22e512999e2812d31b59/checkpoint.pt",
      "artifacts/phase22/phase22-22e512999e2812d31b59/predictions.npz",
      "artifacts/phase22/phase22-22e512999e2812d31b59/subgraph.npz",
      "artifacts/phase22/phase22-29cbbd474616459f2b7b/checkpoint.pt",
      "artifacts/phase22/phase22-29cbbd474616459f2b7b/predictions.npz",
      "artifacts/phase22/phase22-31f205858071b7182608/checkpoint.pt",
      "artifacts/phase22/phase22-31f205858071b7182608/predictions.npz",
      "artifacts/phase22/phase22-32b0b53018e55fe5ed72/checkpoint.pt",
      "artifacts/phase22/phase22-32b0b53018e55fe5ed72/predictions.npz",
      "artifacts/phase22/phase22-383a985c763beb8d4df9/checkpoint.pt",
      "artifacts/phase22/phase22-383a985c763beb8d4df9/predictions.npz",
      "artifacts/phase22/phase22-383a985c763beb8d4df9/subgraph.npz",
      "artifacts/phase22/phase22-3b0d0d1dd790bbb28e01/checkpoint.pt",
      "artifacts/phase22/phase22-3b0d0d1dd790bbb28e01/predictions.npz",
      "artifacts/phase22/phase22-3b0d0d1dd790bbb28e01/subgraph.npz",
      "artifacts/phase22/phase22-42ba927ac2d0174cf8fd/checkpoint.pt",
      "artifacts/phase22/phase22-42ba927ac2d0174cf8fd/predictions.npz",
      "artifacts/phase22/phase22-42ba927ac2d0174cf8fd/subgraph.npz",
      "artifacts/phase22/phase22-42d5ecc2723b2795dfe3/checkpoint.pt",
      "artifacts/phase22/phase22-42d5ecc2723b2795dfe3/predictions.npz",
      "artifacts/phase22/phase22-42d5ecc2723b2795dfe3/subgraph.npz",
      "artifacts/phase22/phase22-45a48f25a57a0301647d/checkpoint.pt",
      "artifacts/phase22/phase22-45a48f25a57a0301647d/predictions.npz",
      "artifacts/phase22/phase22-4959ea1bb4a39a80b938/checkpoint.pt",
      "artifacts/phase22/phase22-4959ea1bb4a39a80b938/predictions.npz",
      "artifacts/phase22/phase22-49c01d939445741229a1/predictions.npz",
      "artifacts/phase22/phase22-49c01d939445741229a1/subgraph.npz",
      "artifacts/phase22/phase22-4dc8c2075ebedfaa61f5/checkpoint.pt",
      "artifacts/phase22/phase22-4dc8c2075ebedfaa61f5/predictions.npz",
      "artifacts/phase22/phase22-4dc8c2075ebedfaa61f5/subgraph.npz",
      "artifacts/phase22/phase22-53fab967f7decb547398/checkpoint.pt",
      "artifacts/phase22/phase22-53fab967f7decb547398/predictions.npz",
      "artifacts/phase22/phase22-53fab967f7decb547398/subgraph.npz",
      "artifacts/phase22/phase22-5790cd1c5e8b808cc66d/checkpoint.pt",
      "artifacts/phase22/phase22-5790cd1c5e8b808cc66d/predictions.npz",
      "artifacts/phase22/phase22-5790cd1c5e8b808cc66d/subgraph.npz",
      "artifacts/phase22/phase22-5a94d068d95afc0854f2/checkpoint.pt",
      "artifacts/phase22/phase22-5a94d068d95afc0854f2/predictions.npz",
      "artifacts/phase22/phase22-5a94d068d95afc0854f2/subgraph.npz",
      "artifacts/phase22/phase22-5e3e9c511deb46616b11/checkpoint.pt",
      "artifacts/phase22/phase22-5e3e9c511deb46616b11/predictions.npz",
      "artifacts/phase22/phase22-5e3e9c511deb46616b11/subgraph.npz",
      "artifacts/phase22/phase22-67c4e6f51696ffc31ba0/checkpoint.pt",
      "artifacts/phase22/phase22-67c4e6f51696ffc31ba0/predictions.npz",
      "artifacts/phase22/phase22-67c4e6f51696ffc31ba0/subgraph.npz",
      "artifacts/phase22/phase22-6913ed78e028171e04d5/checkpoint.pt",
      "artifacts/phase22/phase22-6913ed78e028171e04d5/predictions.npz",
      "artifacts/phase22/phase22-6a8891bdb36783c83311/checkpoint.pt",
      "artifacts/phase22/phase22-6a8891bdb36783c83311/predictions.npz",
      "artifacts/phase22/phase22-6a8891bdb36783c83311/subgraph.npz",
      "artifacts/phase22/phase22-718511366b8cdaf8e1c9/checkpoint.pt",
      "artifacts/phase22/phase22-718511366b8cdaf8e1c9/predictions.npz",
      "artifacts/phase22/phase22-75088370bcb567cea152/checkpoint.pt",
      "artifacts/phase22/phase22-75088370bcb567cea152/predictions.npz",
      "artifacts/phase22/phase22-75088370bcb567cea152/subgraph.npz",
      "artifacts/phase22/phase22-7ce2726557490796de87/checkpoint.pt",
      "artifacts/phase22/phase22-7ce2726557490796de87/predictions.npz",
      "artifacts/phase22/phase22-7d21cdb9598765260e8a/checkpoint.pt",
      "artifacts/phase22/phase22-7d21cdb9598765260e8a/predictions.npz",
      "artifacts/phase22/phase22-8c55ecec1983705f5a9f/checkpoint.pt",
      "artifacts/phase22/phase22-8c55ecec1983705f5a9f/predictions.npz",
      "artifacts/phase22/phase22-90a893e64880b86570f1/checkpoint.pt",
      "artifacts/phase22/phase22-90a893e64880b86570f1/predictions.npz",
      "artifacts/phase22/phase22-90a893e64880b86570f1/subgraph.npz",
      "artifacts/phase22/phase22-960e4134ffd73371802d/checkpoint.pt",
      "artifacts/phase22/phase22-960e4134ffd73371802d/predictions.npz",
      "artifacts/phase22/phase22-960e4134ffd73371802d/subgraph.npz",
      "artifacts/phase22/phase22-9a80eddd6bddc8bcdf8f/checkpoint.pt",
      "artifacts/phase22/phase22-9a80eddd6bddc8bcdf8f/predictions.npz",
      "artifacts/phase22/phase22-9ce1c28999e116b2db81/checkpoint.pt",
      "artifacts/phase22/phase22-9ce1c28999e116b2db81/predictions.npz",
      "artifacts/phase22/phase22-9df5b9e943abc76dc2a8/checkpoint.pt",
      "artifacts/phase22/phase22-9df5b9e943abc76dc2a8/predictions.npz",
      "artifacts/phase22/phase22-9df5b9e943abc76dc2a8/subgraph.npz",
      "artifacts/phase22/phase22-a6c8cd6e2fae7160b774/checkpoint.pt",
      "artifacts/phase22/phase22-a6c8cd6e2fae7160b774/predictions.npz",
      "artifacts/phase22/phase22-a6c8cd6e2fae7160b774/pretrained.pt",
      "artifacts/phase22/phase22-a7381ca3c479f16d893c/checkpoint.pt",
      "artifacts/phase22/phase22-a7381ca3c479f16d893c/predictions.npz",
      "artifacts/phase22/phase22-a7381ca3c479f16d893c/subgraph.npz",
      "artifacts/phase22/phase22-a7e0c08d558de2588fda/checkpoint.pt",
      "artifacts/phase22/phase22-a7e0c08d558de2588fda/predictions.npz",
      "artifacts/phase22/phase22-a7e0c08d558de2588fda/pretrained.pt",
      "artifacts/phase22/phase22-b138467088c1e8060d2d/checkpoint.pt",
      "artifacts/phase22/phase22-b138467088c1e8060d2d/predictions.npz",
      "artifacts/phase22/phase22-b1644b0238432ab104e8/checkpoint.pt",
      "artifacts/phase22/phase22-b1644b0238432ab104e8/predictions.npz",
      "artifacts/phase22/phase22-b1644b0238432ab104e8/subgraph.npz",
      "artifacts/phase22/phase22-b7ed0a62c52b64973177/checkpoint.pt",
      "artifacts/phase22/phase22-b7ed0a62c52b64973177/predictions.npz",
      "artifacts/phase22/phase22-b7ed0a62c52b64973177/subgraph.npz",
      "artifacts/phase22/phase22-c390c5ecc640742c9b1e/checkpoint.pt",
      "artifacts/phase22/phase22-c390c5ecc640742c9b1e/predictions.npz",
      "artifacts/phase22/phase22-c8688d71744ba440a1d5/checkpoint.pt",
      "artifacts/phase22/phase22-c8688d71744ba440a1d5/predictions.npz",
      "artifacts/phase22/phase22-c8688d71744ba440a1d5/subgraph.npz",
      "artifacts/phase22/phase22-c89eeac11caf7b5c0890/checkpoint.pt",
      "artifacts/phase22/phase22-c89eeac11caf7b5c0890/predictions.npz",
      "artifacts/phase22/phase22-c93c561734176014be85/checkpoint.pt",
      "artifacts/phase22/phase22-c93c561734176014be85/predictions.npz",
      "artifacts/phase22/phase22-ca8ef5363c484226af9e/checkpoint.pt",
      "artifacts/phase22/phase22-ca8ef5363c484226af9e/predictions.npz",
      "artifacts/phase22/phase22-caeda6c288f78bd1c5cb/checkpoint.pt",
      "artifacts/phase22/phase22-caeda6c288f78bd1c5cb/predictions.npz",
      "artifacts/phase22/phase22-ce960c3af5d2f9bc2769/checkpoint.pt",
      "artifacts/phase22/phase22-ce960c3af5d2f9bc2769/predictions.npz",
      "artifacts/phase22/phase22-cf5531de5eb8581e63b4/checkpoint.pt",
      "artifacts/phase22/phase22-cf5531de5eb8581e63b4/predictions.npz",
      "artifacts/phase22/phase22-cf5531de5eb8581e63b4/subgraph.npz",
      "artifacts/phase22/phase22-dd6a866cce859b9abc10/checkpoint.pt",
      "artifacts/phase22/phase22-dd6a866cce859b9abc10/predictions.npz",
      "artifacts/phase22/phase22-dd6a866cce859b9abc10/subgraph.npz",
      "artifacts/phase22/phase22-e3711a8bd25802b48256/checkpoint.pt",
      "artifacts/phase22/phase22-e3711a8bd25802b48256/predictions.npz",
      "artifacts/phase22/phase22-e3711a8bd25802b48256/subgraph.npz",
      "artifacts/phase22/phase22-e3e9e7c43735183ae942/predictions.npz",
      "artifacts/phase22/phase22-e3e9e7c43735183ae942/subgraph.npz",
      "artifacts/phase22/phase22-e624ad9d388a068e1f30/checkpoint.pt",
      "artifacts/phase22/phase22-e624ad9d388a068e1f30/predictions.npz",
      "artifacts/phase22/phase22-e624ad9d388a068e1f30/subgraph.npz",
      "artifacts/phase22/phase22-e889fb1edf19d5defb83/checkpoint.pt",
      "artifacts/phase22/phase22-e889fb1edf19d5defb83/predictions.npz",
      "artifacts/phase22/phase22-e889fb1edf19d5defb83/pretrained.pt",
      "artifacts/phase22/phase22-e9a71c171f56cf290254/checkpoint.pt",
      "artifacts/phase22/phase22-e9a71c171f56cf290254/predictions.npz",
      "artifacts/phase22/phase22-f1bab3dfbf9541eb72e4/checkpoint.pt",
      "artifacts/phase22/phase22-f1bab3dfbf9541eb72e4/predictions.npz",
      "artifacts/phase22/phase22-f31057d5c392b8950565/checkpoint.pt",
      "artifacts/phase22/phase22-f31057d5c392b8950565/predictions.npz",
      "artifacts/phase22/phase22-f31057d5c392b8950565/subgraph.npz",
      "artifacts/phase22/phase22-fb39aac0f6f333b9e12c/checkpoint.pt",
      "artifacts/phase22/phase22-fb39aac0f6f333b9e12c/predictions.npz",
      "artifacts/phase22/phase22-fb39aac0f6f333b9e12c/subgraph.npz",
      "artifacts/phase22/phase22-feb4064b69e1ea1b62e6/checkpoint.pt",
      "artifacts/phase22/phase22-feb4064b69e1ea1b62e6/predictions.npz",
      "artifacts/phase22/phase22-feb4064b69e1ea1b62e6/subgraph.npz",
      "artifacts/phase22/phase22-ff18cfe82e692798758c/predictions.npz",
      "artifacts/phase22/phase22-ff18cfe82e692798758c/subgraph.npz",
      "artifacts/phase5/phase5-full-gat-amlsim_stratified_random_v1-s42-14b3f72af8/best.pt",
      "artifacts/phase5/phase5-full-gat-amlsim_stratified_random_v1-s42-14b3f72af8/predictions.npz",
      "artifacts/phase5/phase5-full-gat-amlsim_temporal_v1-s42-ac5ba80e69/best.pt",
      "artifacts/phase5/phase5-full-gat-amlsim_temporal_v1-s42-ac5ba80e69/predictions.npz",
      "artifacts/phase5/phase5-full-gcn-amlsim_stratified_random_v1-s42-85a53a9fe6/best.pt",
      "artifacts/phase5/phase5-full-gcn-amlsim_stratified_random_v1-s42-85a53a9fe6/predictions.npz",
      "artifacts/phase5/phase5-full-gcn-amlsim_temporal_v1-s42-5e80688d37/best.pt",
      "artifacts/phase5/phase5-full-gcn-amlsim_temporal_v1-s42-5e80688d37/predictions.npz",
      "artifacts/phase5/phase5-full-gin-amlsim_stratified_random_v1-s42-9aa955cae8/best.pt",
      "artifacts/phase5/phase5-full-gin-amlsim_stratified_random_v1-s42-9aa955cae8/predictions.npz",
      "artifacts/phase5/phase5-full-gin-amlsim_temporal_v1-s42-e27c0e63f0/best.pt",
      "artifacts/phase5/phase5-full-gin-amlsim_temporal_v1-s42-e27c0e63f0/predictions.npz",
      "artifacts/phase5/phase5-full-graphsage-amlsim_stratified_random_v1-s42-efc7e4887b/best.pt",
      "artifacts/phase5/phase5-full-graphsage-amlsim_stratified_random_v1-s42-efc7e4887b/predictions.npz",
      "artifacts/phase5/phase5-full-graphsage-amlsim_temporal_v1-s42-455449a6c4/best.pt",
      "artifacts/phase5/phase5-full-graphsage-amlsim_temporal_v1-s42-455449a6c4/predictions.npz",
      "artifacts/phase5/phase5-full-skip_gcn-amlsim_stratified_random_v1-s42-388a8101d6/best.pt",
      "artifacts/phase5/phase5-full-skip_gcn-amlsim_stratified_random_v1-s42-388a8101d6/predictions.npz",
      "artifacts/phase5/phase5-full-skip_gcn-amlsim_temporal_v1-s42-014c055447/best.pt",
      "artifacts/phase5/phase5-full-skip_gcn-amlsim_temporal_v1-s42-014c055447/predictions.npz",
      "artifacts/phase6/phase6-full-contrastive_temporal-amlsim_stratified_random_v1-s42-8157a8f681/best.pt",
      "artifacts/phase6/phase6-full-contrastive_temporal-amlsim_stratified_random_v1-s42-8157a8f681/predictions.npz",
      "artifacts/phase6/phase6-full-contrastive_temporal-amlsim_temporal_v1-s42-bc09a33bd1/best.pt",
      "artifacts/phase6/phase6-full-contrastive_temporal-amlsim_temporal_v1-s42-bc09a33bd1/predictions.npz",
      "artifacts/phase6/phase6-full-temporal_gnn-amlsim_stratified_random_v1-s42-d4a39391df/best.pt",
      "artifacts/phase6/phase6-full-temporal_gnn-amlsim_stratified_random_v1-s42-d4a39391df/predictions.npz",
      "artifacts/phase6/phase6-full-temporal_gnn-amlsim_temporal_v1-s42-0f790e78d8/best.pt",
      "artifacts/phase6/phase6-full-temporal_gnn-amlsim_temporal_v1-s42-0f790e78d8/predictions.npz",
      "artifacts/phase6/phase6-full-temporal_transformer-amlsim_stratified_random_v1-s42-1bd79384bb/best.pt",
      "artifacts/phase6/phase6-full-temporal_transformer-amlsim_stratified_random_v1-s42-1bd79384bb/predictions.npz",
      "artifacts/phase6/phase6-full-temporal_transformer-amlsim_temporal_v1-s42-34bfedea4b/best.pt",
      "artifacts/phase6/phase6-full-temporal_transformer-amlsim_temporal_v1-s42-34bfedea4b/predictions.npz",
      "artifacts/phase6/phase6-full-wavelet_temporal-amlsim_stratified_random_v1-s42-bb29ec1c7f/best.pt",
      "artifacts/phase6/phase6-full-wavelet_temporal-amlsim_stratified_random_v1-s42-bb29ec1c7f/predictions.npz",
      "artifacts/phase6/phase6-full-wavelet_temporal-amlsim_temporal_v1-s42-af12816329/best.pt",
      "artifacts/phase6/phase6-full-wavelet_temporal-amlsim_temporal_v1-s42-af12816329/predictions.npz",
      "artifacts/phase7/phase7-canonical-full-cetra_motif-amlsim_temporal_v1-s42-902d221d33/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-asymmetric_focal-amlsim_temporal_v1-s42-bc6485ce93/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-causal_augmentation-amlsim_temporal_v1-s42-b320e9c875/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-cetra_rare-amlsim_temporal_v1-s42-5e3e9b71d1/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-effective_number_bce-amlsim_temporal_v1-s42-0f53406e37/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-focal-amlsim_temporal_v1-s42-d720a4c340/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-graph_transmote_adapted-amlsim_temporal_v1-s42-e0ae4dcc89/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-inverse_frequency_bce-amlsim_temporal_v1-s42-44104a0ecc/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-smote-amlsim_temporal_v1-s42-3080f3c4b1/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-smote_tomek-amlsim_temporal_v1-s42-944934b718/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-weighted_bce-amlsim_temporal_v1-s42-76a10c7ce9/checkpoint.pt",
      "data/investigations/phase19-provisional-v1-locked/p15-169f6aa4a74eb652c66cfa18/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-23d296c31bd78627efd1cf48/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-25ed4ea719306baf4162d7a3/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-2c2968e36fda3a690839f8ab/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-3368337da0f8f6eb3ab11668/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-48b60a4bce37d7c027914883/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-53dc16809749d6c2c17619cc/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-5628e81ce1276f3da6d200f1/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-58e9bae77946665f85e341d3/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-603089fff10c836ac3097a6b/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-622416b04c925d086cb70785/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-772f2f693a81583f38fe9e5a/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-7c3394e0389b5f8a26c8adc3/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-8c88a2da2c1ba5b7a87e636d/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-8f912024723fdab729b60415/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-bfe50473abf52819ebc96beb/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-d33ba5c661f3a21165f549f8/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-fdd52edd924573624b74dd98/package.json",
      "data/prepared/amlsim/account_attributes.json",
      "data/prepared/amlsim/alert_typologies.json",
      "data/prepared/amlsim/manifest.json",
      "data/prepared/amlsim/transactions.npz",
      "data/prepared/elliptic/manifest.json",
      "data/prepared/elliptic/transaction_view.npz",
      "data/prepared/ethereum_fraud/account_view.npz",
      "data/prepared/ethereum_fraud/manifest.json"
    ],
    "missing": [],
    "mismatched": []
  },
  "local_state": "AVAILABLE_PARENTS_VERIFIED",
  "PUBLICATION_ARTIFACTS_READY": true,
  "FULL_SCIENTIFIC_EVIDENCE_COMPLETE": false,
  "phase24_audit": false
}
```

## Receipt 15

Command: `.\.venv\Scripts\python.exe scripts/render_master_plan.py`

Exit: `0`; duration: `0.4433448000054341`; classification: `ACTUAL_RESULT`.

```text
Rendered 200 tasks to docs\master_execution_plan.md.
```

## Receipt 16

Command: `.\.venv\Scripts\python.exe scripts/report_phase23.py`

Exit: `0`; duration: `0.542996200005291`; classification: `ACTUAL_RESULT`.

```text

```

## Receipt 17

Command: `.\.venv\Scripts\python.exe -m pytest tests/test_phase23.py -q`

Exit: `0`; duration: `9.424109699990368`; classification: `ACTUAL_RESULT`.

```text
...........                                                              [100%]
11 passed in 6.57s
```

## Receipt 18

Command: `.\.venv\Scripts\python.exe scripts/validate_master_plan.py`

Exit: `0`; duration: `0.5326390999834985`; classification: `ACTUAL_RESULT`.

```text
Master plan valid: P001-P200 exactly once; 24 phases; references and artifacts resolve.
```

## Receipt 19

Command: `.\.venv\Scripts\python.exe scripts/render_master_plan.py --check`

Exit: `0`; duration: `0.48991520001436584`; classification: `ACTUAL_RESULT`.

```text
Generated master documentation matches the YAML ledger.
```

## Receipt 20

Command: `.\.venv\Scripts\python.exe scripts/validate_dataset_registry.py`

Exit: `0`; duration: `0.19122569999308325`; classification: `ACTUAL_RESULT`.

```text
Dataset registry valid: all 11 sources, access/licence states, dedicated adapters and cards are explicit; no acquisition is claimed.
```

## Receipt 21

Command: `.\.venv\Scripts\python.exe scripts/validate_evidence_matrix.py`

Exit: `0`; duration: `0.1771567999967374`; classification: `ACTUAL_RESULT`.

```text
Evidence matrix valid: P1-P26 and S1 present; third-party PDF exclusion policy verified; local source and duplicate hashes verified where files are lawfully present.
```

## Receipt 22

Command: `.\.venv\Scripts\python.exe scripts/validate_phase21.py`

Exit: `1`; duration: `22.17403940000804`; classification: `HISTORICAL_CHECKSUM_GUARD_EXPECTED_FAILURE`.

```text
Traceback (most recent call last):
  File "D:\Capstone\scripts\validate_phase21.py", line 30, in <module>
    main()
  File "D:\Capstone\scripts\validate_phase21.py", line 19, in main
    validate(
  File "D:\Capstone\src\cetra_aml\evaluation\phase21\validation.py", line 52, in validate
    check_binding(a, root)
  File "D:\Capstone\src\cetra_aml\evaluation\phase21\contracts.py", line 62, in check_binding
    raise ValueError(f"artifact binding mismatch: {value['path']}")
ValueError: artifact binding mismatch: tests/test_registries_and_hygiene.py
```

## Receipt 23

Command: `.\.venv\Scripts\python.exe scripts/validate_phase22.py`

Exit: `1`; duration: `3.7816292000061367`; classification: `LEGACY_PROGRESSION_GUARD_EXPECTED_FAILURE`.

```text
Traceback (most recent call last):
  File "D:\Capstone\scripts\validate_phase22.py", line 33, in <module>
    main()
  File "D:\Capstone\scripts\validate_phase22.py", line 22, in main
    validate(
  File "D:\Capstone\src\cetra_aml\evaluation\phase22\validation.py", line 41, in validate
    raise ValueError("OUT_OF_SCOPE_LEDGER_MUTATION")
ValueError: OUT_OF_SCOPE_LEDGER_MUTATION
```

## Receipt 24

Command: `.\.venv\Scripts\python.exe scripts/run_phase23.py --all`

Exit: `0`; duration: `5.918104200012749`; classification: `ACTUAL_RESULT`.

```text
{
  "schema_version": "1.0.0",
  "decision": "PUBLICATION-PATH-1",
  "decision_name": "PUBLICATION_ARTIFACTS_AND_REPRO_PACKAGE_READY_WITH_SCIENTIFIC_BLOCKERS_DISCLOSED",
  "CORE_RESEARCH_RESULTS_READY_FOR_PUBLICATION_ARTIFACTS": true,
  "FULL_PROJECT_SCIENTIFIC_READY": false,
  "PUBLICATION_ARTIFACTS_READY": true,
  "FULL_SCIENTIFIC_EVIDENCE_COMPLETE": false,
  "protocol_fingerprint": "4c5b501d40f6cad6405281c0958b893608aae974ce2efe2896d95ae90baf7675",
  "table_count": 16,
  "figure_count": 10,
  "model_card_count": 60,
  "dataset_card_count": 11,
  "corpus_card_count": 1,
  "failure_kinds": {
    "SCIENTIFIC_FAILURE": 75,
    "ENGINEERING_BLOCKER": 19,
    "SCIENTIFIC_CONTEXT": 8
  },
  "manual_numeric_values": 0,
  "claim_count": 23,
  "mapped_claims": 23,
  "unmapped_claims": [],
  "task_statuses": {
    "P186": "complete",
    "P187": "complete",
    "P188": "complete",
    "P189": "complete",
    "P190": "complete",
    "P191": "complete",
    "P192": "complete",
    "P193": "complete"
  },
  "phase24_executed": false,
  "readiness_basis": "Subject to strict independent regeneration validator passing; publication readiness does not complete upstream science",
  "firewall": {
    "new_training": false,
    "new_predictive_inference": false,
    "new_retrieval": false,
    "LLM_generation": false,
    "SHAP": false,
    "calibration_fitting": false,
    "bootstrap": false,
    "statistical_testing": false,
    "new_robustness_experiments": false,
    "phase16_partial_labels_accessed": false,
    "manual_numeric_table_entry": false,
    "manual_numeric_figure_entry": false,
    "blocked_metrics_zero_filled": false,
    "negative_results_omitted": false,
    "rights_states_upgraded_without_evidence": false,
    "Phase24_tasks_executed": false
  }
}
```

## Receipt 25

Command: `.\.venv\Scripts\python.exe -m ruff format --check src tests scripts`

Exit: `0`; duration: `0.5181433000252582`; classification: `ACTUAL_RESULT`.

```text
293 files already formatted
```

## Receipt 26

Command: `.\.venv\Scripts\python.exe -m ruff check src tests scripts`

Exit: `0`; duration: `0.3931694999919273`; classification: `ACTUAL_RESULT`.

```text
All checks passed!
```

## Receipt 27

Command: `.\.venv\Scripts\python.exe -m mypy src`

Exit: `0`; duration: `72.96281549998093`; classification: `ACTUAL_RESULT`.

```text
Success: no issues found in 169 source files
```

## Receipt 28

Command: `.\.venv\Scripts\python.exe -m pytest tests/test_phase23.py -q`

Exit: `0`; duration: `13.150415699987207`; classification: `ACTUAL_RESULT`.

```text
...........                                                              [100%]
11 passed in 9.60s
```

## Receipt 29

Command: `.\.venv\Scripts\python.exe scripts/run_phase23.py --all`

Exit: `0`; duration: `3.9409986000100616`; classification: `ACTUAL_RESULT`.

```text
{
  "schema_version": "1.0.0",
  "decision": "PUBLICATION-PATH-1",
  "decision_name": "PUBLICATION_ARTIFACTS_AND_REPRO_PACKAGE_READY_WITH_SCIENTIFIC_BLOCKERS_DISCLOSED",
  "CORE_RESEARCH_RESULTS_READY_FOR_PUBLICATION_ARTIFACTS": true,
  "FULL_PROJECT_SCIENTIFIC_READY": false,
  "PUBLICATION_ARTIFACTS_READY": true,
  "FULL_SCIENTIFIC_EVIDENCE_COMPLETE": false,
  "protocol_fingerprint": "4c5b501d40f6cad6405281c0958b893608aae974ce2efe2896d95ae90baf7675",
  "table_count": 16,
  "figure_count": 10,
  "model_card_count": 60,
  "dataset_card_count": 11,
  "corpus_card_count": 1,
  "failure_kinds": {
    "SCIENTIFIC_FAILURE": 75,
    "ENGINEERING_BLOCKER": 19,
    "SCIENTIFIC_CONTEXT": 8
  },
  "manual_numeric_values": 0,
  "claim_count": 23,
  "mapped_claims": 23,
  "unmapped_claims": [],
  "task_statuses": {
    "P186": "complete",
    "P187": "complete",
    "P188": "complete",
    "P189": "complete",
    "P190": "complete",
    "P191": "complete",
    "P192": "complete",
    "P193": "complete"
  },
  "phase24_executed": false,
  "readiness_basis": "Subject to strict independent regeneration validator passing; publication readiness does not complete upstream science",
  "firewall": {
    "new_training": false,
    "new_predictive_inference": false,
    "new_retrieval": false,
    "LLM_generation": false,
    "SHAP": false,
    "calibration_fitting": false,
    "bootstrap": false,
    "statistical_testing": false,
    "new_robustness_experiments": false,
    "phase16_partial_labels_accessed": false,
    "manual_numeric_table_entry": false,
    "manual_numeric_figure_entry": false,
    "blocked_metrics_zero_filled": false,
    "negative_results_omitted": false,
    "rights_states_upgraded_without_evidence": false,
    "Phase24_tasks_executed": false
  }
}
```

## Receipt 30

Command: `.\.venv\Scripts\python.exe -m pytest tests/test_registries_and_hygiene.py tests/test_phase23.py -q`

Exit: `0`; duration: `29.58020209998358`; classification: `ACTUAL_RESULT`.

```text
..............                                                           [100%]
14 passed in 28.03s
```

## Receipt 31

Command: `.\.venv\Scripts\python.exe scripts/run_phase23.py --check`

Exit: `0`; duration: `3.796541099989554`; classification: `ACTUAL_RESULT`.

```text
{
  "schema_version": "1.0.0",
  "status": "PASS",
  "errors": [],
  "checked_outputs": 370,
  "local_parents": {
    "verified": [],
    "missing": [],
    "mismatched": []
  },
  "local_state": "NOT_CHECKED",
  "PUBLICATION_ARTIFACTS_READY": true,
  "FULL_SCIENTIFIC_EVIDENCE_COMPLETE": false,
  "phase24_audit": false
}
```

## Receipt 32

Command: `.\.venv\Scripts\python.exe scripts/validate_phase23.py`

Exit: `0`; duration: `2.9774024999933317`; classification: `ACTUAL_RESULT`.

```text
{
  "schema_version": "1.0.0",
  "status": "PASS",
  "errors": [],
  "checked_outputs": 370,
  "local_parents": {
    "verified": [],
    "missing": [],
    "mismatched": []
  },
  "local_state": "NOT_CHECKED",
  "PUBLICATION_ARTIFACTS_READY": true,
  "FULL_SCIENTIFIC_EVIDENCE_COMPLETE": false,
  "phase24_audit": false
}
```

## Receipt 33

Command: `.\.venv\Scripts\python.exe scripts/validate_phase23.py --require-publication-assets-ready`

Exit: `0`; duration: `3.0491068999981508`; classification: `ACTUAL_RESULT`.

```text
{
  "schema_version": "1.0.0",
  "status": "PASS",
  "errors": [],
  "checked_outputs": 370,
  "local_parents": {
    "verified": [],
    "missing": [],
    "mismatched": []
  },
  "local_state": "NOT_CHECKED",
  "PUBLICATION_ARTIFACTS_READY": true,
  "FULL_SCIENTIFIC_EVIDENCE_COMPLETE": false,
  "phase24_audit": false
}
```

## Receipt 34

Command: `.\.venv\Scripts\python.exe scripts/validate_phase23.py --require-reproducibility-ready`

Exit: `0`; duration: `3.2293224000022747`; classification: `ACTUAL_RESULT`.

```text
{
  "schema_version": "1.0.0",
  "status": "PASS",
  "errors": [],
  "checked_outputs": 370,
  "local_parents": {
    "verified": [],
    "missing": [],
    "mismatched": []
  },
  "local_state": "NOT_CHECKED",
  "PUBLICATION_ARTIFACTS_READY": true,
  "FULL_SCIENTIFIC_EVIDENCE_COMPLETE": false,
  "phase24_audit": false
}
```

## Receipt 35

Command: `.\.venv\Scripts\python.exe scripts/validate_phase23.py --require-phase23-ready`

Exit: `0`; duration: `2.974749699991662`; classification: `ACTUAL_RESULT`.

```text
{
  "schema_version": "1.0.0",
  "status": "PASS",
  "errors": [],
  "checked_outputs": 370,
  "local_parents": {
    "verified": [],
    "missing": [],
    "mismatched": []
  },
  "local_state": "NOT_CHECKED",
  "PUBLICATION_ARTIFACTS_READY": true,
  "FULL_SCIENTIFIC_EVIDENCE_COMPLETE": false,
  "phase24_audit": false
}
```

## Receipt 36

Command: `.\.venv\Scripts\python.exe scripts/validate_reproducibility.py`

Exit: `0`; duration: `3.207092399999965`; classification: `ACTUAL_RESULT`.

```text
{
  "schema_version": "1.0.0",
  "status": "PASS",
  "errors": [],
  "checked_outputs": 370,
  "local_parents": {
    "verified": [],
    "missing": [],
    "mismatched": []
  },
  "local_state": "NOT_CHECKED",
  "PUBLICATION_ARTIFACTS_READY": true,
  "FULL_SCIENTIFIC_EVIDENCE_COMPLETE": false,
  "phase24_audit": false
}
```

## Receipt 37

Command: `.\.venv\Scripts\python.exe -m pytest tests/test_smoke_graph.py -q`

Exit: `0`; duration: `0.9967810999951325`; classification: `ACTUAL_RESULT`.

```text
...                                                                      [100%]
3 passed in 0.28s
```

## Receipt 38

Command: `git diff --check`

Exit: `0`; duration: `0.08975630000350066`; classification: `ACTUAL_RESULT`.

```text
warning: in the working copy of 'docs/master_execution_plan.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'docs/phase_21_report.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'docs/responsible_use.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'evaluation_registry/phase21_evidence.json', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'planning/master_work_breakdown.yaml', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'research_registry/source_audit.yaml', LF will be replaced by CRLF the next time Git touches it
```

## Receipt 39

Command: `.\.venv\Scripts\python.exe -m pytest -q`

Exit: `0`; duration: `168.8529234000016`; classification: `ACTUAL_RESULT`.

```text
........................................................................ [ 10%]
........................................................................ [ 21%]
........................................................................ [ 31%]
........................................................................ [ 42%]
........................................................................ [ 53%]
........................................................................ [ 63%]
.................................sss.................................... [ 74%]
........................................................................ [ 84%]
........................................................................ [ 95%]
..............................                                           [100%]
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
=========================== short test summary info ===========================
SKIPPED [2] tests\test_phase20_app.py:51: could not import 'plotly': No module named 'plotly'
SKIPPED [1] tests\test_phase20_app.py:160: could not import 'plotly': No module named 'plotly'
675 passed, 3 skipped, 4 warnings in 162.51s (0:02:42)
```

## Receipt 40

Command: `.\.venv\Scripts\python.exe scripts/validate_phase23.py --real-local`

Exit: `0`; duration: `15.678618300007656`; classification: `ACTUAL_RESULT`.

```text
{
  "schema_version": "1.0.0",
  "status": "PASS",
  "errors": [],
  "checked_outputs": 370,
  "local_parents": {
    "verified": [
      "artifacts/mda_b/mda-b-dev-elliptic-cetra_motif_elliptic-elliptic_stratified_random_v1-c0-s42-8c429ff4a5.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-cetra_motif_elliptic-elliptic_temporal_v1-c0-s42-61c2f1f5af.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-cetra_rare_adapted-elliptic_stratified_random_v1-c0-s42-dadc82dc86.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-cetra_rare_adapted-elliptic_temporal_v1-c0-s42-67f5f8b261.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-cetra_rare_frozen-elliptic_stratified_random_v1-c0-s42-7208c534f6.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-cetra_rare_frozen-elliptic_temporal_v1-c0-s42-1f09532235.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-feature_baseline-elliptic_stratified_random_v1-c1-s42-e731e17aaa.pkl",
      "artifacts/mda_b/mda-b-dev-elliptic-feature_baseline-elliptic_temporal_v1-c1-s42-4a49d2ca99.pkl",
      "artifacts/mda_b/mda-b-dev-elliptic-gat-elliptic_stratified_random_v1-c0-s42-0f18001fa4.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-gat-elliptic_temporal_v1-c0-s42-6a843d78a2.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-gcn-elliptic_stratified_random_v1-c0-s42-8546678dc2.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-gcn-elliptic_temporal_v1-c0-s42-eea7507cf6.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-graphsage-elliptic_stratified_random_v1-c0-s42-83ebc4fa7d.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-graphsage-elliptic_temporal_v1-c0-s42-cd2c909231.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-temporal_gnn-elliptic_stratified_random_v1-c0-s42-f4b4722639.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-temporal_gnn-elliptic_temporal_v1-c0-s42-e5a660d2d9.pt",
      "artifacts/mda_b/mda-b-dev-elliptic_plus_plus-feature_baseline-elliptic_plus_plus_stratified_random_v1-c1-s42-06743aff2b.pkl",
      "artifacts/mda_b/mda-b-dev-elliptic_plus_plus-feature_baseline-elliptic_plus_plus_temporal_v1-c1-s42-6890048e7c.pkl",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-cetra_motif_elliptic-elliptic_stratified_random_v1-8c429ff4a57b-c24e41e4.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-cetra_motif_elliptic-elliptic_temporal_v1-61c2f1f5af31-75c298d6.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-cetra_rare_adapted-elliptic_stratified_random_v1-dadc82dc86e8-4b231d42.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-cetra_rare_adapted-elliptic_temporal_v1-67f5f8b26161-290a3caf.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-cetra_rare_frozen-elliptic_stratified_random_v1-7208c534f6f5-b6558fce.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-cetra_rare_frozen-elliptic_temporal_v1-1f0953223587-f1d402ee.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-feature_baseline-elliptic_stratified_random_v1-e731e17aaa96-ed4f991d.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-feature_baseline-elliptic_temporal_v1-4a49d2ca9969-3311971f.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-gat-elliptic_stratified_random_v1-0f18001fa40e-00a52cd4.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-gat-elliptic_temporal_v1-6a843d78a287-fc3a179f.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-gcn-elliptic_stratified_random_v1-8546678dc2b8-6af9d69e.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-gcn-elliptic_temporal_v1-eea7507cf63d-31165e55.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-graphsage-elliptic_stratified_random_v1-83ebc4fa7d5e-0b63c4c5.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-graphsage-elliptic_temporal_v1-cd2c909231dc-9c6a2ae4.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-temporal_gnn-elliptic_stratified_random_v1-f4b472263923-77e0d9f5.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-temporal_gnn-elliptic_temporal_v1-e5a660d2d9aa-0f147dc7.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic_plus_plus-feature_baseline-elliptic_plus_plus_stratified_random_v1-06743aff2bbd-785265d4.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic_plus_plus-feature_baseline-elliptic_plus_plus_temporal_v1-6890048e7c19-93e1ad84.predictions.npz",
      "artifacts/mda_c/representations_none.npz",
      "artifacts/mda_c/representations_real.npz",
      "artifacts/mda_c/representations_shuffled.npz",
      "artifacts/mda_d/mda-d-elliptic2-boundary_gin-real-c0-s42-3ee13ed6c5.pkl",
      "artifacts/mda_d/mda-d-elliptic2-deepsets-none-c0-s42-ba1ac217ae.pkl",
      "artifacts/mda_d/mda-d-elliptic2-graphsage_subgraph-real-c0-s42-e0a58ec5ed.pkl",
      "artifacts/mda_d/mda-d-elliptic2-summary_hgb-real-c0-s42-e6dba20354.pkl",
      "artifacts/mda_d/mda-d-ethereum_fraud-histogram_gradient_boosting-real-c0-s42-90983d5261.pkl",
      "artifacts/mda_d/mda-d-ethereum_fraud-logistic_regression-real-c0-s42-63902374f9.pkl",
      "artifacts/mda_d/mda-d-ethereum_fraud-mlp-real-c0-s42-d90c480b32.pkl",
      "artifacts/mda_d/mda-d-ethereum_fraud-random_forest-real-c0-s42-017ad7aa20.pkl",
      "artifacts/mda_d/mda-d-test-mda-d-elliptic2-boundary_gin-3ee13ed6c57f-a79ae5a2.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-elliptic2-deepsets-ba1ac217aea6-85c391b1.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-elliptic2-graphsage_subgraph-e0a58ec5edda-c26fd33f.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-elliptic2-summary_hgb-e6dba20354c8-829236ee.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-ethereum_fraud-histogram_gradient_boosting-90983d5261aa-264d90e3.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-ethereum_fraud-logistic_regression-63902374f951-d4a8e2a5.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-ethereum_fraud-mlp-d90c480b32b0-8aafa2ee.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-ethereum_fraud-random_forest-017ad7aa20b3-8b4da759.predictions.npz",
      "artifacts/mda_e/checkpoints/feature_only-hgb.joblib",
      "artifacts/mda_f/checkpoints/node_only-none-s42.pt",
      "artifacts/mda_f/predictions/f0-test.npz",
      "artifacts/mda_f/predictions/f1-test.npz",
      "artifacts/phase21/phase21-robustness-0682c1a2d884140e.npz",
      "artifacts/phase21/phase21-robustness-12615a2abee9d91d.npz",
      "artifacts/phase21/phase21-robustness-26f202ed80d216bd.npz",
      "artifacts/phase21/phase21-robustness-27cfea0be84c50e3.npz",
      "artifacts/phase21/phase21-robustness-3e499aaa508a9c28.npz",
      "artifacts/phase21/phase21-robustness-f816b461307cb5dc.npz",
      "artifacts/phase21/phase21-train-11254b630acef24ee0/checkpoint.pt",
      "artifacts/phase21/phase21-train-11254b630acef24ee0/predictions.npz",
      "artifacts/phase21/phase21-train-1a443dc17ec0801414/checkpoint.pkl",
      "artifacts/phase21/phase21-train-1a443dc17ec0801414/predictions.npz",
      "artifacts/phase21/phase21-train-27d92149602e68d1c7/checkpoint.pkl",
      "artifacts/phase21/phase21-train-27d92149602e68d1c7/predictions.npz",
      "artifacts/phase21/phase21-train-2e4b52bdd1e81f4d7c/checkpoint.pt",
      "artifacts/phase21/phase21-train-2e4b52bdd1e81f4d7c/predictions.npz",
      "artifacts/phase21/phase21-train-3fcfb78427a7d07d7f/checkpoint.pkl",
      "artifacts/phase21/phase21-train-3fcfb78427a7d07d7f/predictions.npz",
      "artifacts/phase21/phase21-train-46531842b95d43c992/checkpoint.pkl",
      "artifacts/phase21/phase21-train-46531842b95d43c992/predictions.npz",
      "artifacts/phase21/phase21-train-4a4c4eb56191ac1c81/checkpoint.pt",
      "artifacts/phase21/phase21-train-4a4c4eb56191ac1c81/predictions.npz",
      "artifacts/phase21/phase21-train-62efea8f818d2fb88b/checkpoint.pt",
      "artifacts/phase21/phase21-train-62efea8f818d2fb88b/predictions.npz",
      "artifacts/phase21/phase21-train-68b9aa62f9c2150e56/checkpoint.pt",
      "artifacts/phase21/phase21-train-68b9aa62f9c2150e56/predictions.npz",
      "artifacts/phase21/phase21-train-765d3ebd9caf1b334c/checkpoint.pt",
      "artifacts/phase21/phase21-train-765d3ebd9caf1b334c/predictions.npz",
      "artifacts/phase21/phase21-train-80e1484b157bfa97b4/checkpoint.pt",
      "artifacts/phase21/phase21-train-80e1484b157bfa97b4/predictions.npz",
      "artifacts/phase21/phase21-train-86d2b9d33c926f4245/checkpoint.pkl",
      "artifacts/phase21/phase21-train-86d2b9d33c926f4245/predictions.npz",
      "artifacts/phase21/phase21-train-87d2806de30d000bf1/checkpoint.pkl",
      "artifacts/phase21/phase21-train-87d2806de30d000bf1/predictions.npz",
      "artifacts/phase21/phase21-train-90c9cf8b56eb41cb20/checkpoint.pt",
      "artifacts/phase21/phase21-train-90c9cf8b56eb41cb20/predictions.npz",
      "artifacts/phase21/phase21-train-96ef876ea541f2dbc5/checkpoint.pkl",
      "artifacts/phase21/phase21-train-96ef876ea541f2dbc5/predictions.npz",
      "artifacts/phase21/phase21-train-9e02badc05983d31a6/checkpoint.pkl",
      "artifacts/phase21/phase21-train-9e02badc05983d31a6/predictions.npz",
      "artifacts/phase21/phase21-train-a8c65557d9e7f97fa2/checkpoint.pkl",
      "artifacts/phase21/phase21-train-a8c65557d9e7f97fa2/predictions.npz",
      "artifacts/phase21/phase21-train-ada733d106e58b9c77/checkpoint.pt",
      "artifacts/phase21/phase21-train-ada733d106e58b9c77/predictions.npz",
      "artifacts/phase21/phase21-train-b4e90f6fecc9ffdd2a/checkpoint.pt",
      "artifacts/phase21/phase21-train-b4e90f6fecc9ffdd2a/predictions.npz",
      "artifacts/phase21/phase21-train-b69b049bdc229c1f4c/checkpoint.pkl",
      "artifacts/phase21/phase21-train-b69b049bdc229c1f4c/predictions.npz",
      "artifacts/phase21/phase21-train-c8bcd5bf38e6342a77/checkpoint.pkl",
      "artifacts/phase21/phase21-train-c8bcd5bf38e6342a77/predictions.npz",
      "artifacts/phase21/phase21-train-c9397a9e88c2f29e19/checkpoint.pkl",
      "artifacts/phase21/phase21-train-c9397a9e88c2f29e19/predictions.npz",
      "artifacts/phase21/phase21-train-cd82c4c3e4bc61b42e/checkpoint.pt",
      "artifacts/phase21/phase21-train-cd82c4c3e4bc61b42e/predictions.npz",
      "artifacts/phase21/phase21-train-dc8b02dc4714b01e78/checkpoint.pt",
      "artifacts/phase21/phase21-train-dc8b02dc4714b01e78/predictions.npz",
      "artifacts/phase21/phase21-train-e06f990ef2f0d7f90e/checkpoint.pt",
      "artifacts/phase21/phase21-train-e06f990ef2f0d7f90e/predictions.npz",
      "artifacts/phase21/phase21-train-e0c47e00adda67f3c4/checkpoint.pt",
      "artifacts/phase21/phase21-train-e0c47e00adda67f3c4/predictions.npz",
      "artifacts/phase21/phase21-train-e7295b9bdbe344fe34/checkpoint.pt",
      "artifacts/phase21/phase21-train-e7295b9bdbe344fe34/predictions.npz",
      "artifacts/phase21/phase21-train-f29c91cae412fc931f/checkpoint.pt",
      "artifacts/phase21/phase21-train-f29c91cae412fc931f/predictions.npz",
      "artifacts/phase22/phase22-072f086960bd45a573b2/checkpoint.pt",
      "artifacts/phase22/phase22-072f086960bd45a573b2/predictions.npz",
      "artifacts/phase22/phase22-072f086960bd45a573b2/subgraph.npz",
      "artifacts/phase22/phase22-0959484f443491644192/checkpoint.pt",
      "artifacts/phase22/phase22-0959484f443491644192/predictions.npz",
      "artifacts/phase22/phase22-0959484f443491644192/pretrained.pt",
      "artifacts/phase22/phase22-0d88ea6b1a81affd813d/checkpoint.pt",
      "artifacts/phase22/phase22-0d88ea6b1a81affd813d/predictions.npz",
      "artifacts/phase22/phase22-139e225e1d059841a7e6/checkpoint.pt",
      "artifacts/phase22/phase22-139e225e1d059841a7e6/predictions.npz",
      "artifacts/phase22/phase22-139e225e1d059841a7e6/subgraph.npz",
      "artifacts/phase22/phase22-153e671b45a9f6399a0e/checkpoint.pt",
      "artifacts/phase22/phase22-153e671b45a9f6399a0e/predictions.npz",
      "artifacts/phase22/phase22-153e671b45a9f6399a0e/subgraph.npz",
      "artifacts/phase22/phase22-1c91e45aab22bcf86987/checkpoint.pt",
      "artifacts/phase22/phase22-1c91e45aab22bcf86987/predictions.npz",
      "artifacts/phase22/phase22-1c91e45aab22bcf86987/subgraph.npz",
      "artifacts/phase22/phase22-1d4bec6d5a9997f72f36/checkpoint.pt",
      "artifacts/phase22/phase22-1d4bec6d5a9997f72f36/predictions.npz",
      "artifacts/phase22/phase22-1e28d85968ffbe145fb5/checkpoint.pt",
      "artifacts/phase22/phase22-1e28d85968ffbe145fb5/predictions.npz",
      "artifacts/phase22/phase22-1e28d85968ffbe145fb5/subgraph.npz",
      "artifacts/phase22/phase22-221755088a33432a0f0c/checkpoint.pt",
      "artifacts/phase22/phase22-221755088a33432a0f0c/predictions.npz",
      "artifacts/phase22/phase22-22e512999e2812d31b59/checkpoint.pt",
      "artifacts/phase22/phase22-22e512999e2812d31b59/predictions.npz",
      "artifacts/phase22/phase22-22e512999e2812d31b59/subgraph.npz",
      "artifacts/phase22/phase22-29cbbd474616459f2b7b/checkpoint.pt",
      "artifacts/phase22/phase22-29cbbd474616459f2b7b/predictions.npz",
      "artifacts/phase22/phase22-31f205858071b7182608/checkpoint.pt",
      "artifacts/phase22/phase22-31f205858071b7182608/predictions.npz",
      "artifacts/phase22/phase22-32b0b53018e55fe5ed72/checkpoint.pt",
      "artifacts/phase22/phase22-32b0b53018e55fe5ed72/predictions.npz",
      "artifacts/phase22/phase22-383a985c763beb8d4df9/checkpoint.pt",
      "artifacts/phase22/phase22-383a985c763beb8d4df9/predictions.npz",
      "artifacts/phase22/phase22-383a985c763beb8d4df9/subgraph.npz",
      "artifacts/phase22/phase22-3b0d0d1dd790bbb28e01/checkpoint.pt",
      "artifacts/phase22/phase22-3b0d0d1dd790bbb28e01/predictions.npz",
      "artifacts/phase22/phase22-3b0d0d1dd790bbb28e01/subgraph.npz",
      "artifacts/phase22/phase22-42ba927ac2d0174cf8fd/checkpoint.pt",
      "artifacts/phase22/phase22-42ba927ac2d0174cf8fd/predictions.npz",
      "artifacts/phase22/phase22-42ba927ac2d0174cf8fd/subgraph.npz",
      "artifacts/phase22/phase22-42d5ecc2723b2795dfe3/checkpoint.pt",
      "artifacts/phase22/phase22-42d5ecc2723b2795dfe3/predictions.npz",
      "artifacts/phase22/phase22-42d5ecc2723b2795dfe3/subgraph.npz",
      "artifacts/phase22/phase22-45a48f25a57a0301647d/checkpoint.pt",
      "artifacts/phase22/phase22-45a48f25a57a0301647d/predictions.npz",
      "artifacts/phase22/phase22-4959ea1bb4a39a80b938/checkpoint.pt",
      "artifacts/phase22/phase22-4959ea1bb4a39a80b938/predictions.npz",
      "artifacts/phase22/phase22-49c01d939445741229a1/predictions.npz",
      "artifacts/phase22/phase22-49c01d939445741229a1/subgraph.npz",
      "artifacts/phase22/phase22-4dc8c2075ebedfaa61f5/checkpoint.pt",
      "artifacts/phase22/phase22-4dc8c2075ebedfaa61f5/predictions.npz",
      "artifacts/phase22/phase22-4dc8c2075ebedfaa61f5/subgraph.npz",
      "artifacts/phase22/phase22-53fab967f7decb547398/checkpoint.pt",
      "artifacts/phase22/phase22-53fab967f7decb547398/predictions.npz",
      "artifacts/phase22/phase22-53fab967f7decb547398/subgraph.npz",
      "artifacts/phase22/phase22-5790cd1c5e8b808cc66d/checkpoint.pt",
      "artifacts/phase22/phase22-5790cd1c5e8b808cc66d/predictions.npz",
      "artifacts/phase22/phase22-5790cd1c5e8b808cc66d/subgraph.npz",
      "artifacts/phase22/phase22-5a94d068d95afc0854f2/checkpoint.pt",
      "artifacts/phase22/phase22-5a94d068d95afc0854f2/predictions.npz",
      "artifacts/phase22/phase22-5a94d068d95afc0854f2/subgraph.npz",
      "artifacts/phase22/phase22-5e3e9c511deb46616b11/checkpoint.pt",
      "artifacts/phase22/phase22-5e3e9c511deb46616b11/predictions.npz",
      "artifacts/phase22/phase22-5e3e9c511deb46616b11/subgraph.npz",
      "artifacts/phase22/phase22-67c4e6f51696ffc31ba0/checkpoint.pt",
      "artifacts/phase22/phase22-67c4e6f51696ffc31ba0/predictions.npz",
      "artifacts/phase22/phase22-67c4e6f51696ffc31ba0/subgraph.npz",
      "artifacts/phase22/phase22-6913ed78e028171e04d5/checkpoint.pt",
      "artifacts/phase22/phase22-6913ed78e028171e04d5/predictions.npz",
      "artifacts/phase22/phase22-6a8891bdb36783c83311/checkpoint.pt",
      "artifacts/phase22/phase22-6a8891bdb36783c83311/predictions.npz",
      "artifacts/phase22/phase22-6a8891bdb36783c83311/subgraph.npz",
      "artifacts/phase22/phase22-718511366b8cdaf8e1c9/checkpoint.pt",
      "artifacts/phase22/phase22-718511366b8cdaf8e1c9/predictions.npz",
      "artifacts/phase22/phase22-75088370bcb567cea152/checkpoint.pt",
      "artifacts/phase22/phase22-75088370bcb567cea152/predictions.npz",
      "artifacts/phase22/phase22-75088370bcb567cea152/subgraph.npz",
      "artifacts/phase22/phase22-7ce2726557490796de87/checkpoint.pt",
      "artifacts/phase22/phase22-7ce2726557490796de87/predictions.npz",
      "artifacts/phase22/phase22-7d21cdb9598765260e8a/checkpoint.pt",
      "artifacts/phase22/phase22-7d21cdb9598765260e8a/predictions.npz",
      "artifacts/phase22/phase22-8c55ecec1983705f5a9f/checkpoint.pt",
      "artifacts/phase22/phase22-8c55ecec1983705f5a9f/predictions.npz",
      "artifacts/phase22/phase22-90a893e64880b86570f1/checkpoint.pt",
      "artifacts/phase22/phase22-90a893e64880b86570f1/predictions.npz",
      "artifacts/phase22/phase22-90a893e64880b86570f1/subgraph.npz",
      "artifacts/phase22/phase22-960e4134ffd73371802d/checkpoint.pt",
      "artifacts/phase22/phase22-960e4134ffd73371802d/predictions.npz",
      "artifacts/phase22/phase22-960e4134ffd73371802d/subgraph.npz",
      "artifacts/phase22/phase22-9a80eddd6bddc8bcdf8f/checkpoint.pt",
      "artifacts/phase22/phase22-9a80eddd6bddc8bcdf8f/predictions.npz",
      "artifacts/phase22/phase22-9ce1c28999e116b2db81/checkpoint.pt",
      "artifacts/phase22/phase22-9ce1c28999e116b2db81/predictions.npz",
      "artifacts/phase22/phase22-9df5b9e943abc76dc2a8/checkpoint.pt",
      "artifacts/phase22/phase22-9df5b9e943abc76dc2a8/predictions.npz",
      "artifacts/phase22/phase22-9df5b9e943abc76dc2a8/subgraph.npz",
      "artifacts/phase22/phase22-a6c8cd6e2fae7160b774/checkpoint.pt",
      "artifacts/phase22/phase22-a6c8cd6e2fae7160b774/predictions.npz",
      "artifacts/phase22/phase22-a6c8cd6e2fae7160b774/pretrained.pt",
      "artifacts/phase22/phase22-a7381ca3c479f16d893c/checkpoint.pt",
      "artifacts/phase22/phase22-a7381ca3c479f16d893c/predictions.npz",
      "artifacts/phase22/phase22-a7381ca3c479f16d893c/subgraph.npz",
      "artifacts/phase22/phase22-a7e0c08d558de2588fda/checkpoint.pt",
      "artifacts/phase22/phase22-a7e0c08d558de2588fda/predictions.npz",
      "artifacts/phase22/phase22-a7e0c08d558de2588fda/pretrained.pt",
      "artifacts/phase22/phase22-b138467088c1e8060d2d/checkpoint.pt",
      "artifacts/phase22/phase22-b138467088c1e8060d2d/predictions.npz",
      "artifacts/phase22/phase22-b1644b0238432ab104e8/checkpoint.pt",
      "artifacts/phase22/phase22-b1644b0238432ab104e8/predictions.npz",
      "artifacts/phase22/phase22-b1644b0238432ab104e8/subgraph.npz",
      "artifacts/phase22/phase22-b7ed0a62c52b64973177/checkpoint.pt",
      "artifacts/phase22/phase22-b7ed0a62c52b64973177/predictions.npz",
      "artifacts/phase22/phase22-b7ed0a62c52b64973177/subgraph.npz",
      "artifacts/phase22/phase22-c390c5ecc640742c9b1e/checkpoint.pt",
      "artifacts/phase22/phase22-c390c5ecc640742c9b1e/predictions.npz",
      "artifacts/phase22/phase22-c8688d71744ba440a1d5/checkpoint.pt",
      "artifacts/phase22/phase22-c8688d71744ba440a1d5/predictions.npz",
      "artifacts/phase22/phase22-c8688d71744ba440a1d5/subgraph.npz",
      "artifacts/phase22/phase22-c89eeac11caf7b5c0890/checkpoint.pt",
      "artifacts/phase22/phase22-c89eeac11caf7b5c0890/predictions.npz",
      "artifacts/phase22/phase22-c93c561734176014be85/checkpoint.pt",
      "artifacts/phase22/phase22-c93c561734176014be85/predictions.npz",
      "artifacts/phase22/phase22-ca8ef5363c484226af9e/checkpoint.pt",
      "artifacts/phase22/phase22-ca8ef5363c484226af9e/predictions.npz",
      "artifacts/phase22/phase22-caeda6c288f78bd1c5cb/checkpoint.pt",
      "artifacts/phase22/phase22-caeda6c288f78bd1c5cb/predictions.npz",
      "artifacts/phase22/phase22-ce960c3af5d2f9bc2769/checkpoint.pt",
      "artifacts/phase22/phase22-ce960c3af5d2f9bc2769/predictions.npz",
      "artifacts/phase22/phase22-cf5531de5eb8581e63b4/checkpoint.pt",
      "artifacts/phase22/phase22-cf5531de5eb8581e63b4/predictions.npz",
      "artifacts/phase22/phase22-cf5531de5eb8581e63b4/subgraph.npz",
      "artifacts/phase22/phase22-dd6a866cce859b9abc10/checkpoint.pt",
      "artifacts/phase22/phase22-dd6a866cce859b9abc10/predictions.npz",
      "artifacts/phase22/phase22-dd6a866cce859b9abc10/subgraph.npz",
      "artifacts/phase22/phase22-e3711a8bd25802b48256/checkpoint.pt",
      "artifacts/phase22/phase22-e3711a8bd25802b48256/predictions.npz",
      "artifacts/phase22/phase22-e3711a8bd25802b48256/subgraph.npz",
      "artifacts/phase22/phase22-e3e9e7c43735183ae942/predictions.npz",
      "artifacts/phase22/phase22-e3e9e7c43735183ae942/subgraph.npz",
      "artifacts/phase22/phase22-e624ad9d388a068e1f30/checkpoint.pt",
      "artifacts/phase22/phase22-e624ad9d388a068e1f30/predictions.npz",
      "artifacts/phase22/phase22-e624ad9d388a068e1f30/subgraph.npz",
      "artifacts/phase22/phase22-e889fb1edf19d5defb83/checkpoint.pt",
      "artifacts/phase22/phase22-e889fb1edf19d5defb83/predictions.npz",
      "artifacts/phase22/phase22-e889fb1edf19d5defb83/pretrained.pt",
      "artifacts/phase22/phase22-e9a71c171f56cf290254/checkpoint.pt",
      "artifacts/phase22/phase22-e9a71c171f56cf290254/predictions.npz",
      "artifacts/phase22/phase22-f1bab3dfbf9541eb72e4/checkpoint.pt",
      "artifacts/phase22/phase22-f1bab3dfbf9541eb72e4/predictions.npz",
      "artifacts/phase22/phase22-f31057d5c392b8950565/checkpoint.pt",
      "artifacts/phase22/phase22-f31057d5c392b8950565/predictions.npz",
      "artifacts/phase22/phase22-f31057d5c392b8950565/subgraph.npz",
      "artifacts/phase22/phase22-fb39aac0f6f333b9e12c/checkpoint.pt",
      "artifacts/phase22/phase22-fb39aac0f6f333b9e12c/predictions.npz",
      "artifacts/phase22/phase22-fb39aac0f6f333b9e12c/subgraph.npz",
      "artifacts/phase22/phase22-feb4064b69e1ea1b62e6/checkpoint.pt",
      "artifacts/phase22/phase22-feb4064b69e1ea1b62e6/predictions.npz",
      "artifacts/phase22/phase22-feb4064b69e1ea1b62e6/subgraph.npz",
      "artifacts/phase22/phase22-ff18cfe82e692798758c/predictions.npz",
      "artifacts/phase22/phase22-ff18cfe82e692798758c/subgraph.npz",
      "artifacts/phase5/phase5-full-gat-amlsim_stratified_random_v1-s42-14b3f72af8/best.pt",
      "artifacts/phase5/phase5-full-gat-amlsim_stratified_random_v1-s42-14b3f72af8/predictions.npz",
      "artifacts/phase5/phase5-full-gat-amlsim_temporal_v1-s42-ac5ba80e69/best.pt",
      "artifacts/phase5/phase5-full-gat-amlsim_temporal_v1-s42-ac5ba80e69/predictions.npz",
      "artifacts/phase5/phase5-full-gcn-amlsim_stratified_random_v1-s42-85a53a9fe6/best.pt",
      "artifacts/phase5/phase5-full-gcn-amlsim_stratified_random_v1-s42-85a53a9fe6/predictions.npz",
      "artifacts/phase5/phase5-full-gcn-amlsim_temporal_v1-s42-5e80688d37/best.pt",
      "artifacts/phase5/phase5-full-gcn-amlsim_temporal_v1-s42-5e80688d37/predictions.npz",
      "artifacts/phase5/phase5-full-gin-amlsim_stratified_random_v1-s42-9aa955cae8/best.pt",
      "artifacts/phase5/phase5-full-gin-amlsim_stratified_random_v1-s42-9aa955cae8/predictions.npz",
      "artifacts/phase5/phase5-full-gin-amlsim_temporal_v1-s42-e27c0e63f0/best.pt",
      "artifacts/phase5/phase5-full-gin-amlsim_temporal_v1-s42-e27c0e63f0/predictions.npz",
      "artifacts/phase5/phase5-full-graphsage-amlsim_stratified_random_v1-s42-efc7e4887b/best.pt",
      "artifacts/phase5/phase5-full-graphsage-amlsim_stratified_random_v1-s42-efc7e4887b/predictions.npz",
      "artifacts/phase5/phase5-full-graphsage-amlsim_temporal_v1-s42-455449a6c4/best.pt",
      "artifacts/phase5/phase5-full-graphsage-amlsim_temporal_v1-s42-455449a6c4/predictions.npz",
      "artifacts/phase5/phase5-full-skip_gcn-amlsim_stratified_random_v1-s42-388a8101d6/best.pt",
      "artifacts/phase5/phase5-full-skip_gcn-amlsim_stratified_random_v1-s42-388a8101d6/predictions.npz",
      "artifacts/phase5/phase5-full-skip_gcn-amlsim_temporal_v1-s42-014c055447/best.pt",
      "artifacts/phase5/phase5-full-skip_gcn-amlsim_temporal_v1-s42-014c055447/predictions.npz",
      "artifacts/phase6/phase6-full-contrastive_temporal-amlsim_stratified_random_v1-s42-8157a8f681/best.pt",
      "artifacts/phase6/phase6-full-contrastive_temporal-amlsim_stratified_random_v1-s42-8157a8f681/predictions.npz",
      "artifacts/phase6/phase6-full-contrastive_temporal-amlsim_temporal_v1-s42-bc09a33bd1/best.pt",
      "artifacts/phase6/phase6-full-contrastive_temporal-amlsim_temporal_v1-s42-bc09a33bd1/predictions.npz",
      "artifacts/phase6/phase6-full-temporal_gnn-amlsim_stratified_random_v1-s42-d4a39391df/best.pt",
      "artifacts/phase6/phase6-full-temporal_gnn-amlsim_stratified_random_v1-s42-d4a39391df/predictions.npz",
      "artifacts/phase6/phase6-full-temporal_gnn-amlsim_temporal_v1-s42-0f790e78d8/best.pt",
      "artifacts/phase6/phase6-full-temporal_gnn-amlsim_temporal_v1-s42-0f790e78d8/predictions.npz",
      "artifacts/phase6/phase6-full-temporal_transformer-amlsim_stratified_random_v1-s42-1bd79384bb/best.pt",
      "artifacts/phase6/phase6-full-temporal_transformer-amlsim_stratified_random_v1-s42-1bd79384bb/predictions.npz",
      "artifacts/phase6/phase6-full-temporal_transformer-amlsim_temporal_v1-s42-34bfedea4b/best.pt",
      "artifacts/phase6/phase6-full-temporal_transformer-amlsim_temporal_v1-s42-34bfedea4b/predictions.npz",
      "artifacts/phase6/phase6-full-wavelet_temporal-amlsim_stratified_random_v1-s42-bb29ec1c7f/best.pt",
      "artifacts/phase6/phase6-full-wavelet_temporal-amlsim_stratified_random_v1-s42-bb29ec1c7f/predictions.npz",
      "artifacts/phase6/phase6-full-wavelet_temporal-amlsim_temporal_v1-s42-af12816329/best.pt",
      "artifacts/phase6/phase6-full-wavelet_temporal-amlsim_temporal_v1-s42-af12816329/predictions.npz",
      "artifacts/phase7/phase7-canonical-full-cetra_motif-amlsim_temporal_v1-s42-902d221d33/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-asymmetric_focal-amlsim_temporal_v1-s42-bc6485ce93/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-causal_augmentation-amlsim_temporal_v1-s42-b320e9c875/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-cetra_rare-amlsim_temporal_v1-s42-5e3e9b71d1/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-effective_number_bce-amlsim_temporal_v1-s42-0f53406e37/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-focal-amlsim_temporal_v1-s42-d720a4c340/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-graph_transmote_adapted-amlsim_temporal_v1-s42-e0ae4dcc89/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-inverse_frequency_bce-amlsim_temporal_v1-s42-44104a0ecc/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-smote-amlsim_temporal_v1-s42-3080f3c4b1/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-smote_tomek-amlsim_temporal_v1-s42-944934b718/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-weighted_bce-amlsim_temporal_v1-s42-76a10c7ce9/checkpoint.pt",
      "data/investigations/phase19-provisional-v1-locked/p15-169f6aa4a74eb652c66cfa18/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-23d296c31bd78627efd1cf48/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-25ed4ea719306baf4162d7a3/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-2c2968e36fda3a690839f8ab/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-3368337da0f8f6eb3ab11668/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-48b60a4bce37d7c027914883/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-53dc16809749d6c2c17619cc/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-5628e81ce1276f3da6d200f1/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-58e9bae77946665f85e341d3/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-603089fff10c836ac3097a6b/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-622416b04c925d086cb70785/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-772f2f693a81583f38fe9e5a/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-7c3394e0389b5f8a26c8adc3/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-8c88a2da2c1ba5b7a87e636d/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-8f912024723fdab729b60415/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-bfe50473abf52819ebc96beb/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-d33ba5c661f3a21165f549f8/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-fdd52edd924573624b74dd98/package.json",
      "data/prepared/amlsim/account_attributes.json",
      "data/prepared/amlsim/alert_typologies.json",
      "data/prepared/amlsim/manifest.json",
      "data/prepared/amlsim/transactions.npz",
      "data/prepared/elliptic/manifest.json",
      "data/prepared/elliptic/transaction_view.npz",
      "data/prepared/ethereum_fraud/account_view.npz",
      "data/prepared/ethereum_fraud/manifest.json"
    ],
    "missing": [],
    "mismatched": []
  },
  "local_state": "AVAILABLE_PARENTS_VERIFIED",
  "PUBLICATION_ARTIFACTS_READY": true,
  "FULL_SCIENTIFIC_EVIDENCE_COMPLETE": false,
  "phase24_audit": false
}
```

## Receipt 41

Command: `.\.venv\Scripts\python.exe scripts/validate_reproducibility.py --real-local`

Exit: `0`; duration: `3.1956650000065565`; classification: `ACTUAL_RESULT`.

```text
{
  "schema_version": "1.0.0",
  "status": "PASS",
  "errors": [],
  "checked_outputs": 370,
  "local_parents": {
    "verified": [
      "artifacts/mda_b/mda-b-dev-elliptic-cetra_motif_elliptic-elliptic_stratified_random_v1-c0-s42-8c429ff4a5.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-cetra_motif_elliptic-elliptic_temporal_v1-c0-s42-61c2f1f5af.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-cetra_rare_adapted-elliptic_stratified_random_v1-c0-s42-dadc82dc86.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-cetra_rare_adapted-elliptic_temporal_v1-c0-s42-67f5f8b261.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-cetra_rare_frozen-elliptic_stratified_random_v1-c0-s42-7208c534f6.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-cetra_rare_frozen-elliptic_temporal_v1-c0-s42-1f09532235.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-feature_baseline-elliptic_stratified_random_v1-c1-s42-e731e17aaa.pkl",
      "artifacts/mda_b/mda-b-dev-elliptic-feature_baseline-elliptic_temporal_v1-c1-s42-4a49d2ca99.pkl",
      "artifacts/mda_b/mda-b-dev-elliptic-gat-elliptic_stratified_random_v1-c0-s42-0f18001fa4.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-gat-elliptic_temporal_v1-c0-s42-6a843d78a2.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-gcn-elliptic_stratified_random_v1-c0-s42-8546678dc2.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-gcn-elliptic_temporal_v1-c0-s42-eea7507cf6.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-graphsage-elliptic_stratified_random_v1-c0-s42-83ebc4fa7d.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-graphsage-elliptic_temporal_v1-c0-s42-cd2c909231.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-temporal_gnn-elliptic_stratified_random_v1-c0-s42-f4b4722639.pt",
      "artifacts/mda_b/mda-b-dev-elliptic-temporal_gnn-elliptic_temporal_v1-c0-s42-e5a660d2d9.pt",
      "artifacts/mda_b/mda-b-dev-elliptic_plus_plus-feature_baseline-elliptic_plus_plus_stratified_random_v1-c1-s42-06743aff2b.pkl",
      "artifacts/mda_b/mda-b-dev-elliptic_plus_plus-feature_baseline-elliptic_plus_plus_temporal_v1-c1-s42-6890048e7c.pkl",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-cetra_motif_elliptic-elliptic_stratified_random_v1-8c429ff4a57b-c24e41e4.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-cetra_motif_elliptic-elliptic_temporal_v1-61c2f1f5af31-75c298d6.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-cetra_rare_adapted-elliptic_stratified_random_v1-dadc82dc86e8-4b231d42.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-cetra_rare_adapted-elliptic_temporal_v1-67f5f8b26161-290a3caf.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-cetra_rare_frozen-elliptic_stratified_random_v1-7208c534f6f5-b6558fce.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-cetra_rare_frozen-elliptic_temporal_v1-1f0953223587-f1d402ee.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-feature_baseline-elliptic_stratified_random_v1-e731e17aaa96-ed4f991d.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-feature_baseline-elliptic_temporal_v1-4a49d2ca9969-3311971f.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-gat-elliptic_stratified_random_v1-0f18001fa40e-00a52cd4.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-gat-elliptic_temporal_v1-6a843d78a287-fc3a179f.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-gcn-elliptic_stratified_random_v1-8546678dc2b8-6af9d69e.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-gcn-elliptic_temporal_v1-eea7507cf63d-31165e55.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-graphsage-elliptic_stratified_random_v1-83ebc4fa7d5e-0b63c4c5.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-graphsage-elliptic_temporal_v1-cd2c909231dc-9c6a2ae4.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-temporal_gnn-elliptic_stratified_random_v1-f4b472263923-77e0d9f5.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic-temporal_gnn-elliptic_temporal_v1-e5a660d2d9aa-0f147dc7.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic_plus_plus-feature_baseline-elliptic_plus_plus_stratified_random_v1-06743aff2bbd-785265d4.predictions.npz",
      "artifacts/mda_b/mda-b-test-mda-b-elliptic_plus_plus-feature_baseline-elliptic_plus_plus_temporal_v1-6890048e7c19-93e1ad84.predictions.npz",
      "artifacts/mda_c/representations_none.npz",
      "artifacts/mda_c/representations_real.npz",
      "artifacts/mda_c/representations_shuffled.npz",
      "artifacts/mda_d/mda-d-elliptic2-boundary_gin-real-c0-s42-3ee13ed6c5.pkl",
      "artifacts/mda_d/mda-d-elliptic2-deepsets-none-c0-s42-ba1ac217ae.pkl",
      "artifacts/mda_d/mda-d-elliptic2-graphsage_subgraph-real-c0-s42-e0a58ec5ed.pkl",
      "artifacts/mda_d/mda-d-elliptic2-summary_hgb-real-c0-s42-e6dba20354.pkl",
      "artifacts/mda_d/mda-d-ethereum_fraud-histogram_gradient_boosting-real-c0-s42-90983d5261.pkl",
      "artifacts/mda_d/mda-d-ethereum_fraud-logistic_regression-real-c0-s42-63902374f9.pkl",
      "artifacts/mda_d/mda-d-ethereum_fraud-mlp-real-c0-s42-d90c480b32.pkl",
      "artifacts/mda_d/mda-d-ethereum_fraud-random_forest-real-c0-s42-017ad7aa20.pkl",
      "artifacts/mda_d/mda-d-test-mda-d-elliptic2-boundary_gin-3ee13ed6c57f-a79ae5a2.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-elliptic2-deepsets-ba1ac217aea6-85c391b1.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-elliptic2-graphsage_subgraph-e0a58ec5edda-c26fd33f.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-elliptic2-summary_hgb-e6dba20354c8-829236ee.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-ethereum_fraud-histogram_gradient_boosting-90983d5261aa-264d90e3.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-ethereum_fraud-logistic_regression-63902374f951-d4a8e2a5.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-ethereum_fraud-mlp-d90c480b32b0-8aafa2ee.predictions.npz",
      "artifacts/mda_d/mda-d-test-mda-d-ethereum_fraud-random_forest-017ad7aa20b3-8b4da759.predictions.npz",
      "artifacts/mda_e/checkpoints/feature_only-hgb.joblib",
      "artifacts/mda_f/checkpoints/node_only-none-s42.pt",
      "artifacts/mda_f/predictions/f0-test.npz",
      "artifacts/mda_f/predictions/f1-test.npz",
      "artifacts/phase21/phase21-robustness-0682c1a2d884140e.npz",
      "artifacts/phase21/phase21-robustness-12615a2abee9d91d.npz",
      "artifacts/phase21/phase21-robustness-26f202ed80d216bd.npz",
      "artifacts/phase21/phase21-robustness-27cfea0be84c50e3.npz",
      "artifacts/phase21/phase21-robustness-3e499aaa508a9c28.npz",
      "artifacts/phase21/phase21-robustness-f816b461307cb5dc.npz",
      "artifacts/phase21/phase21-train-11254b630acef24ee0/checkpoint.pt",
      "artifacts/phase21/phase21-train-11254b630acef24ee0/predictions.npz",
      "artifacts/phase21/phase21-train-1a443dc17ec0801414/checkpoint.pkl",
      "artifacts/phase21/phase21-train-1a443dc17ec0801414/predictions.npz",
      "artifacts/phase21/phase21-train-27d92149602e68d1c7/checkpoint.pkl",
      "artifacts/phase21/phase21-train-27d92149602e68d1c7/predictions.npz",
      "artifacts/phase21/phase21-train-2e4b52bdd1e81f4d7c/checkpoint.pt",
      "artifacts/phase21/phase21-train-2e4b52bdd1e81f4d7c/predictions.npz",
      "artifacts/phase21/phase21-train-3fcfb78427a7d07d7f/checkpoint.pkl",
      "artifacts/phase21/phase21-train-3fcfb78427a7d07d7f/predictions.npz",
      "artifacts/phase21/phase21-train-46531842b95d43c992/checkpoint.pkl",
      "artifacts/phase21/phase21-train-46531842b95d43c992/predictions.npz",
      "artifacts/phase21/phase21-train-4a4c4eb56191ac1c81/checkpoint.pt",
      "artifacts/phase21/phase21-train-4a4c4eb56191ac1c81/predictions.npz",
      "artifacts/phase21/phase21-train-62efea8f818d2fb88b/checkpoint.pt",
      "artifacts/phase21/phase21-train-62efea8f818d2fb88b/predictions.npz",
      "artifacts/phase21/phase21-train-68b9aa62f9c2150e56/checkpoint.pt",
      "artifacts/phase21/phase21-train-68b9aa62f9c2150e56/predictions.npz",
      "artifacts/phase21/phase21-train-765d3ebd9caf1b334c/checkpoint.pt",
      "artifacts/phase21/phase21-train-765d3ebd9caf1b334c/predictions.npz",
      "artifacts/phase21/phase21-train-80e1484b157bfa97b4/checkpoint.pt",
      "artifacts/phase21/phase21-train-80e1484b157bfa97b4/predictions.npz",
      "artifacts/phase21/phase21-train-86d2b9d33c926f4245/checkpoint.pkl",
      "artifacts/phase21/phase21-train-86d2b9d33c926f4245/predictions.npz",
      "artifacts/phase21/phase21-train-87d2806de30d000bf1/checkpoint.pkl",
      "artifacts/phase21/phase21-train-87d2806de30d000bf1/predictions.npz",
      "artifacts/phase21/phase21-train-90c9cf8b56eb41cb20/checkpoint.pt",
      "artifacts/phase21/phase21-train-90c9cf8b56eb41cb20/predictions.npz",
      "artifacts/phase21/phase21-train-96ef876ea541f2dbc5/checkpoint.pkl",
      "artifacts/phase21/phase21-train-96ef876ea541f2dbc5/predictions.npz",
      "artifacts/phase21/phase21-train-9e02badc05983d31a6/checkpoint.pkl",
      "artifacts/phase21/phase21-train-9e02badc05983d31a6/predictions.npz",
      "artifacts/phase21/phase21-train-a8c65557d9e7f97fa2/checkpoint.pkl",
      "artifacts/phase21/phase21-train-a8c65557d9e7f97fa2/predictions.npz",
      "artifacts/phase21/phase21-train-ada733d106e58b9c77/checkpoint.pt",
      "artifacts/phase21/phase21-train-ada733d106e58b9c77/predictions.npz",
      "artifacts/phase21/phase21-train-b4e90f6fecc9ffdd2a/checkpoint.pt",
      "artifacts/phase21/phase21-train-b4e90f6fecc9ffdd2a/predictions.npz",
      "artifacts/phase21/phase21-train-b69b049bdc229c1f4c/checkpoint.pkl",
      "artifacts/phase21/phase21-train-b69b049bdc229c1f4c/predictions.npz",
      "artifacts/phase21/phase21-train-c8bcd5bf38e6342a77/checkpoint.pkl",
      "artifacts/phase21/phase21-train-c8bcd5bf38e6342a77/predictions.npz",
      "artifacts/phase21/phase21-train-c9397a9e88c2f29e19/checkpoint.pkl",
      "artifacts/phase21/phase21-train-c9397a9e88c2f29e19/predictions.npz",
      "artifacts/phase21/phase21-train-cd82c4c3e4bc61b42e/checkpoint.pt",
      "artifacts/phase21/phase21-train-cd82c4c3e4bc61b42e/predictions.npz",
      "artifacts/phase21/phase21-train-dc8b02dc4714b01e78/checkpoint.pt",
      "artifacts/phase21/phase21-train-dc8b02dc4714b01e78/predictions.npz",
      "artifacts/phase21/phase21-train-e06f990ef2f0d7f90e/checkpoint.pt",
      "artifacts/phase21/phase21-train-e06f990ef2f0d7f90e/predictions.npz",
      "artifacts/phase21/phase21-train-e0c47e00adda67f3c4/checkpoint.pt",
      "artifacts/phase21/phase21-train-e0c47e00adda67f3c4/predictions.npz",
      "artifacts/phase21/phase21-train-e7295b9bdbe344fe34/checkpoint.pt",
      "artifacts/phase21/phase21-train-e7295b9bdbe344fe34/predictions.npz",
      "artifacts/phase21/phase21-train-f29c91cae412fc931f/checkpoint.pt",
      "artifacts/phase21/phase21-train-f29c91cae412fc931f/predictions.npz",
      "artifacts/phase22/phase22-072f086960bd45a573b2/checkpoint.pt",
      "artifacts/phase22/phase22-072f086960bd45a573b2/predictions.npz",
      "artifacts/phase22/phase22-072f086960bd45a573b2/subgraph.npz",
      "artifacts/phase22/phase22-0959484f443491644192/checkpoint.pt",
      "artifacts/phase22/phase22-0959484f443491644192/predictions.npz",
      "artifacts/phase22/phase22-0959484f443491644192/pretrained.pt",
      "artifacts/phase22/phase22-0d88ea6b1a81affd813d/checkpoint.pt",
      "artifacts/phase22/phase22-0d88ea6b1a81affd813d/predictions.npz",
      "artifacts/phase22/phase22-139e225e1d059841a7e6/checkpoint.pt",
      "artifacts/phase22/phase22-139e225e1d059841a7e6/predictions.npz",
      "artifacts/phase22/phase22-139e225e1d059841a7e6/subgraph.npz",
      "artifacts/phase22/phase22-153e671b45a9f6399a0e/checkpoint.pt",
      "artifacts/phase22/phase22-153e671b45a9f6399a0e/predictions.npz",
      "artifacts/phase22/phase22-153e671b45a9f6399a0e/subgraph.npz",
      "artifacts/phase22/phase22-1c91e45aab22bcf86987/checkpoint.pt",
      "artifacts/phase22/phase22-1c91e45aab22bcf86987/predictions.npz",
      "artifacts/phase22/phase22-1c91e45aab22bcf86987/subgraph.npz",
      "artifacts/phase22/phase22-1d4bec6d5a9997f72f36/checkpoint.pt",
      "artifacts/phase22/phase22-1d4bec6d5a9997f72f36/predictions.npz",
      "artifacts/phase22/phase22-1e28d85968ffbe145fb5/checkpoint.pt",
      "artifacts/phase22/phase22-1e28d85968ffbe145fb5/predictions.npz",
      "artifacts/phase22/phase22-1e28d85968ffbe145fb5/subgraph.npz",
      "artifacts/phase22/phase22-221755088a33432a0f0c/checkpoint.pt",
      "artifacts/phase22/phase22-221755088a33432a0f0c/predictions.npz",
      "artifacts/phase22/phase22-22e512999e2812d31b59/checkpoint.pt",
      "artifacts/phase22/phase22-22e512999e2812d31b59/predictions.npz",
      "artifacts/phase22/phase22-22e512999e2812d31b59/subgraph.npz",
      "artifacts/phase22/phase22-29cbbd474616459f2b7b/checkpoint.pt",
      "artifacts/phase22/phase22-29cbbd474616459f2b7b/predictions.npz",
      "artifacts/phase22/phase22-31f205858071b7182608/checkpoint.pt",
      "artifacts/phase22/phase22-31f205858071b7182608/predictions.npz",
      "artifacts/phase22/phase22-32b0b53018e55fe5ed72/checkpoint.pt",
      "artifacts/phase22/phase22-32b0b53018e55fe5ed72/predictions.npz",
      "artifacts/phase22/phase22-383a985c763beb8d4df9/checkpoint.pt",
      "artifacts/phase22/phase22-383a985c763beb8d4df9/predictions.npz",
      "artifacts/phase22/phase22-383a985c763beb8d4df9/subgraph.npz",
      "artifacts/phase22/phase22-3b0d0d1dd790bbb28e01/checkpoint.pt",
      "artifacts/phase22/phase22-3b0d0d1dd790bbb28e01/predictions.npz",
      "artifacts/phase22/phase22-3b0d0d1dd790bbb28e01/subgraph.npz",
      "artifacts/phase22/phase22-42ba927ac2d0174cf8fd/checkpoint.pt",
      "artifacts/phase22/phase22-42ba927ac2d0174cf8fd/predictions.npz",
      "artifacts/phase22/phase22-42ba927ac2d0174cf8fd/subgraph.npz",
      "artifacts/phase22/phase22-42d5ecc2723b2795dfe3/checkpoint.pt",
      "artifacts/phase22/phase22-42d5ecc2723b2795dfe3/predictions.npz",
      "artifacts/phase22/phase22-42d5ecc2723b2795dfe3/subgraph.npz",
      "artifacts/phase22/phase22-45a48f25a57a0301647d/checkpoint.pt",
      "artifacts/phase22/phase22-45a48f25a57a0301647d/predictions.npz",
      "artifacts/phase22/phase22-4959ea1bb4a39a80b938/checkpoint.pt",
      "artifacts/phase22/phase22-4959ea1bb4a39a80b938/predictions.npz",
      "artifacts/phase22/phase22-49c01d939445741229a1/predictions.npz",
      "artifacts/phase22/phase22-49c01d939445741229a1/subgraph.npz",
      "artifacts/phase22/phase22-4dc8c2075ebedfaa61f5/checkpoint.pt",
      "artifacts/phase22/phase22-4dc8c2075ebedfaa61f5/predictions.npz",
      "artifacts/phase22/phase22-4dc8c2075ebedfaa61f5/subgraph.npz",
      "artifacts/phase22/phase22-53fab967f7decb547398/checkpoint.pt",
      "artifacts/phase22/phase22-53fab967f7decb547398/predictions.npz",
      "artifacts/phase22/phase22-53fab967f7decb547398/subgraph.npz",
      "artifacts/phase22/phase22-5790cd1c5e8b808cc66d/checkpoint.pt",
      "artifacts/phase22/phase22-5790cd1c5e8b808cc66d/predictions.npz",
      "artifacts/phase22/phase22-5790cd1c5e8b808cc66d/subgraph.npz",
      "artifacts/phase22/phase22-5a94d068d95afc0854f2/checkpoint.pt",
      "artifacts/phase22/phase22-5a94d068d95afc0854f2/predictions.npz",
      "artifacts/phase22/phase22-5a94d068d95afc0854f2/subgraph.npz",
      "artifacts/phase22/phase22-5e3e9c511deb46616b11/checkpoint.pt",
      "artifacts/phase22/phase22-5e3e9c511deb46616b11/predictions.npz",
      "artifacts/phase22/phase22-5e3e9c511deb46616b11/subgraph.npz",
      "artifacts/phase22/phase22-67c4e6f51696ffc31ba0/checkpoint.pt",
      "artifacts/phase22/phase22-67c4e6f51696ffc31ba0/predictions.npz",
      "artifacts/phase22/phase22-67c4e6f51696ffc31ba0/subgraph.npz",
      "artifacts/phase22/phase22-6913ed78e028171e04d5/checkpoint.pt",
      "artifacts/phase22/phase22-6913ed78e028171e04d5/predictions.npz",
      "artifacts/phase22/phase22-6a8891bdb36783c83311/checkpoint.pt",
      "artifacts/phase22/phase22-6a8891bdb36783c83311/predictions.npz",
      "artifacts/phase22/phase22-6a8891bdb36783c83311/subgraph.npz",
      "artifacts/phase22/phase22-718511366b8cdaf8e1c9/checkpoint.pt",
      "artifacts/phase22/phase22-718511366b8cdaf8e1c9/predictions.npz",
      "artifacts/phase22/phase22-75088370bcb567cea152/checkpoint.pt",
      "artifacts/phase22/phase22-75088370bcb567cea152/predictions.npz",
      "artifacts/phase22/phase22-75088370bcb567cea152/subgraph.npz",
      "artifacts/phase22/phase22-7ce2726557490796de87/checkpoint.pt",
      "artifacts/phase22/phase22-7ce2726557490796de87/predictions.npz",
      "artifacts/phase22/phase22-7d21cdb9598765260e8a/checkpoint.pt",
      "artifacts/phase22/phase22-7d21cdb9598765260e8a/predictions.npz",
      "artifacts/phase22/phase22-8c55ecec1983705f5a9f/checkpoint.pt",
      "artifacts/phase22/phase22-8c55ecec1983705f5a9f/predictions.npz",
      "artifacts/phase22/phase22-90a893e64880b86570f1/checkpoint.pt",
      "artifacts/phase22/phase22-90a893e64880b86570f1/predictions.npz",
      "artifacts/phase22/phase22-90a893e64880b86570f1/subgraph.npz",
      "artifacts/phase22/phase22-960e4134ffd73371802d/checkpoint.pt",
      "artifacts/phase22/phase22-960e4134ffd73371802d/predictions.npz",
      "artifacts/phase22/phase22-960e4134ffd73371802d/subgraph.npz",
      "artifacts/phase22/phase22-9a80eddd6bddc8bcdf8f/checkpoint.pt",
      "artifacts/phase22/phase22-9a80eddd6bddc8bcdf8f/predictions.npz",
      "artifacts/phase22/phase22-9ce1c28999e116b2db81/checkpoint.pt",
      "artifacts/phase22/phase22-9ce1c28999e116b2db81/predictions.npz",
      "artifacts/phase22/phase22-9df5b9e943abc76dc2a8/checkpoint.pt",
      "artifacts/phase22/phase22-9df5b9e943abc76dc2a8/predictions.npz",
      "artifacts/phase22/phase22-9df5b9e943abc76dc2a8/subgraph.npz",
      "artifacts/phase22/phase22-a6c8cd6e2fae7160b774/checkpoint.pt",
      "artifacts/phase22/phase22-a6c8cd6e2fae7160b774/predictions.npz",
      "artifacts/phase22/phase22-a6c8cd6e2fae7160b774/pretrained.pt",
      "artifacts/phase22/phase22-a7381ca3c479f16d893c/checkpoint.pt",
      "artifacts/phase22/phase22-a7381ca3c479f16d893c/predictions.npz",
      "artifacts/phase22/phase22-a7381ca3c479f16d893c/subgraph.npz",
      "artifacts/phase22/phase22-a7e0c08d558de2588fda/checkpoint.pt",
      "artifacts/phase22/phase22-a7e0c08d558de2588fda/predictions.npz",
      "artifacts/phase22/phase22-a7e0c08d558de2588fda/pretrained.pt",
      "artifacts/phase22/phase22-b138467088c1e8060d2d/checkpoint.pt",
      "artifacts/phase22/phase22-b138467088c1e8060d2d/predictions.npz",
      "artifacts/phase22/phase22-b1644b0238432ab104e8/checkpoint.pt",
      "artifacts/phase22/phase22-b1644b0238432ab104e8/predictions.npz",
      "artifacts/phase22/phase22-b1644b0238432ab104e8/subgraph.npz",
      "artifacts/phase22/phase22-b7ed0a62c52b64973177/checkpoint.pt",
      "artifacts/phase22/phase22-b7ed0a62c52b64973177/predictions.npz",
      "artifacts/phase22/phase22-b7ed0a62c52b64973177/subgraph.npz",
      "artifacts/phase22/phase22-c390c5ecc640742c9b1e/checkpoint.pt",
      "artifacts/phase22/phase22-c390c5ecc640742c9b1e/predictions.npz",
      "artifacts/phase22/phase22-c8688d71744ba440a1d5/checkpoint.pt",
      "artifacts/phase22/phase22-c8688d71744ba440a1d5/predictions.npz",
      "artifacts/phase22/phase22-c8688d71744ba440a1d5/subgraph.npz",
      "artifacts/phase22/phase22-c89eeac11caf7b5c0890/checkpoint.pt",
      "artifacts/phase22/phase22-c89eeac11caf7b5c0890/predictions.npz",
      "artifacts/phase22/phase22-c93c561734176014be85/checkpoint.pt",
      "artifacts/phase22/phase22-c93c561734176014be85/predictions.npz",
      "artifacts/phase22/phase22-ca8ef5363c484226af9e/checkpoint.pt",
      "artifacts/phase22/phase22-ca8ef5363c484226af9e/predictions.npz",
      "artifacts/phase22/phase22-caeda6c288f78bd1c5cb/checkpoint.pt",
      "artifacts/phase22/phase22-caeda6c288f78bd1c5cb/predictions.npz",
      "artifacts/phase22/phase22-ce960c3af5d2f9bc2769/checkpoint.pt",
      "artifacts/phase22/phase22-ce960c3af5d2f9bc2769/predictions.npz",
      "artifacts/phase22/phase22-cf5531de5eb8581e63b4/checkpoint.pt",
      "artifacts/phase22/phase22-cf5531de5eb8581e63b4/predictions.npz",
      "artifacts/phase22/phase22-cf5531de5eb8581e63b4/subgraph.npz",
      "artifacts/phase22/phase22-dd6a866cce859b9abc10/checkpoint.pt",
      "artifacts/phase22/phase22-dd6a866cce859b9abc10/predictions.npz",
      "artifacts/phase22/phase22-dd6a866cce859b9abc10/subgraph.npz",
      "artifacts/phase22/phase22-e3711a8bd25802b48256/checkpoint.pt",
      "artifacts/phase22/phase22-e3711a8bd25802b48256/predictions.npz",
      "artifacts/phase22/phase22-e3711a8bd25802b48256/subgraph.npz",
      "artifacts/phase22/phase22-e3e9e7c43735183ae942/predictions.npz",
      "artifacts/phase22/phase22-e3e9e7c43735183ae942/subgraph.npz",
      "artifacts/phase22/phase22-e624ad9d388a068e1f30/checkpoint.pt",
      "artifacts/phase22/phase22-e624ad9d388a068e1f30/predictions.npz",
      "artifacts/phase22/phase22-e624ad9d388a068e1f30/subgraph.npz",
      "artifacts/phase22/phase22-e889fb1edf19d5defb83/checkpoint.pt",
      "artifacts/phase22/phase22-e889fb1edf19d5defb83/predictions.npz",
      "artifacts/phase22/phase22-e889fb1edf19d5defb83/pretrained.pt",
      "artifacts/phase22/phase22-e9a71c171f56cf290254/checkpoint.pt",
      "artifacts/phase22/phase22-e9a71c171f56cf290254/predictions.npz",
      "artifacts/phase22/phase22-f1bab3dfbf9541eb72e4/checkpoint.pt",
      "artifacts/phase22/phase22-f1bab3dfbf9541eb72e4/predictions.npz",
      "artifacts/phase22/phase22-f31057d5c392b8950565/checkpoint.pt",
      "artifacts/phase22/phase22-f31057d5c392b8950565/predictions.npz",
      "artifacts/phase22/phase22-f31057d5c392b8950565/subgraph.npz",
      "artifacts/phase22/phase22-fb39aac0f6f333b9e12c/checkpoint.pt",
      "artifacts/phase22/phase22-fb39aac0f6f333b9e12c/predictions.npz",
      "artifacts/phase22/phase22-fb39aac0f6f333b9e12c/subgraph.npz",
      "artifacts/phase22/phase22-feb4064b69e1ea1b62e6/checkpoint.pt",
      "artifacts/phase22/phase22-feb4064b69e1ea1b62e6/predictions.npz",
      "artifacts/phase22/phase22-feb4064b69e1ea1b62e6/subgraph.npz",
      "artifacts/phase22/phase22-ff18cfe82e692798758c/predictions.npz",
      "artifacts/phase22/phase22-ff18cfe82e692798758c/subgraph.npz",
      "artifacts/phase5/phase5-full-gat-amlsim_stratified_random_v1-s42-14b3f72af8/best.pt",
      "artifacts/phase5/phase5-full-gat-amlsim_stratified_random_v1-s42-14b3f72af8/predictions.npz",
      "artifacts/phase5/phase5-full-gat-amlsim_temporal_v1-s42-ac5ba80e69/best.pt",
      "artifacts/phase5/phase5-full-gat-amlsim_temporal_v1-s42-ac5ba80e69/predictions.npz",
      "artifacts/phase5/phase5-full-gcn-amlsim_stratified_random_v1-s42-85a53a9fe6/best.pt",
      "artifacts/phase5/phase5-full-gcn-amlsim_stratified_random_v1-s42-85a53a9fe6/predictions.npz",
      "artifacts/phase5/phase5-full-gcn-amlsim_temporal_v1-s42-5e80688d37/best.pt",
      "artifacts/phase5/phase5-full-gcn-amlsim_temporal_v1-s42-5e80688d37/predictions.npz",
      "artifacts/phase5/phase5-full-gin-amlsim_stratified_random_v1-s42-9aa955cae8/best.pt",
      "artifacts/phase5/phase5-full-gin-amlsim_stratified_random_v1-s42-9aa955cae8/predictions.npz",
      "artifacts/phase5/phase5-full-gin-amlsim_temporal_v1-s42-e27c0e63f0/best.pt",
      "artifacts/phase5/phase5-full-gin-amlsim_temporal_v1-s42-e27c0e63f0/predictions.npz",
      "artifacts/phase5/phase5-full-graphsage-amlsim_stratified_random_v1-s42-efc7e4887b/best.pt",
      "artifacts/phase5/phase5-full-graphsage-amlsim_stratified_random_v1-s42-efc7e4887b/predictions.npz",
      "artifacts/phase5/phase5-full-graphsage-amlsim_temporal_v1-s42-455449a6c4/best.pt",
      "artifacts/phase5/phase5-full-graphsage-amlsim_temporal_v1-s42-455449a6c4/predictions.npz",
      "artifacts/phase5/phase5-full-skip_gcn-amlsim_stratified_random_v1-s42-388a8101d6/best.pt",
      "artifacts/phase5/phase5-full-skip_gcn-amlsim_stratified_random_v1-s42-388a8101d6/predictions.npz",
      "artifacts/phase5/phase5-full-skip_gcn-amlsim_temporal_v1-s42-014c055447/best.pt",
      "artifacts/phase5/phase5-full-skip_gcn-amlsim_temporal_v1-s42-014c055447/predictions.npz",
      "artifacts/phase6/phase6-full-contrastive_temporal-amlsim_stratified_random_v1-s42-8157a8f681/best.pt",
      "artifacts/phase6/phase6-full-contrastive_temporal-amlsim_stratified_random_v1-s42-8157a8f681/predictions.npz",
      "artifacts/phase6/phase6-full-contrastive_temporal-amlsim_temporal_v1-s42-bc09a33bd1/best.pt",
      "artifacts/phase6/phase6-full-contrastive_temporal-amlsim_temporal_v1-s42-bc09a33bd1/predictions.npz",
      "artifacts/phase6/phase6-full-temporal_gnn-amlsim_stratified_random_v1-s42-d4a39391df/best.pt",
      "artifacts/phase6/phase6-full-temporal_gnn-amlsim_stratified_random_v1-s42-d4a39391df/predictions.npz",
      "artifacts/phase6/phase6-full-temporal_gnn-amlsim_temporal_v1-s42-0f790e78d8/best.pt",
      "artifacts/phase6/phase6-full-temporal_gnn-amlsim_temporal_v1-s42-0f790e78d8/predictions.npz",
      "artifacts/phase6/phase6-full-temporal_transformer-amlsim_stratified_random_v1-s42-1bd79384bb/best.pt",
      "artifacts/phase6/phase6-full-temporal_transformer-amlsim_stratified_random_v1-s42-1bd79384bb/predictions.npz",
      "artifacts/phase6/phase6-full-temporal_transformer-amlsim_temporal_v1-s42-34bfedea4b/best.pt",
      "artifacts/phase6/phase6-full-temporal_transformer-amlsim_temporal_v1-s42-34bfedea4b/predictions.npz",
      "artifacts/phase6/phase6-full-wavelet_temporal-amlsim_stratified_random_v1-s42-bb29ec1c7f/best.pt",
      "artifacts/phase6/phase6-full-wavelet_temporal-amlsim_stratified_random_v1-s42-bb29ec1c7f/predictions.npz",
      "artifacts/phase6/phase6-full-wavelet_temporal-amlsim_temporal_v1-s42-af12816329/best.pt",
      "artifacts/phase6/phase6-full-wavelet_temporal-amlsim_temporal_v1-s42-af12816329/predictions.npz",
      "artifacts/phase7/phase7-canonical-full-cetra_motif-amlsim_temporal_v1-s42-902d221d33/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-asymmetric_focal-amlsim_temporal_v1-s42-bc6485ce93/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-causal_augmentation-amlsim_temporal_v1-s42-b320e9c875/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-cetra_rare-amlsim_temporal_v1-s42-5e3e9b71d1/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-effective_number_bce-amlsim_temporal_v1-s42-0f53406e37/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-focal-amlsim_temporal_v1-s42-d720a4c340/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-graph_transmote_adapted-amlsim_temporal_v1-s42-e0ae4dcc89/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-inverse_frequency_bce-amlsim_temporal_v1-s42-44104a0ecc/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-smote-amlsim_temporal_v1-s42-3080f3c4b1/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-smote_tomek-amlsim_temporal_v1-s42-944934b718/checkpoint.pt",
      "artifacts/phase8/phase8-canonical-canonical-weighted_bce-amlsim_temporal_v1-s42-76a10c7ce9/checkpoint.pt",
      "data/investigations/phase19-provisional-v1-locked/p15-169f6aa4a74eb652c66cfa18/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-23d296c31bd78627efd1cf48/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-25ed4ea719306baf4162d7a3/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-2c2968e36fda3a690839f8ab/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-3368337da0f8f6eb3ab11668/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-48b60a4bce37d7c027914883/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-53dc16809749d6c2c17619cc/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-5628e81ce1276f3da6d200f1/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-58e9bae77946665f85e341d3/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-603089fff10c836ac3097a6b/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-622416b04c925d086cb70785/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-772f2f693a81583f38fe9e5a/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-7c3394e0389b5f8a26c8adc3/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-8c88a2da2c1ba5b7a87e636d/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-8f912024723fdab729b60415/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-bfe50473abf52819ebc96beb/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-d33ba5c661f3a21165f549f8/package.json",
      "data/investigations/phase19-provisional-v1-locked/p15-fdd52edd924573624b74dd98/package.json",
      "data/prepared/amlsim/account_attributes.json",
      "data/prepared/amlsim/alert_typologies.json",
      "data/prepared/amlsim/manifest.json",
      "data/prepared/amlsim/transactions.npz",
      "data/prepared/elliptic/manifest.json",
      "data/prepared/elliptic/transaction_view.npz",
      "data/prepared/ethereum_fraud/account_view.npz",
      "data/prepared/ethereum_fraud/manifest.json"
    ],
    "missing": [],
    "mismatched": []
  },
  "local_state": "AVAILABLE_PARENTS_VERIFIED",
  "PUBLICATION_ARTIFACTS_READY": true,
  "FULL_SCIENTIFIC_EVIDENCE_COMPLETE": false,
  "phase24_audit": false
}
```

## Receipt 42

Command: `.\.venv\Scripts\python.exe -m pytest tests/test_phase23.py tests/test_registries_and_hygiene.py -q`

Exit: `0`; duration: `22.136635400005616`; classification: `ACTUAL_RESULT`.

```text
..............                                                           [100%]
14 passed in 18.70s
```

## Receipt 43

Command: `.\.venv\Scripts\python.exe scripts/validate_phase23.py`

Exit: `0`; duration: `2.511228499992285`; classification: `ACTUAL_RESULT`.

```text
{
  "schema_version": "1.0.0",
  "status": "PASS",
  "errors": [],
  "checked_outputs": 370,
  "local_parents": {
    "verified": [],
    "missing": [],
    "mismatched": []
  },
  "local_state": "NOT_CHECKED",
  "PUBLICATION_ARTIFACTS_READY": true,
  "FULL_SCIENTIFIC_EVIDENCE_COMPLETE": false,
  "phase24_audit": false
}
```

## Final status

See the latest receipt for each command; earlier failures remain part of the verification history. Checks absent from these receipts are not represented as passing.
