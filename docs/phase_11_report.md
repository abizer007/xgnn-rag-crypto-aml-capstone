# Phase 11 — calibration, uncertainty and alert governance

## Ethereum artifact reconstruction

| State | Historical expected | Reconstructed | Match |
| --- | --- | --- | --- |
| mean | 9704e9d3c35d9c221d07448d9a7362c0f9e4bab40a8228b388399f7738e9c11c | 9704e9d3c35d9c221d07448d9a7362c0f9e4bab40a8228b388399f7738e9c11c | True |
| scale | 33a0a68096de6ca0c8dce86b6af115223c1bba0e38475dadc34357c72588f97f | 33a0a68096de6ca0c8dce86b6af115223c1bba0e38475dadc34357c72588f97f | True |

Float64; training split `dead8de6bb63e8e4598eb86cb5689868f9ff37157608765f93e92381f5e1ea91`; feature order `a9d877407bad6dc95de618cadef72fd0c7eab1d79eb85b6cba7253b6308f917d`. Validation/test statistics used: false. Exact checksum-gated historical reconstruction; no new preprocessing policy.

## Validation prediction recovery

| Metric | Historical | Recovered |
| --- | --- | --- |
| balanced_accuracy | 0.988503 | 0.988503 |
| confusion_matrix | {'fn': 4, 'fp': 4, 'tn': 369, 'tp': 322} | {'fn': 4, 'fp': 4, 'tn': 369, 'tp': 322} |
| illicit_f1 | 0.987730 | 0.987730 |
| illicit_pr_auc | 0.999640 | 0.999640 |
| mcc | 0.977006 | 0.977006 |
| positive_prediction_count | 326 | 326 |
| precision | 0.987730 | 0.987730 |
| recall | 0.987730 | 0.987730 |
| roc_auc | 0.999679 | 0.999679 |

Maximum delta 0.0. Prediction SHA256 `f904622dbfcd70c20405e7e9234af007cbf65df7af1791354a85005be698a411`; label `0f4dbc5f0b7c6e566f75f7ff9ab79b1fa7c2ac767088dea5641011ab37c4e1a9`; ID `3c865a5d2a64e94b1f5c3b6fe83f616a28d0f955930363de435ab7eb218e56c5`. Model 90983d5261aa: model fit 0, preprocessor fit API calls 0, test inference 0. Historical statistics were reconstructed from immutable train only.

## 1. Status and scope

GOV-PATH-3 — GOVERNANCE_MODEL_SPECIFIC. Eight tasks complete, P066 partial; exact final checks are recorded in phase_11_verification.md. No predictive model changed. Phase 9 graph explainers and Phase 10 remain evidence-gated.

## 2-5. Entering evidence, eligible models and calibration lineage

ARTIFACT_AUDIT_PASSED. See phase11_artifact_audit.yaml for exact frozen model IDs, validation/test checksums, split fingerprints, label and ID checksums. Eligibility is Ethereum HGB, MDA-F F0 HGB and F1 topology-free native context encoder. Elliptic historical protocol remains excluded; AMLSim synthetic evidence is separate.

CROSS_FITTED_CALIBRATION_ON_REUSED_VALIDATION_PARTITION: validation was used for predictive development; it is out-of-base-fit but not pristine. No original base-model OOF exists.

## 6-9. Methods, Platt, isotonic and validation-only selection

Five stratified folds, seed 42. Select smallest mean fold Brier, with frozen probabilistic tie breakers. All full-validation maps and thresholds freeze before saved-test transformation; no test method promotion. No materiality floor. No ranking optimization.

### elliptic2_feature_hgb — selected isotonic

| Method | CV Brier | Test Brier | LogLoss | ECE | Adaptive ECE | Slope | Intercept | PR-AUC | ROC-AUC |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| identity | 0.070873 | 0.069288 | 0.226046 | 0.143336 | 0.143336 | 1.235922 | -3.144771 | 0.490655 | 0.936506 |
| platt | 0.015571 | 0.015644 | 0.063040 | 0.002030 | 0.002042 | 1.040518 | 0.160517 | 0.490655 | 0.936506 |
| isotonic SELECTED | 0.015485 | 0.015498 | 0.062425 | 0.001816 | 0.002646 | 1.030520 | 0.144848 | 0.457158 | 0.936177 |

### elliptic2_topology_free_native_context — selected platt

