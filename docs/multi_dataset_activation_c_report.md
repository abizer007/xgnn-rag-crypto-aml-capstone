# Multi-Dataset Activation C report

## 1. Sprint status

MDA-C implementation and real rolling development are complete. Four forward folds and all three
graph controls ran on Elliptic steps 1–41. Steps 42–49 were not accessed. This is development
evidence, not a pristine-test result. Phase 9, calibration, transfer, final multi-seed evaluation,
RAG, and dashboard work were not started.

## 2. Why the project pivoted after MDA-B

MDA-B's strict-temporal PR-AUCs were 0.536940 for the feature baseline, 0.391319 for the temporal
GNN, 0.354909 for portable CETRA, and 0.222654 for RARE-Adapted. The result supported useful
temporal signal relative to static GNNs but not uniform graph dominance. MDA-C therefore anchored
predictions to the independent feature expert and allowed only bounded, reliability-controlled
temporal correction.

## 3. Literature audit

FG-EGCN is a direct broad precedent for temporal graph encoding, residual feature preservation,
and node-wise gating on Elliptic. EvolveGCN is temporal graph precedent. A recent strict-inductive
preprint motivates, but does not prove locally, the graph-liability question. EvoluNet and GCAL are
future transfer references only. The candidate novelty ledger remains `PENDING_VERIFICATION`; no
global novelty or state-of-the-art claim is made.

## 4. CETRA-GUARD architecture

The feature expert is the frozen-family HGB model over 93 strict local attributes. The temporal
expert is the MDA-B temporal core. A 113-parameter gate receives 12 online-safe reliability fields.
For feature logit \(s_f\), temporal logit \(s_t\), and correction bound \(\tau\):

\[
g=\sigma(G(r)),\quad \Delta=\tau\tanh(s_t-s_f),\quad
s_{guard}=s_f+g\Delta.
\]

The selected candidate is `guard-tau1-h2`: \(\tau=1\), no-harm weight 2, correction weight 0.01,
margin 0, seed 42. The full objective and fallback proof are in
`docs/cetra_guard_architecture.md`.

## 5. Rolling temporal protocol

The registry fingerprint is
`20fcbbbb670205ace93f6d3fa2ac845cdc401283b6d4ddb9ff9e745184df02fb`.

| Fold | Train steps | Future steps | Train +/− | Future +/− |
|---|---:|---:|---:|---:|
| F1 | 1–17 | 18–23 | 1,379 / 15,476 | 703 / 4,922 |
| F2 | 1–23 | 24–29 | 2,082 / 20,398 | 789 / 3,112 |
| F3 | 1–29 | 30–35 | 2,871 / 23,510 | 773 / 4,081 |
| F4 | 1–35 | 36–41 | 3,644 / 27,591 | 493 / 5,995 |

The gate bootstrap uses experts trained on steps 1–11 and predictions from 12–17. All expert
evidence consumed by the gate is earlier-only OOF evidence.

## 6. Feature expert results

Feature HGB achieves mean PR-AUC 0.948054, median 0.958441, worst-fold 0.891493, mean ROC-AUC
0.986439, mean F1@0.5 0.847901, and mean alert rate 0.110401. It remains the strongest model.

## 7. Temporal expert results

The temporal expert achieves mean PR-AUC 0.616847, worst-fold 0.482468, mean ROC-AUC 0.823684,
mean F1@0.5 0.260915, and mean alert rate 0.022447. It exceeds the MDA-B static-GNN range but does
not approach the rolling feature expert.

## 8. Fusion results

Naive logit averaging reaches mean PR-AUC 0.942663; the static gate reaches 0.935029; the
reliability gate reaches 0.941317; and CETRA-GUARD reaches 0.946494. GUARD improves over the other
fusion variants and the temporal expert, but remains 0.001560 below the feature expert.

## 9. Primary rolling result table

| Method | Mean PR-AUC | Median | Worst fold | Std | Mean ROC-AUC | Mean F1 | Alert rate | Runtime s* |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Feature | 0.948054 | 0.958441 | 0.891493 | 0.034351 | 0.986439 | 0.847901 | 0.110401 | 3.0254 |
| Temporal | 0.616847 | 0.621853 | 0.482468 | 0.108010 | 0.823684 | 0.260915 | 0.022447 | 0.0706 |
| Naive fusion | 0.942663 | 0.945975 | 0.892891 | 0.033255 | 0.983848 | 0.829199 | 0.101236 | 0.0706 |
| Static gate | 0.935029 | 0.931299 | 0.892968 | 0.036594 | 0.982684 | 0.831922 | 0.104120 | 1.2292 |
| Reliability gate | 0.941317 | 0.943643 | 0.892977 | 0.032961 | 0.983735 | 0.848244 | 0.111236 | 1.1960 |
| CETRA-GUARD | 0.946494 | 0.954826 | 0.891654 | 0.033926 | 0.985947 | 0.848056 | 0.110350 | 1.1631 |

\*Component-local measured development wall time; feature/temporal expert refit cost is reported
separately in the compute section. It is not an end-to-end production latency comparison.

## 10. Graph falsification

