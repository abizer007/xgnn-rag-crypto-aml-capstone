# Phase 9A — Feature-First Explainability

## 1. Status and scope

Phase 9 is **PARTIAL / EVIDENCE-GATED**. P046 and P050 are complete for the supported frozen Ethereum HGB. P043-P045 and P047-P049/P051 remain planned; no graph, attention, edge, or subgraph explainer was executed.

## 2. Why Phase 9 is evidence-gated

MDA-D supports the Ethereum HGB but did not establish material Elliptic2 graph value. The project therefore explains the supported account-level model and defers graph explainers until MDA-E activates native attributes and bounded context.

## 3. Supported explainee

- Model: `mda-d-ethereum_fraud-histogram_gradient_boosting-90983d5261aa`
- Model fingerprint: `1007927e0197851c1d22ab5f3087287443816995f44eaa7bd14efead986b9f29`
- Frozen prediction parity: EXACT_PREDICTION_PARITY (maximum probability difference 0)
- Canonical benchmark scope: strong discrimination on this source-constructed benchmark, not "Ethereum fraud is solved."

## 4. Literature audit

The registered audit covers SHAP, TreeSHAP, official TreeExplainer behavior, causal/dependence caveats, the original Ethereum study, and quantitative explanation evaluation. SHAP/TreeSHAP are established methods; Phase 9A makes no XAI-method novelty claim.

## 5. Ethereum feature provenance

All source fields are registered in `evaluation_registry/ethereum_feature_provenance.yaml`. The HGB uses 34 numeric fields. `Index`, `Address`, `FLAG`, categorical token-name fields, and train-all-missing/constant fields are excluded. Many field semantics remain `SEMANTICS_UNVERIFIED`; names and units are not expanded into invented AML meanings.

## 6. Shortcut / leakage audit

No direct target-label proxy was found among the 34 inputs. High univariate discrimination is a shortcut/sampling diagnostic, not leakage proof.

| Feature | Oriented PR-AUC | Oriented ROC-AUC | Status |
|---|---:|---:|---|
| ERC20_min_val_rec | 0.856761 | 0.862025 | NO_SHORTCUT_SIGNAL |
| ERC20_avg_val_rec | 0.830678 | 0.856264 | NO_SHORTCUT_SIGNAL |
| total_ether_received | 0.823283 | 0.851733 | NO_SHORTCUT_SIGNAL |
| avg_val_received | 0.791533 | 0.825552 | NO_SHORTCUT_SIGNAL |
| max_value_received | 0.789340 | 0.814491 | NO_SHORTCUT_SIGNAL |
| Total_ERC20_tnxs | 0.727730 | 0.785881 | NO_SHORTCUT_SIGNAL |
| ERC20_uniq_rec_addr | 0.712555 | 0.777932 | NO_SHORTCUT_SIGNAL |
| ERC20_uniq_rec_contract_addr | 0.679990 | 0.763980 | NO_SHORTCUT_SIGNAL |
| ERC20_uniq_rec_token_name | 0.679844 | 0.763972 | NO_SHORTCUT_SIGNAL |
| ERC20_total_Ether_received | 0.744471 | 0.758980 | NO_SHORTCUT_SIGNAL |

Dataset construction combines community-flagged and selected normal accounts. Performance may reflect behavioral and source/sampling differences.

## 7. SHAP implementation

SHAP 0.49.1 `TreeExplainer` explains the exact fitted scikit-learn HGB on CPU. Canonical attributions use interventional TreeSHAP in probability space.

## 8. Background/reference policy

The canonical reference is a deterministic, label-agnostic sample of 512 training accounts. Validation/test accounts never enter the background. Candidate sizes were selected from train/validation explanation evidence only before test explanation.

## 9. Dependence assumptions

Interventional SHAP may form combinations that do not respect account-feature correlations. Tree-path-dependent raw-score SHAP is therefore reported only as a dependence-assumption sensitivity view; raw magnitudes across output spaces are never compared.

## 10. Additivity verification

Probability reconstruction: maximum error 0.000831, mean error 1.18e-06, violations 0 at tolerance 0.01. This verifies additive score reconstruction, not human interpretability.

## 11. Global explanations

| Rank | Feature | Semantic family | Mean |SHAP| | Mean signed SHAP |
|---:|---|---|---:|---:|
| 1 | Total_ERC20_tnxs | TRANSACTION_COUNTS | 0.175897 | 0.028499 |
| 2 | ERC20_min_val_rec | TOKEN_ACTIVITY | 0.077973 | 0.008107 |
| 3 | Time_Diff_between_first_and_last_(Mins) | TEMPORAL_ACTIVITY | 0.045906 | -0.008793 |
| 4 | Unique_Received_From_Addresses | INCOMING_VALUE | 0.033654 | 0.001665 |
| 5 | avg_val_received | INCOMING_VALUE | 0.030720 | 0.005083 |
| 6 | total_transactions_(including_tnx_to_create_contract) | TRANSACTION_COUNTS | 0.030454 | 0.003235 |
| 7 | total_ether_received | INCOMING_VALUE | 0.022017 | 0.003406 |
| 8 | ERC20_max_val_rec | TOKEN_ACTIVITY | 0.013388 | -0.000468 |
| 9 | ERC20_avg_val_sent | OUTGOING_VALUE | 0.012167 | -0.001344 |
| 10 | Avg_min_between_received_tnx | TEMPORAL_ACTIVITY | 0.011830 | -0.000560 |