| Method | CV Brier | Test Brier | LogLoss | ECE | Adaptive ECE | Slope | Intercept | PR-AUC | ROC-AUC |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| identity | 0.030259 | 0.032074 | 0.125048 | 0.064538 | 0.064538 | 0.963443 | -3.634033 | 0.768496 | 0.988844 |
| platt SELECTED | 0.009594 | 0.009416 | 0.032858 | 0.001850 | 0.001149 | 0.989730 | -0.127272 | 0.768496 | 0.988844 |
| isotonic | 0.009712 | 0.009567 | 0.034497 | 0.001602 | 0.000946 | 0.916323 | -0.158975 | 0.745758 | 0.988318 |

### ethereum_hgb — selected identity

| Method | CV Brier | Test Brier | LogLoss | ECE | Adaptive ECE | Slope | Intercept | PR-AUC | ROC-AUC |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| identity SELECTED | 0.007438 | 0.014910 | 0.062477 | 0.012996 | 0.003933 | 0.693111 | -0.189016 | 0.997612 | 0.997894 |
| platt | 0.008704 | 0.014970 | 0.066124 | 0.014622 | 0.002654 | 0.626855 | -0.053996 | 0.997612 | 0.997894 |
| isotonic | 0.009282 | 0.015869 | 0.257196 | 0.012037 | 0.000291 | 0.172578 | -0.365321 | 0.983872 | 0.990984 |

## 10-12. Reliability, intervals and canonical assessment

Both Elliptic2 models improve Brier and ECE substantially. Ethereum retains identity and shows a test calibration slope below 1 despite very strong discrimination. Isotonic's ties reduce AP; no claim of universal ranking preservation is supported. Equal-width and equal-mass curves with Wilson 95% intervals and class-conditioned histograms are in phase11_reliability.json. Validation curve data are in phase11_validation_diagnostics.json. Plot styling is deferred; complete machine-readable curves are provided. Sparse bins have wide descriptive intervals. No formal significance or bootstrap comparison was run.

## 13-14. Predictive confidence and abstention

Confidence=max(p,1-p), not epistemic uncertainty. Retained-case quality does not erase abstained positives. At 90% target coverage, the topology-free model abstains on 404/415 positives; those cases remain manual-review obligations. This is not successful automatic resolution of rare suspicious cases.

| Model | Target | Coverage | Abstained | Abstained + | Brier retained | Precision | Recall retained | F1 | All-positive capture | Error |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| elliptic2_feature_hgb | 0.950000 | 0.945767 | 991 | 232 | 0.007845 | 0.977778 | 0.240437 | 0.385965 | 0.106024 | 0.008101 |
| elliptic2_feature_hgb | 0.900000 | 0.896459 | 1892 | 291 | 0.005234 | 0.974359 | 0.306452 | 0.466258 | 0.091566 | 0.005311 |
| elliptic2_feature_hgb | 0.800000 | 0.792973 | 3783 | 369 | 0.002947 | 1.000000 | 0.065217 | 0.122449 | 0.007229 | 0.002968 |
| elliptic2_topology_free_native_context | 0.950000 | 0.946861 | 971 | 344 | 0.001371 | 0.927273 | 0.718310 | 0.809524 | 0.122892 | 0.001387 |
| elliptic2_topology_free_native_context | 0.900000 | 0.898375 | 1857 | 404 | 0.000487 | 1.000000 | 0.272727 | 0.428571 | 0.007229 | 0.000487 |
| elliptic2_topology_free_native_context | 0.800000 | 0.798829 | 3676 | 412 | 0.000206 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000206 |
| ethereum_hgb | 0.950000 | 0.953058 | 33 | 15 | 0.005930 | 0.990476 | 0.996805 | 0.993631 | 0.951220 | 0.005970 |
| ethereum_hgb | 0.900000 | 0.893314 | 75 | 34 | 0.003177 | 0.996599 | 0.996599 | 0.996599 | 0.893293 | 0.003185 |
| ethereum_hgb | 0.800000 | 0.751067 | 175 | 83 | 0.000000 | 1.000000 | 1.000000 | 1.000000 | 0.746951 | 0.000000 |

## 15-16. Alert budgets and investigator capacity

LOW/MEDIUM/HIGH scenarios are 1/5/10%; all predefined budgets follow. Thresholds stay unchanged from cross-fitted validation. Nominal budgets differ from actual workload; isotonic ties and distribution shift can cause overruns. See separate ranking and combined-governance tables in the machine-readable capacity artifact.

