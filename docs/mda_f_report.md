# MDA-F confirmation report

## 1. Status and scientific purpose

Status: COMPLETE. Decision: F-PATH-1_TOPOLOGY_FREE_CONFIRMED. MDA-F confirms an existing native/context representation outside P001-P200. This is the final predictive confirmation before governance.

## 2. Why topology rescue ended after MDA-E

GRAPH_VALUE_NOT_SUPPORTED remains authoritative. Real minus no-edge AP was negative in all three MDA-E seeds. No real or shuffled topology model was run in MDA-F.

## 3. Exact meaning of topology-free

The selected F1 is SparseSubgraphClassifier under source-self-edge control. It consumes native node fields and component/context membership, plus source incidence through the self-message presence mask. It ignores native edge values, original destinations, core masks, labels and numeric component IDs in forward. Mean/std pooling feeds the existing head. See mda_f_topology_free_semantics.md for the node+edge audit and residual graph-derived inputs. The node-only self-neighbor mean equals the node state where a selected outgoing edge exists; multiplicity cancels except floating-point effects. Arbitrary source reassignment is not an invariance claim.

## 4. Data and artifact lineage

Index: e21081c98ae2e33f03e5d4754f411ce846bd3b87c51d96c770107fb43fce3419

Context: 7fa950fa7f9293288ea15318f0d9fd29210c1fb8861af856e3a62009185ae616

Packed: b56cde01b316dd2b395654430fd1e402946ea5d5ae1ed30c3da0f8ed0af78920

Preprocessing: 560039c5ded86c96283a0f0512cf1dc7c0a21cd03df951c4996698c0e2ee35c5. Existing artifacts were reused; no index, incidence or context rebuild was performed. Neural data path: BOUNDED_CONTEXT_GLOBAL_MEMMAP.

## 5. Test-exposure audit

MODEL_PROTOCOL_HELD_OUT. MDA-D evaluated the same immutable component split using core-only representations without MDA-E native attributes/context. Its failure motivated later native activation. Thus the dataset test was previously exposed at model/aggregate level; the native protocol was developed without its test metrics. See mda_f_test_exposure_audit.yaml.

## 6. Representation reachability audit

Node and edge perturbations change the audited node+edge fixture logit; changing original targets does not. Source reassignment changes the logit. The selected node-only CPU/CUDA fixture tests node reachability, target invariance, role-mask exclusion and optimizer tensor placement. Adam moment tensors reside on CUDA; its non-capturable scalar step counter may reside on CPU and is not a fallback computation.

## 7. Feature provenance audit

NO_DIRECT_KNOWN_PROXY_FOUND, with SEMANTIC_PROVENANCE_UNRESOLVED. Read the feature provenance report for inventory and exclusions. Anonymized native fields cannot be certified free of latent annotation or dataset construction signals.

## 8. Shortcut/concentration audit

| View | Fields | Validation AP | Validation ROC-AUC | Training s |
| --- | --- | --- | --- | --- |
| top_1 | 1 | 0.152233 | 0.651509 | 1.309239 |
| top_5 | 5 | 0.189565 | 0.734699 | 0.999635 |
| top_10 | 10 | 0.356016 | 0.890679 | 1.404537 |
| top_25 | 25 | 0.445438 | 0.929364 | 3.180441 |
| all | 551 | 0.478628 | 0.936481 | 92.602709 |
| all_minus_top_1 | 550 | 0.475454 | 0.934984 | 61.807224 |
| all_minus_top_5 | 546 | 0.485754 | 0.940411 | 63.308695 |
| all_minus_top_10 | 541 | 0.395913 | 0.921446 | 63.217330 |

DISTRIBUTED_PREDICTIVE_SIGNAL. All diagnostics used train/validation only; no model input was selected using test.

## 9. Edge-attribute isolation

| Seed | Node-only AP | Node+edge AP | Absolute delta | Relative delta | ROC delta | F1 delta | MCC delta |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 42 | 0.766967 | 0.795601 | 0.028634 | 0.037334 | 0.001128 | 0.089828 | 0.071397 |
| 123 | 0.754096 | 0.789835 | 0.035739 | 0.047393 | 0.000625 | -0.003339 | -0.000288 |
| 3407 | 0.800688 | 0.815295 | 0.014606 | 0.018242 | -0.000479 | 0.026132 | 0.021137 |