| Graph variant | Mean PR-AUC | Worst fold | Mean F1 | Graph utility delta |
|---|---:|---:|---:|---:|
| No edge | 0.945096 | 0.892520 | 0.847559 | real − none = 0.001399 |
| Shuffled | 0.946467 | 0.892184 | 0.847407 | real − shuffled = 0.000027 |
| Real | 0.946494 | 0.891654 | 0.848056 | — |

Real edges beat both controls in only one of four folds. The registered conclusion is
`GRAPH_STRUCTURE_VALUE_NOT_SUPPORTED`; the tiny positive aggregate deltas are not treated as
stable topology value.

## 11. Drift analysis

Mean feature drift by fold is 0.858874, 0.928862, 0.880888, and 0.779053. Gate correlation with
feature drift is −0.0628, with native time −0.0977, and with graph support −0.1003. These weak
development associations are insufficient for a strong shift-utility claim. Reproducible fold
data is in `evaluation_registry/mda_c_drift_analysis.json`.

## 12. Gate behavior

Across future folds, mean gate is 0.205761, median 0.009092, and standard deviation 0.327879;
65.52% of gates are below 0.1 and 9.51% exceed 0.9. The gate is heterogeneous, not constant, but
high gate bins do not identify regions where the temporal expert beats the feature expert. Gate
values are diagnostics, not explanations or calibrated probabilities.

## 13. Graph utility analysis

Known illicit examples have mean gate 0.088032 and mean absolute correction 0.065400; known licit
examples have mean gate 0.223690 and mean absolute correction 0.220633. The feature expert exceeds
both temporal and GUARD performance in every gate bin. This rejects a global graph-superiority
claim and does not establish a selective graph-benefit region.

## 14. AMLSim diagnostic

No frozen AMLSim test was rerun or modified. Existing validation-only temporal evidence records
PR-AUC 0.030913 and ROC-AUC 0.959038 on `amlsim_temporal_v1`, but a compatible cross-fitted feature
expert, gate distribution, and graph controls are unavailable. The domain-conditional graph-value
question is therefore `INCONCLUSIVE`, not a transfer result.

## 15. Failure cases

Hashed target identifiers are registered for feature-correct/temporal-wrong,
temporal-correct/feature-wrong, GUARD-correct/both-wrong, GUARD-harmed-feature, large correction,
high drift, low support, and high disagreement cases. No raw transaction values are stored in the
registry. Full numeric branch outputs are local ignored artifacts with checksums in the evidence.

## 16. Hypotheses

| Hypothesis | Status |
|---|---|
| H-C1: GUARD exceeds temporal | SUPPORTED_DEVELOPMENT |
| H-C2: reliability correction exceeds naive fusion | SUPPORTED_DEVELOPMENT |
| H-C3: gate is heterogeneous | SUPPORTED_DEVELOPMENT |
| H-C4: real topology beats controls | NOT_SUPPORTED |
| H-C5: correction changes systematically with reliability/drift | INCONCLUSIVE |
| H-C6: conservative residual improves worst-fold harm | NOT_SUPPORTED |

## 17. Candidate research claims

C-C1 remains supported by MDA-B. C-C3 has development support only relative to naive fusion.
C-C4 and C-C6 are not supported. C-C2 and C-C5 remain inconclusive. No development finding is
called proven or statistically significant.

## 18. Candidate novelty

The ledger explicitly records FG-EGCN overlap. The combined external cross-fitted feature anchor,
bounded logit correction, causal reliability, no-harm pressure, and graph-control contract remains
an in-house candidate combination requiring literature audit. The name CETRA-GUARD is not a
novelty claim.

## 19. Compute

Neural work ran on an NVIDIA GeForce RTX 4050 Laptop GPU with 6141 MiB VRAM, driver 592.82,
PyTorch 2.8.0+cu128, CUDA runtime 12.8, compute capability 8.9, FP32, and zero canonical CPU
fallbacks or CUDA OOMs. Peak temporal allocation/reservation was 733.228/940.0 MiB; peak gate
allocation/reservation was 20.220/44.0 MiB. Across five real-edge expert blocks, feature fit+score
used 4.0292 s and temporal training 2.9658 s. A bounded sparse-GCN fixture measured 0.1941 s on CPU
and 0.0390 s on GPU (4.97× engineering speedup, 33.699 MiB peak allocation).

## 20. Limitations and MDA-D decision

Limitations are post-MDA-B method design, no pristine new Elliptic test, one canonical seed, no
significance study, no calibration, no transfer, development-set candidate selection, and an
inconclusive AMLSim compatibility diagnostic.

The evidence selects **C-PATH-4 — Feature-first**. The next sprint should use the feature detector
as the transaction-prediction backbone, preserve temporal/graph models for structural and
explanation tasks, and avoid claiming graph superiority. MDA-D should first test a source-faithful
feature-first adaptation on Ethereum with graph unavailable/fail-closed, then separately evaluate
sampled Elliptic2 structural transfer for subgraph reasoning. AMLSim→Elliptic graph transfer should
not be prioritized until a compatible validation-only feature/gate contract and real-edge control
advantage exist.

Authoritative machine evidence is `evaluation_registry/mda_c_evidence.json`. The architecture
contract is `docs/cetra_guard_architecture.md`. Historical Phase 5–MDA-B evidence remains unchanged.