| Model | Budget | Threshold | Alerts | Fraction | TP | FP | Precision | Recall | Lift nominal | Reviews/TP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| elliptic2_feature_hgb | 0.005000 | 0.739130 | 85 | 0.004652 | 78 | 7 | 0.917647 | 0.187952 | 37.590361 | 1.089744 |
| elliptic2_feature_hgb | 0.010000 | 0.253968 | 163 | 0.008920 | 126 | 37 | 0.773006 | 0.303614 | 30.361446 | 1.293651 |
| elliptic2_feature_hgb | 0.020000 | 0.203704 | 408 | 0.022328 | 188 | 220 | 0.460784 | 0.453012 | 22.650602 | 2.170213 |
| elliptic2_feature_hgb | 0.050000 | 0.102857 | 1036 | 0.056696 | 276 | 760 | 0.266409 | 0.665060 | 13.301205 | 3.753623 |
| elliptic2_feature_hgb | 0.100000 | 0.055195 | 1351 | 0.073934 | 299 | 1052 | 0.221318 | 0.720482 | 7.204819 | 4.518395 |
| elliptic2_feature_hgb | 0.200000 | 0.016484 | 3786 | 0.207191 | 372 | 3414 | 0.098257 | 0.896386 | 4.481928 | 10.177419 |
| elliptic2_topology_free_native_context | 0.005000 | 0.925105 | 94 | 0.005144 | 88 | 6 | 0.936170 | 0.212048 | 42.409639 | 1.068182 |
| elliptic2_topology_free_native_context | 0.010000 | 0.753186 | 201 | 0.011000 | 172 | 29 | 0.855721 | 0.414458 | 41.445783 | 1.168605 |
| elliptic2_topology_free_native_context | 0.020000 | 0.469991 | 391 | 0.021398 | 281 | 110 | 0.718670 | 0.677108 | 33.855422 | 1.391459 |
| elliptic2_topology_free_native_context | 0.050000 | 0.042310 | 967 | 0.052920 | 391 | 576 | 0.404343 | 0.942169 | 18.843373 | 2.473146 |
| elliptic2_topology_free_native_context | 0.100000 | 0.006746 | 1858 | 0.101680 | 407 | 1451 | 0.219053 | 0.980723 | 9.807229 | 4.565111 |
| elliptic2_topology_free_native_context | 0.200000 | 0.002220 | 3676 | 0.201171 | 412 | 3264 | 0.112078 | 0.992771 | 4.963855 | 8.922330 |
| ethereum_hgb | 0.005000 | 0.999981 | 2 | 0.002845 | 2 | 0 | 1.000000 | 0.006098 | 1.219512 | 1.000000 |
| ethereum_hgb | 0.010000 | 0.999974 | 6 | 0.008535 | 6 | 0 | 1.000000 | 0.018293 | 1.829268 | 1.000000 |
| ethereum_hgb | 0.020000 | 0.999970 | 9 | 0.012802 | 9 | 0 | 1.000000 | 0.027439 | 1.371951 | 1.000000 |
| ethereum_hgb | 0.050000 | 0.999959 | 34 | 0.048364 | 34 | 0 | 1.000000 | 0.103659 | 2.073171 | 1.000000 |
| ethereum_hgb | 0.100000 | 0.999950 | 85 | 0.120910 | 85 | 0 | 1.000000 | 0.259146 | 2.591463 | 1.000000 |
| ethereum_hgb | 0.200000 | 0.999944 | 135 | 0.192034 | 135 | 0 | 1.000000 | 0.411585 | 2.057927 | 1.000000 |

## 17-20. Escalation, explanation linkage and cross-task interpretation

P066 is a deterministic local contract only. Existing tracked Ethereum TreeSHAP examples have ID references; other references remain unavailable. No SHAP recomputation. Elliptic2 has no fabricated attribution or graph explanation. Calibrated probabilities are task-specific and do not constitute equivalent evidence across datasets. No case is declared legitimate, criminal or confirmed laundering.

## 21. Hypotheses

| ID | Status | Finding |
| --- | --- | --- |
| H11.1 | NOT_SUPPORTED | Neither calibrator improves Ethereum crossfit Brier. |
| H11.2 | SUPPORTED_CANONICAL_ASSESSMENT | Elliptic2 topology-free Platt improves validation and test Brier. |
| H11.3 | SUPPORTED_CANONICAL_ASSESSMENT | Restricted to topology-free Platt: test probability quality improves with unchanged ranking; not universal. |
| H11.4 | INCONCLUSIVE | Retained quality alone cannot establish benefit when abstention removes rare positives; policy-specific diagnostics only. |
| H11.5 | SUPPORTED_CANONICAL_ASSESSMENT | All reported frozen-threshold scenarios exceed analytical random-review expectation at the same realized alert count. |
| H11.6 | SUPPORTED_SINGLE_PROTOCOL | Deterministic hashes, thresholds, case replay and schema tests; no deployment claim. |

## 22. Claims

