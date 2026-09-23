# Phase 21 — Unified evaluation and research validation

Decision: **EVAL-PATH-2 — PARTIAL_PREDICTIVE_EVALUATION_COMPUTE_OR_DATA_BLOCKED**. Predictive and statistical lanes have bounded evidence; full scientific readiness is **false**. No Phase22 execution.

## 1. Scientific objective
Test task-specific predictive performance, generalization, graph utility and uncertainty without forcing a graph-positive conclusion. No universal AML guilt probability or global cross-dataset average.

## 2. Upstream gates
Phase16 human qrels and a canonical retriever remain unavailable. Phase17 has zero real reports. Phase18 has no real report/human quality assessment. No partial annotations were read. Phase19 packages and Phase20 engineering remain provisional.

## 3. Protocol
Frozen fingerprint: `03139268052be5859235f51081a1832404fe2d6e6863256b658e22c62bca8d80`. Date: 2026-09-20T05:07:18.915493+00:00. Raw-score replay and canonical retraining followed freeze. Historical test exposure was already known, so this is not pristine confirmatory evidence.

## 4. Dataset/task matrix
See `evaluation_registry/phase21_dataset_matrix.yaml` for all 11 registered datasets. Native transaction, account and component tasks remain distinct. Local preparation does not settle dataset-file licensing.

## 5. Eligibility
46 checksum-verified saved prediction/checkpoint pairs: Elliptic, Elliptic++, Ethereum Fraud, Elliptic2 and AMLSim. Phase7/8 aggregates are historical references; their exported embeddings are not full raw predictions. Other registered datasets have no eligible frozen canonical models.

## 6. Unified predictive metrics
46 raw-score sets recomputed. AP is primary; ROC-AUC, minority precision/recall/F1, MCC, Brier, ten-bin ECE, prevalence and positive counts are exported. Undefined denominators are null, including MCC and precision under zero-positive collapse. Fixed 0.5 decision threshold; no test calibration.

## 7. Five-seed predictive results
Seeds: 13, 29, 42, 71, 101. Seven existing seed42 artifacts reused; 28 new fits succeeded. Hyperparameters and validation selection policies stayed frozen. No identical successful seed was retrained.

| Dataset | Model | AP mean | SD | Median | Min | Max |
|---|---|---:|---:|---:|---:|---:|
| elliptic | feature_baseline | 0.537159 | 0.001494 | 0.537007 | 0.534861 | 0.538542 |
| elliptic | gcn | 0.091332 | 0.051502 | 0.058772 | 0.047058 | 0.151946 |
| elliptic | temporal_gnn | 0.222064 | 0.154080 | 0.208385 | 0.067927 | 0.391319 |
| elliptic | cetra_motif_elliptic | 0.263868 | 0.205622 | 0.354909 | 0.041306 | 0.444686 |
| elliptic | cetra_rare_adapted | 0.234342 | 0.071965 | 0.237669 | 0.133099 | 0.335574 |
| ethereum_fraud | random_forest | 0.996567 | 0.000244 | 0.996640 | 0.996220 | 0.996846 |
| ethereum_fraud | histogram_gradient_boosting | 0.997612 | 0.000000 | 0.997612 | 0.997612 | 0.997612 |

Per-seed metrics, checkpoint/prediction bindings, validation traces and resources are retained in `phase21_seed_results.json` and `phase21_seed_runs/`. Neural seed42 is historical CPU; the four new neural seeds use CUDA. These distributions include a device difference and cannot isolate pure seed variance. Zero HGB SD reflects identical fitted predictions under this configuration, not certainty about future populations.

## 8. Temporal generalization
Random-versus-temporal AP deltas are in `phase21_temporal_results.json`. These are descriptive differences across different test populations. New five-seed studies cover the frozen temporal Elliptic split only. Train-only preprocessing and strict time ordering were checked before new fits.

## 9. Rolling-fold evaluation
Existing MDA-C fold/control evidence is retained as historical development/rolling evidence, not a new pristine prospective experiment. No iid interpretation of overlapping folds.

## 10. Inductive evaluation
NOT_EVALUABLE_VALID_SPLIT_UNAVAILABLE. Unique transaction or component rows do not demonstrate unseen-account isolation.

## 11. Typology-held-out evaluation
Historical AMLSim fan-in holdout evidence is linked, including confusion metrics and limitations. Simulator alerts are not real criminal truth; unseen-class supervised macro-F1 is not invented.

## 12. Cross-dataset transfer
TRANSFER_NOT_EVALUABLE_FEATURE_SEMANTICS. No verified shared representation or unit/target mapping. No concatenation or zero-filling of semantically absent fields.

## 13. Bitcoin-to-Ethereum stress
No scientifically defensible shared correspondence between anonymous Bitcoin transaction features and Ethereum account aggregates was established. No score was forced.