Decision: EDGE_ATTRIBUTE_VALUE_NOT_SUPPORTED.

{
  "direction_consistency": "ALL_POSITIVE",
  "maximum_absolute_pr_auc_delta": 0.03573880639802862,
  "mean_absolute_pr_auc_delta": 0.02632631621492591,
  "median_absolute_pr_auc_delta": 0.028633663456118286,
  "median_relative_pr_auc_delta": 0.03733361561207301,
  "minimum_absolute_pr_auc_delta": 0.014606478790630817
}

Three positive deltas missed the 5% median relative floor. Existing node-only and edge-aware classes differ in parameterization, so the comparison is not a strictly architecture-matched causal attribution of edge features.

## 10. Development model selection

The preregistered fallback selected node-only F1 because the edge-value materiality gate failed. Canonical seed is 42, never the highest-scoring seed. Its validation reference is the median over seeds 42, 123 and 3407.

## 11. Frozen configurations

| ID | Class | Config fingerprint | Checkpoint fingerprint | Seed |
| --- | --- | --- | --- | --- |
| F0 | HistGradientBoostingClassifier | 17f992acf18c7a5cad07090cc37c6f27c2bb831144eccec84f65a8bb38614a5a | cca9d73e26ef044cd08e5092d3c0c94feb24f7ac1cdc716c38029ee1146fb5fc | 42 |
| F1 | SparseSubgraphClassifier | ec2083846bd1b088b07b282ae0342133d26b65d33623a00ca0d20404f7c7822f | e7252875ce605cbe1ee4b3e4149692a691605048821632089f5f2e9689f6a2b7 | 42 |

Freeze timestamp: 2026-09-05T04:34:47.527686+00:00. HGB: 200 iterations, LR .08, 31 leaves, L2 1, balanced class weighting. F1: hidden 48, two layers, three epochs, batch 1024, LR .001, dropout .1, FP32, Adam and train-derived positive class weight.

## 12. Test firewall

CANONICAL_TEST_EXECUTED; FROZEN before access; two reservations, each executed once; pre-freeze native test access false; zero invalidations. Persisted reservations reject duplicate test inference.

## 13. Canonical HGB result

| Method | Validation reference AP | Test AP | PR lift | ROC-AUC | Precision | Recall | F1 | F2 | MCC | Balanced accuracy | Specificity | Alerts | Alert fraction | Inference s | Peak VRAM bytes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Feature HGB | 0.478628 | 0.490655 | 21.604170 | 0.936506 | 0.156955 | 0.804819 | 0.262682 | 0.440866 | 0.327138 | 0.852180 | 0.899541 | 2128 | 0.116456 | 3.104127 | 0 |
| Topology-Free Node Context Encoder | 0.766967 | 0.768496 | 33.837887 | 0.988844 | 0.361314 | 0.954217 | 0.524156 | 0.718433 | 0.574105 | 0.957509 | 0.960802 | 1096 | 0.059979 | 0.885674 | 43790336 |

Both models use bounded context and node attributes; F0 also uses native edge summaries. Neither uses cross-node message passing. All probabilities are uncalibrated. Full confusion matrices, support and probability summaries are in the two canonical result JSONs.

## 14. Canonical topology-free result

F1 results appear alongside F0 above. See mda_f_f1_canonical_result.json for all metrics and resource records. F1 uses no edge attribute values; source incidence remains available through self-message presence.

## 15. Generalization gap

| Model | Validation AP | Test minus validation | Retention |
| --- | --- | --- | --- |
| F0 | 0.478628 | 0.012027 | 1.025128 |
| F1 | 0.766967 | 0.001528 | 1.001993 |

Only raw gaps are reported; no post-test generalization categories were invented.

## 16. Cross-dataset interpretation

Elliptic: transaction target, historical feature-first evidence. Ethereum: account target, HGB supported. Elliptic2: component target, this confirmation. AMLSim: synthetic transaction/alert tasks, historically stronger graph ranking. Metrics and label semantics are not averaged. See mda_f_cross_dataset_evidence.yaml.

## 17. Research hypotheses