The complete ranking and class-conditional signed attribution fields are in `evaluation_registry/phase9a_global_shap.json`.

## 12. Source-paper comparison

[
  {
    "source_paper_feature": "Time difference between first and last transaction",
    "local_source_column_mapping": "Time_Diff_between_first_and_last_(Mins)",
    "local_shap_rank": 3,
    "alignment_status": "ALIGNED",
    "plausibility_only_not_correctness_proof": true
  },
  {
    "source_paper_feature": "Total Ether balance",
    "local_source_column_mapping": "total_ether_balance",
    "local_shap_rank": 11,
    "alignment_status": "PARTIALLY_ALIGNED",
    "plausibility_only_not_correctness_proof": true
  },
  {
    "source_paper_feature": "Minimum value received",
    "local_source_column_mapping": "min_value_received",
    "local_shap_rank": 13,
    "alignment_status": "PARTIALLY_ALIGNED",
    "plausibility_only_not_correctness_proof": true
  }
]

This is an external plausibility comparison, not proof of explanation correctness. The source XGBoost and current frozen HGB protocols are not metric-equivalent.

## 13. Local explanation cohort

All 703 canonical test accounts were explained. Tracked, schema-valid records cover all errors plus four algorithmically selected correct examples; the complete privacy-preserving JSONL is a local ignored artifact.

## 14. False-positive explanations

All 5 source-negative/model-positive cases are included, with hashed ID, probability, top increasing/decreasing model evidence, raw/missing state, training percentile, SHAP value, and provenance.

## 15. False-negative explanations

All 6 source-positive/model-negative cases are included. Wording describes source benchmark labels and model evidence, never legal conclusions.

## 16. Background stability

Kendall W 0.992778; mean pairwise Spearman 0.992398; top-5 Jaccard 0.840351; top-10 Jaccard 0.905263. These are development diagnostics, not completion of formal Phase 10 stability evaluation.

## 17. Dependence sensitivity

Spearman 0.982582; Kendall tau 0.907308; top-5 Jaccard 1.000000; local top-5 Jaccard 0.672272; sign agreement 0.894821.

## 18. Feature-concentration analysis

| Policy | Features | PR-AUC | ROC-AUC | F1 |
|---|---:|---:|---:|---:|
| top_1 | 1 | 0.929266 | 0.948313 | 0.849693 |
| top_3 | 3 | 0.992795 | 0.993347 | 0.943854 |
| top_5 | 5 | 0.998901 | 0.999021 | 0.980092 |
| top_10 | 10 | 0.999704 | 0.999745 | 0.993884 |
| all | 34 | 0.999640 | 0.999679 | 0.987730 |
| all_minus_top_1 | 33 | 0.999656 | 0.999696 | 0.990769 |
| all_minus_top_3 | 31 | 0.999309 | 0.999391 | 0.986260 |
| all_minus_top_5 | 29 | 0.998467 | 0.998594 | 0.978462 |

These models were trained and evaluated on train/validation only. No subset was evaluated on locked test.

## 19. Investigator explanation schema

The versioned schema separates source raw value, missing/zero status, transformed model input, training percentile, SHAP contribution, lineage fingerprints, privacy hash, and non-causal/legal flags. The deterministic summary language says a feature changed the model score relative to the training reference; it cannot say the feature caused illicit behavior.

## 20. Compute

CPU TreeSHAP runtime 6.127968 seconds (114.72 instances/s). CUDA availability is recorded but CUDA was not used.

## 21. Hypotheses

See `evaluation_registry/phase9a_hypotheses.yaml`; no hypothesis uses "proven."

## 22. Research claims

See `evaluation_registry/research_claims_phase9a.yaml`. Every candidate claim is non-causal, non-legal, and limited to this frozen model/benchmark/single seed.

## 23. Limitations

Single dataset; one frozen model family and seed; source-constructed benchmark; correlated features; incomplete source semantics; SHAP is non-causal; no human study; no calibration; no graph explanation; no Phase 10 matched-budget comparison; no general deployment-validity claim.

## 24. Phase 9 task status

P046 and P050 are complete. P043-P045 and P047-P049/P051 remain planned/evidence-gated. Phase 9 overall remains partial.

## 25. Next scientific gate

MDA-E must activate Elliptic2's 43 native background-node fields, 95 native background-edge fields, a disk-backed background index, deterministic bounded one-hop context, and feature/no-edge/shuffled graph-utility controls. Phase 9B graph explainers require a supported graph predictor after that gate.

Decision: **XAI-PATH-2_SHORTCUT_DOMINATED**.