## 14. Graph utility
Matched MDA-E real/no-edge/shuffled development controls are preserved with provenance. Real-minus-no-edge was negative across three prior development seeds. These are not new final-test graph-utility estimates. Feature versus GCN comparisons do not isolate topology.

## 15. Explanations
Model-appropriate Ethereum TreeSHAP diagnostics are retained from Phase9A. Feature-attribution connectedness is NOT_APPLICABLE; no intrinsic graph masks, causal SHAP interpretation, or human investigator usefulness claim.

## 16. RAG evaluation
P160: DEPENDENCY_BLOCKED_PHASE16. Wrapper requires completed frozen qrels, selected retriever, final metrics, query-family and sensitivity evidence. No relevance proxies.

## 17. Generated-report evaluation
P161: DEPENDENCY_BLOCKED_PHASE17_PHASE18. Zero real reports and no human report assessment. Phase18 infrastructure is reused as the future interface; no Qwen recovery or LLM-as-human judge.

## 18. Operational latency
New training and batch inference wall times are separate from historical Phase19 pre-report and Phase20 dashboard measurements. Cold-start and full-pipeline latency are unavailable, never zero.

## 19. RAM and VRAM
New receipts record process-lifetime peak working set and CUDA allocated/reserved peaks. Peaks include shared process history and cannot be interpreted as stage increments. Historical tracemalloc figures remain distinct.

## 20. Robustness
Six frozen seed42 Ethereum tests: HGB and random forest at 5%, 15%, 30% missing measurements. Replaced transformed values with train means (zero), preserved labels, recorded clean-parent bindings, changed counts and AP deltas. No adversarial evasion instructions or invented graph edits.

## 21. Fairness and governance
Frozen Phase11 capacity/abstention evidence is preserved by model/task. This is operational governance, not demographic fairness. Deprioritized, abstained and below-threshold entities are not automatically benign. New subgroup analysis remains incomplete.

## 22. Bootstrap
2,000 deterministic percentile resamples, 95% intervals, seed 210167. Elliptic resamples whole native time steps; Ethereum resamples benchmark accounts. Intervals are conditional on group independence; few temporal blocks and unobserved cross-account relations limit inference. Undefined replicates are counted, not silently replaced. Elliptic2 and AMLSim intervals are withheld without suitable bound dependence groups.

## 23. Significance and effect sizes
Five frozen seed42 paired comparisons, two-sided group score permutation with 2,000 draws and Holm correction. Confidence intervals use paired grouped bootstrap. Seed-level tests are not substituted for prediction-level inference.

| Dataset | A minus B | AP effect | Raw p | Holm p | 95% CI |
|---|---|---:|---:|---:|---|
| ethereum_fraud | histogram_gradient_boosting - random_forest | 0.001392 | 0.400800 | 1.000000 | [0.000048, 0.003470] |
| elliptic | feature_baseline - gcn | 0.489881 | 0.092954 | 0.371814 | [0.002528, 0.712482] |
| elliptic | temporal_gnn - gcn | 0.344261 | 0.005997 | 0.029985 | [-0.014435, 0.574446] |
| elliptic | cetra_motif_elliptic - temporal_gnn | -0.036410 | 0.967516 | 1.000000 | [-0.054588, 0.002313] |
| elliptic | cetra_rare_adapted - cetra_motif_elliptic | -0.132255 | 0.915542 | 1.000000 | [-0.233606, 0.054063] |

Non-significance does not establish equivalence. Seed42 paired inference and five-run dispersion answer different questions.

## 24. Hypotheses
The five primary model comparisons were frozen in the protocol. `phase21_hypotheses.yaml` records all outcomes. Other observations are descriptive, not retrospectively preregistered hypotheses.

## 25. Claims
See `research_claims_phase21.yaml`. No global novelty, state-of-the-art, deployment, universal graph benefit or cross-chain success claim.

## 26. Negative findings
11 saved result sets predicted zero positives at 0.5. Temporal Elliptic neural models show large between-run variability. The feature baseline exceeds the registered GCN in this bounded study. Matched historical graph controls do not establish universal topology gains. Non-significant statistical comparisons remain visible.

## 27. Limitations
- No full scientific readiness: human retrieval/report evidence missing
- No pristine-test claim; upstream test exposures precede Phase21
- Five-seed neural aggregates mix historical CPU seed42 and new CUDA runs; variation is not pure seed uncertainty
- No repeated CUDA seed42 parity smoke was run; successful initial full-batch execution is not a separately recorded smoke
- Python 3.12 scientific environment inherited; Python 3.11 not used
- Elliptic2 large-context five-seed extension outside bounded compute set
- No new rolling, inductive or typology execution; historical evidence explicitly separated
- No transfer without feature and unit semantics
- Process-lifetime RAM peak is not per-stage incremental peak
- No full pipeline latency without report generation
- No human interpretability or demographic fairness claims
- Source and dataset-file rights issues unchanged