| ID | Status | Scope |
| --- | --- | --- |
| C11-1 | NOT_SUPPORTED | Validation-selected identity; both alternatives worsen validation Brier. |
| C11-2 | SUPPORTED | Crossfit selection and single canonical saved-score assessment. |
| C11-3 | NOT_SUPPORTED | Platt preserves order; isotonic creates ties and reduces AP, including selected HGB isotonic. |
| C11-4 | NOT_SUPPORTED | Elliptic2 abstentions contain most positives; manual-review burden must remain visible. |
| C11-5 | SUPPORTED | Experimental per-task scenarios; threshold drift and ties can exceed nominal capacity. |
| C11-6 | SUPPORTED | Local decision contract only; no grounded LLM execution. |

## 23. Compute and credit discipline

CPU only. Recovery 1.820s; calibration 0.598s; assessment 6.622s; validation-curve export 0.994s. Base-model training 0, new test inference 0, CUDA runs 0, large-data rebuilds 0. One replay of 30 tiny calibrator fits exported held-out vectors omitted from the initial freeze output; it reproduced frozen selection evidence and changed no decisions. Peak RAM was not measured (experiment-schema -1 sentinel), VRAM 0. A JSON scientific-notation/YAML parser mismatch blocked the first assessment before reservation or transformation; fixed by parsing JSON natively, with no protocol change. Full regression count and commands are in phase_11_verification.md.

## 24. Limitations

- CROSS_FITTED_CALIBRATION_ON_REUSED_VALIDATION_PARTITION
- NO_ORIGINAL_OOF_BASE_MODEL_PREDICTIONS
- TASK_SPECIFIC_PROBABILITIES_NOT_INTERCHANGEABLE
- MDA_F_SINGLE_SEED_MODEL_PROTOCOL_HELD_OUT_CONFIRMATION
- ELLIPTIC2_SEMANTIC_PROVENANCE_UNRESOLVED
- P066_LLM_EXECUTION_DEFERRED_TO_PHASES_17_19
- PREDICTIVE_CONFIDENCE_NOT_EPISTEMIC_UNCERTAINTY
- NO_PROSPECTIVE_PRODUCTION_POPULATION
- PREVALENCE_SHIFT_MAY_DEGRADE_CALIBRATION
- FINAL_PERFORMANCE_BOOTSTRAP_CONFIDENCE_INTERVALS_REMAIN_PHASE_21
- EXPERIMENTAL_SCENARIOS_NOT_INSTITUTIONAL_STAFFING_POLICY

## 25. Task ledger and source conflicts

| Task | Status |
| --- | --- |
| P060 | complete |
| P061 | complete |
| P062 | complete |
| P063 | complete |
| P064 | complete |
| P065 | complete |
| P066 | partial |
| P067 | complete |
| P068 | complete |

Ledger: {'complete': 48, 'partial': 5, 'planned': 147}; total 200. P060-P065 plus P067-P068 is eight completions, not the brief's seven. Immutable canonical numbering is preserved. Phase 11 bypasses deferred graph-explanation dependencies under the explicit evidence-gated user scope; Phase 9/10 tasks are not promoted.

## 26. Phase 12 readiness

The governed case schema is ready as an input contract. Phase 12 corpus work is not implemented. Downstream consumers must preserve task-specific probability semantics, abstentions and missing explanations. Final performance inference remains Phase 21.

## Repository changes and reproduction

New code: src/cetra_aml/governance.py and governance_reporting.py; schemas: phase11_case and phase11_evidence; targeted tests and Phase 11 validator; evaluation_registry/phase11_* and recovery evidence; docs/phase_11_report.md and risk_governance_contract.md. The ledger and generated execution plan are updated. Existing dirty MDA-E/MDA-F work is preserved.

Clean clone: Python 3.11; `python -m pip install -e ".[dev,phase4,phase5,phase6,phase7,phase8,explainability]"`; run `python -m pytest tests/test_phase11.py -q` and `python scripts/validate_phase11.py`. Real-local recovery additionally requires lawful checksum-matching prepared Ethereum data, immutable indices and the frozen checkpoint; governance needs only registered saved score files and small checkpoints for checksum verification. Commands: `python -m cetra_aml.governance recover`, `audit`, `calibrate`, `assess`, `report`, in order. Completed valid stages verify existing evidence. No caches are rebuilt. Real-local files are ignored, so a clean clone alone cannot reproduce scientific results.

Registered datasets unchanged: Elliptic, Elliptic++, Elliptic2, Ethereum Fraud, AMLSim, IBM AML, AMLworld, IEEE-CIS, PaySim, YelpChi, Amazon Fraud. Unresolved source semantics, dataset terms and missing local primary PDFs remain in source_audit.yaml. Phase 1 itself implemented contracts only: no real integration, training, retrieval index, generated investigation report or dashboard; later phases supply the current research code.