| Hypothesis | Status |
| --- | --- |
| H-F1 | SUPPORTED_SINGLE_SEED_TEST |
| H-F2 | NOT_SUPPORTED |
| H-F3 | SUPPORTED_SINGLE_SEED_TEST |
| H-F4 | SUPPORTED_DEVELOPMENT |
| H-F5 | SUPPORTED_DEVELOPMENT |
| H-F6 | SUPPORTED_SINGLE_SEED_TEST |

## 18. Research claims

See research_claims_mda_f.yaml. Claims are restricted to single-seed confirmation and three-seed development. There is no architecture novelty, causal, universal graph-failure, or final statistical inference claim.

## 19. Limitations

Random component split; same dataset family; MDA-D prior test exposure; native protocol selected without native test metrics; single canonical seed; three development seeds; unresolved native semantics and dataset terms; parameterization differences in isolation comparison; validation reuse for model selection; no OOF protocol, final significance, calibration, human explanation evaluation, or causal claims.

## 20. Phase 11 eligibility

| Model | Eligibility |
| --- | --- |
| amlsim_models | SYNTHETIC_ONLY_SEPARATE_GOVERNANCE_ROLE |
| elliptic2_feature_hgb | ELIGIBLE |
| elliptic2_topology_free_native_context | ELIGIBLE |
| elliptic_feature_hgb | HISTORICAL_EVIDENCE_PROTOCOL_REVIEW_REQUIRED |
| ethereum_hgb | ELIGIBLE |

Train predictions are in-sample and unsuitable for calibration fitting. Validation predictions are out-of-fit but were used for development selection; disclose this reuse. Test predictions are assessment only. OOF predictions are unavailable. Phase 11 must freeze its own calibration protocol before final assessment.

## 21. F-PATH decision

F-PATH-1_TOPOLOGY_FREE_CONFIRMED. Phase 11 should evaluate Platt and isotonic calibration, calibration quality, uncertainty, abstention and capacity-aware thresholds for eligible detectors. Phase 9B stays closed and Phase 10 deferred. No Phase 11 code was executed.

## 22. Compute

```json
{
  "canonical_inference_seconds": 3.9898010000179056,
  "canonical_test_models": 2,
  "cuda_oom_count": 0,
  "development_gpu_seconds": 38.73757089997525,
  "new_neural_development_trials": 3,
  "packed_cache_fingerprint": "b56cde01b316dd2b395654430fd1e402946ea5d5ae1ed30c3da0f8ed0af78920",
  "peak_allocated_vram_bytes": 43790336,
  "peak_reserved_vram_bytes": 60817408,
  "selected_data_path": "BOUNDED_CONTEXT_GLOBAL_MEMMAP",
  "silent_cpu_fallback": false
}
```

RTX 4050 Laptop GPU, driver 592.82, PyTorch 2.8.0+cu128, CUDA runtime 12.8. Three new neural training runs; three MDA-E node+edge trials reused. CPU concentration runtime: 208.61520120000932 seconds. The main evidence compute peaks above cover canonical inference only. The full compute audit records development peaks of 145356800 allocated and 165675008 reserved bytes; measured stage time totals 252.314 seconds. Whole-sprint wall time, peak RAM, per-run start timestamps, and score-export time were not recorded and remain UNKNOWN, not estimates. Initial module startup on the resumed host was slow; human interruption time is excluded from compute totals. See evaluation_registry/mda_f_compute_audit.json and the 12 schema-valid experiment records.

## 23. Verification and reproduction

See mda_f_verification.md for exact commands and observed results. Clean clone: Python 3.11, install -e .[dev,phase4,phase5,phase6,phase7,phase8,explainability], then pytest and validators. Real reproduction additionally requires lawful checksum-matching source data, immutable split artifacts, MDA-E caches and checkpoints. Run audit-representation, audit-provenance, edge-isolation, freeze, test using scripts/run_mda_f.py, in that order. Existing completed commands reuse evidence; duplicate inference is rejected. No raw data or checkpoints are committed.

Ledger: 40 complete, 4 partial, 156 planned, 200 total. Registered datasets remain the existing 11; none added. Repository additions live under configs/models/mda_f, src/cetra_aml/evaluation, schemas, scripts, tests, evaluation_registry and docs. Phase 1 itself implemented contracts only: no real data integration, training, retrieval index, generated investigation report or dashboard. Later phases provide the existing research implementations.