## 28. P151-P168 exact status

| Task | Exact canonical title | Status |
|---|---|---|
| P151 | Unified Predictive Evaluation Framework | complete |
| P152 | PR-AUC and Minority-Class Performance Evaluation | complete |
| P153 | Temporal Generalization Evaluation | complete |
| P154 | Rolling-Fold Evaluation | partial |
| P155 | Inductive Unseen-Entity Evaluation | partial |
| P156 | Held-Out Laundering-Typology Evaluation | partial |
| P157 | Cross-Dataset Transfer Evaluation | partial |
| P158 | Bitcoin-to-Ethereum Stress Evaluation | partial |
| P159 | Explanation Evaluation Framework | partial |
| P160 | RAG Retrieval Evaluation Framework | partial |
| P161 | Generated-Report Evaluation Framework | partial |
| P162 | Operational Latency and Throughput Evaluation | partial |
| P163 | Peak RAM and VRAM Evaluation | partial |
| P164 | Robustness and Adversarial-Camouflage Evaluation | partial |
| P165 | Fairness and Governance Diagnostics | partial |
| P166 | Five-Seed Experimental Protocol | complete |
| P167 | Bootstrap Confidence-Interval Analysis | complete |
| P168 | Statistical Significance and Effect-Size Analysis | complete |

## 29. P001-P200 coverage
Exact case-sensitive totals: `{'complete': 99, 'PARTIAL': 4, 'planned': 53, 'partial': 44}`; 200 tasks. Only P151-P168 statuses/artifacts changed. All other task records equal the saved baseline. Source interpretation is recorded in SRC-PHASE21-SCOPE.

## 30. Phase22 readiness
PARTIAL. Do not execute P169+. Resolve transfer/inductive evidence gaps, dependent human studies and remaining evaluation lanes before any full-phase claim.

## 31. Compute and failures
28 new fits, seven seed42 reuses, 46 prediction replays, six robustness cells, five statistical comparisons. Training wall time: 77.948s. CUDA neural fits: 16. OOMs: 0. GPU active hours and CPU processor time were not measured. All run receipts use the experiment schema.

## 32. Verification
Exact commands, outputs and exit codes are in `evaluation_registry/phase21_verification.json` and `docs/phase_21_verification.md`. A full-scientific-ready validator failure is expected and required; it is not counted as a passing readiness gate.

## 33. Repository tree and changed artifacts
```text
src/cetra_aml/evaluation/phase21/  # contracts, audit, metrics, seeds, statistics, lanes, reporting, validation
src/cetra_aml/schemas/phase21_result.schema.json
scripts/{run_phase21,validate_phase21}.py
tests/test_phase21.py
evaluation_registry/phase21_* and research_claims_phase21.yaml
evaluation_registry/phase21_{runs,seed_runs,statistics_runs}/
artifacts/phase21/  # ignored local predictions/checkpoints
planning/master_work_breakdown.yaml
docs/{master_execution_plan,phase_21_report,phase_21_verification}.md
research_registry/source_audit.yaml
data_registry/dataset_roles.yaml and src/cetra_aml/data/local.py  # generated investigation infrastructure
tests/{test_phase3,test_registries_and_hygiene}.py  # infrastructure/environment regression fixes
```

Registered datasets: Elliptic, Elliptic++, Elliptic2, Ethereum Fraud, AMLSim, IBM AML, AMLworld, IEEE-CIS, PaySim, YelpChi, Amazon Fraud. Existing primary-source, dataset-file terms and feature-semantic issues remain unresolved; see source_audit.yaml.

## 34. Clean-clone reproduction and worktree
Use the existing scientific `.venv`, not `.venv-dashboard`. A clean clone requires the exact lawfully acquired ignored prepared data, splits, checkpoints and predictions named by the protocol. Offline validation cannot reconstruct these data. No downloads were performed.
```powershell
.venv/Scripts/python.exe -m pytest tests/test_phase21.py -q
.venv/Scripts/python.exe scripts/run_phase21.py --audit --resume
.venv/Scripts/python.exe scripts/run_phase21.py --predictive --resume
.venv/Scripts/python.exe scripts/run_phase21.py --five-seed --resume
.venv/Scripts/python.exe scripts/run_phase21.py --statistics --resume
.venv/Scripts/python.exe scripts/run_phase21.py --robustness --resume
.venv/Scripts/python.exe scripts/run_phase21.py --report
.venv/Scripts/python.exe scripts/validate_phase21.py --real-local --require-predictive-ready --require-statistical-ready
```

No reset, clean, restore, stage, commit or push was performed by this agent. At continuation, the earlier Phase21 work was already consolidated in external commit e56f40a; the final follow-up edits remain unstaged and uncommitted. Phase1 itself implements contracts only: no real data integration, training, retrieval index, generated report or dashboard; those capabilities belong to later phases.
