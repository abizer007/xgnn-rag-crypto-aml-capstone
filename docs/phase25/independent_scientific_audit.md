# Phase 25A Independent Scientific Audit

## Decision

The repository contains substantial engineering and bounded scientific evidence, but it is not in a
condition that supports broad GNN, CETRA-MoTIF, CETRA-RARE, CETRA-GUARD, graph-explanation, or RAG
effectiveness claims. The most damaging confirmed defect is inadequate neural training: several
Elliptic runs were still improving at their final allowed epoch. The strongest existing feature-only
baseline remains materially stronger than the registered Elliptic neural models under their
historical protocol, but those neural models were not given a defensible convergence budget.

No verbatim external review or numbered ten-item criticism list exists in the repository. Exact
review wording is therefore `NOT_VERIFIABLE`. The matrix below operationalizes the ten issue
categories stated in the Phase 25A brief. This boundary is registered as
`SRC-PHASE25A-REVIEW-BOUNDARY`.

## Criticism verification matrix

| # | Operational criticism | Classification | Evidence and conclusion | Corrective experiment |
|---|---|---|---|---|
| 1 | Principal GNNs were not trained to defensible convergence | `CONFIRMED` | `configs/models/phase5/full.yaml` uses 3 epochs/patience 2; Phase 6 uses 2/1; Phase 7 and 8 use 5/2; `configs/models/mda_b/canonical.yaml` uses 12/3. In `evaluation_registry/phase21_seed_results.json`, GCN seeds 13 and 29, temporal seeds 13/29/71/101, and MoTIF seeds 71/101 selected epoch 12 of 12. Checkpoint restoration exists; the binding defect is budget/patience. | 100-200 epoch, patience-20, validation-AP runs across five seeds. |
| 2 | The project never had working CUDA execution | `INCORRECT` as a blanket claim; historical GPU underuse is `PARTIALLY_CONFIRMED` | Phases 5-8 canonical evidence is CPU. MDA-B never transfers model/data to CUDA. However, `docs/multi_dataset_activation_c_report.md` records RTX 4050 CUDA operation, Phase 21 records 16 CUDA fits, and Phase 22 records 60. Those phases did not measure live utilization, temperature, power, or active GPU hours and used under about 1.2 GiB. | Fail-closed CUDA protocol with live telemetry and one exclusive GPU queue. |
| 3 | CETRA-MoTIF relation-channel evidence establishes a harmful component | `PARTIALLY_CONFIRMED` | `docs/phase_7_report.md` reports validation AP 0.002724 for the full model versus 0.221898 without relation. But `src/cetra_aml/models/cetra_motif.py` still feeds inactive-channel embeddings into the fusion-gate input before masking output logits, so the ablation is not a strict removal and inactive channels can receive gradients. This is strong optimization-sensitivity evidence, not causal component attribution. | Repair inactive-channel isolation, add gradient tests, then paired five-seed convergence runs. |
| 4 | CETRA-RARE materially improves over ordinary weighting | `CONFIRMED` as an unsupported contribution claim | `docs/phase_8_report.md` gives temporal AP 0.489978 for RARE versus 0.488925 for inverse-frequency BCE, a single-seed +0.001053 difference, while random-split RARE is worse. All cited methods collapse to F1 0 at threshold 0.5. Phase 21 Elliptic RARE is a different adapter and has no matched five-seed inverse-frequency comparator. | Independent-backbone, five-seed matched loss comparison with validation thresholds and effect intervals. |
| 5 | CETRA-GUARD predictive or graph-topology superiority is established | `CONFIRMED` as unsupported | `evaluation_registry/mda_c_evidence.json` records feature HGB AP 0.948054 versus GUARD 0.946494; real/no-edge/shuffled GUARD AP is 0.946494/0.945096/0.946467, with real winning both controls in only one of four folds. The gate uses fixed 120-epoch training without preserved curves/checkpoints. | Nested or independent confirmation with preserved checkpoints, matched controls, and uncertainty. |
| 6 | Elliptic evaluation is unreliable | `PARTIALLY_CONFIRMED` | The immutable temporal split, unknown-label exclusion, train-only preprocessing, and locked-test firewall are real safeguards. Yet historical neural runs use 12 epochs/patience 3, fixed threshold 0.5, and an already exposed test set. The task differs from common published Elliptic protocols. Conclusions are valid only within the registered protocol and cannot establish general feature-model superiority. | Development-only convergence, topology, threshold, and five-seed study before any new locked assessment. |
| 7 | Graph controls and leakage controls are absent | `INCORRECT` as a blanket claim; adequacy is `PARTIALLY_CONFIRMED` | MDA-C and MDA-E contain real/no-edge/shuffled controls and train/validation boundaries. But MDA-E `none` replaces destinations with sources rather than deleting edges, so it is not a literal no-edge control. `docs/phase_24_leakage_audit.md` remains partial for model-specific visibility, class weights, resampling, aliases, and reconstructed causal provenance. No evidence proves leakage occurred. | Version explicit `real`, literal `no_edge`, and seeded `shuffled` semantics and rerun them identically. |
| 8 | There is no multi-seed or statistical evidence | `INCORRECT` as a blanket claim; reliability limitations are `PARTIALLY_CONFIRMED` | Phase 21 uses seeds 13/29/42/71/101, grouped bootstrap/permutation, and Holm correction. Neural seed 42 is historical CPU while new seeds are CUDA, so seed and device are confounded. MoTIF and temporal variability is large. Some inference signals disagree, including a corrected p-value below 0.05 with a bootstrap interval crossing zero. AMLSim and Elliptic2 intervals are withheld where valid dependence groups are absent. | Uniform-device five-seed runs and dependence-aware paired inference with discrepancies investigated, not averaged away. |
| 9 | Explainability is genuinely evaluated for the graph models | `CONFIRMED` as a graph-XAI deficiency; feature-XAI absence is `INCORRECT` | `evaluation_registry/phase9a_evidence.json` contains real Ethereum HGB TreeSHAP additivity and stability evidence for 703 test explanations. No intrinsic graph masks, counterfactual validation, explanation-stability loss, or human investigator usefulness study exists for GNNs. Gate weights are diagnostics, not explanations. | Same-checkpoint graph explanation fidelity/stability followed by blinded human usefulness assessment. |
| 10 | Retrieval and grounded-report effectiveness is established | `CONFIRMED` as unsupported | Retrieval, citation-lineage, and report-safety infrastructure exists. Phase 16 has zero completed human qrels; Phase 17 produced zero real reports after six Qwen failures; Phase 18 uses fixtures only. `docs/phase_24_grounding_audit.md` verifies structural lineage for 18 sources, 603 chunks, and 228 saved results but explicitly cannot establish semantic quality. | Complete frozen qrels, select a retriever, generate real reports, and run blinded support/quality assessment. |

## Additional scientific risks

- `temporal_gnn` is overloaded. The AMLSim Phase 6 implementation is a GRU history encoder; the
  Elliptic portable model is an MLP over engineered temporal context. Neither is temporal graph
  message passing. Future reports must state the implementation rather than rely on the alias.
- `illicit_pr_auc` in legacy metrics is sklearn average precision, not trapezoidal PR-AUC. Phase 25
  records `average_precision` explicitly and treats the historical name as a legacy alias only.
- Fixed 0.5 thresholds hide severe operational collapse. Phase 11 contains leakage-controlled
  calibration and capacity logic, but it was never attached to the priority GNNs.
- The clean-clone reproduction audit remains blocked by offline dependency reconstruction, private
  local inputs, and an intentionally dirty worktree overlay.

## Priority conclusion

Long-budget convergence must precede new architectural claims. MoTIF ablations require an
implementation repair before scientific reuse. RARE and GUARD claims must remain narrow or
unsupported. The shortest legitimate path to end-to-end investigation evidence is a validated
graph model, intrinsic graph explanations, frozen human retrieval judgments, real generated reports,
and blinded human assessment; more infrastructure alone will not close those evidence gaps.
