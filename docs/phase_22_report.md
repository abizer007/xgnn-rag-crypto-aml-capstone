# Phase 22 — Ablation and comparative studies

Decision: **ABLATION-PATH-2 — PARTIAL_CORE_ABLATIONS_COMPONENT_OR_DATA_BLOCKED**.

## Scientific objective and frozen parent

Measure scoped component contributions, preserving negative outcomes. Phase21 evidence and protocol remain unchanged.

Protocol `phase22_protocol_v1`; fingerprint `4c5b501d40f6cad6405281c0958b893608aae974ce2efe2896d95ae90baf7675`; frozen `2026-09-22T05:17:06.668960+00:00`.

Historical test exposure preexists. No pristine confirmatory claim. No test tuning, new data/model download, or Phase23 work.

## Readiness, acceptance and task status

| Task | Exact canonical title | Readiness | Ledger |
|---|---|---|---|
| P169 | GNN Architecture Benchmark | READY_CANONICAL_ABLATION | complete |
| P170 | Temporal Component Ablation | READY_CANONICAL_ABLATION | partial |
| P171 | Contrastive Pretraining Ablation | READY_CANONICAL_ABLATION | complete |
| P172 | KNN Semantic-View Ablation | NOT_EVALUABLE_COMPONENT_ABSENT | partial |
| P173 | Imbalance-Handling Ablation | READY_CANONICAL_ABLATION | complete |
| P174 | Graph-Augmentation Ablation | READY_CANONICAL_ABLATION | complete |
| P175 | Node-versus-Subgraph Prediction Ablation | PARTIAL_COMPONENT_COVERAGE | partial |
| P176 | Post-Hoc-versus-Intrinsic Explanation Ablation | DEPENDENCY_BLOCKED | partial |
| P177 | Explanation-Stability-Loss Ablation | NOT_EVALUABLE_COMPONENT_ABSENT | partial |
| P178 | Motif-Consistency-Loss Ablation | READY_FRAMEWORK_ONLY | partial |
| P179 | Calibration and Abstention Ablation | READY_CANONICAL_ABLATION | complete |
| P180 | Prediction-Only-versus-Explanation-Conditioned Retrieval Ablation | DEPENDENCY_BLOCKED | partial |
| P181 | Dense-versus-Lexical-versus-Hybrid Retrieval Ablation | DEPENDENCY_BLOCKED | partial |
| P182 | Reranker Ablation | DEPENDENCY_BLOCKED | partial |
| P183 | RAG-versus-No-RAG Report Ablation | DEPENDENCY_BLOCKED | partial |
| P184 | Knowledge-Corpus Source Ablation | DEPENDENCY_BLOCKED | partial |
| P185 | Dashboard-Free Core-System Evaluation | READY_CANONICAL_ABLATION | complete |

## P169 — GNN Architecture Benchmark

`gcn` → `graphsage`; COMPARATIVE_STUDY; exact factor: registered GNN architecture.
Variant minus parent AP: {'mean': 0.0003518022624583167, 'std': 0.0016802794900559765, 'median': -2.7016397861110418e-05, 'minimum': -0.0010943458705128298, 'maximum': 0.0032425904203521715}. Classification: UNSTABLE.
historical test exposure single synthetic dataset and temporal split CPU historical seed42 versus CUDA new fits; seed variability not device invariant five-seed dispersion is descriptive, not grouped population inference CuBLAS determinism warnings occurred; no bitwise reproducibility claim
`gcn` → `gat`; COMPARATIVE_STUDY; exact factor: registered GNN architecture.
Variant minus parent AP: {'mean': 0.0019051457713989525, 'std': 0.0025928705716380734, 'median': 0.0011797153178414413, 'minimum': 5.252135713192715e-06, 'maximum': 0.006282561806589424}. Classification: NO_MATERIAL_EFFECT.
historical test exposure single synthetic dataset and temporal split CPU historical seed42 versus CUDA new fits; seed variability not device invariant five-seed dispersion is descriptive, not grouped population inference CuBLAS determinism warnings occurred; no bitwise reproducibility claim
`gcn` → `gin`; COMPARATIVE_STUDY; exact factor: registered GNN architecture.
Variant minus parent AP: {'mean': 0.0017237709170870794, 'std': 0.002970161910244886, 'median': 0.0015604282601038425, 'minimum': -0.0012309914192271112, 'maximum': 0.005396405674713645}. Classification: UNSTABLE.
historical test exposure single synthetic dataset and temporal split CPU historical seed42 versus CUDA new fits; seed variability not device invariant five-seed dispersion is descriptive, not grouped population inference CuBLAS determinism warnings occurred; no bitwise reproducibility claim
`gcn` → `skip_gcn`; COMPARATIVE_STUDY; exact factor: registered GNN architecture.
Variant minus parent AP: {'mean': 0.00031182964681520444, 'std': 0.000666869086409757, 'median': 0.00017175141972828093, 'minimum': -0.0005798584841445137, 'maximum': 0.0012550659923662164}. Classification: UNSTABLE.
historical test exposure single synthetic dataset and temporal split CPU historical seed42 versus CUDA new fits; seed variability not device invariant five-seed dispersion is descriptive, not grouped population inference CuBLAS determinism warnings occurred; no bitwise reproducibility claim

## P170 — Temporal Component Ablation

`motif_full` → `no_temporal_channel`; COMPONENT_ABLATION; exact factor: temporal fusion channel; causal contexts remain mandatory.
Variant minus parent AP: {'mean': -0.06947224726194078, 'std': 0.13996546342379268, 'median': -0.00020530152051533544, 'minimum': -0.3152985972196785, 'maximum': 0.01832246282156018}. Classification: UNSTABLE.
historical test exposure single synthetic dataset and temporal split CPU historical seed42 versus CUDA new fits; seed variability not device invariant five-seed dispersion is descriptive, not grouped population inference CuBLAS determinism warnings occurred; no bitwise reproducibility claim active_channels removes direct temporal fusion weight only; gate network and relation encoder still consume histories; not removal of all temporal information

## P171 — Contrastive Pretraining Ablation

`scratch` → `pretrained`; COMPONENT_ABLATION; exact factor: NT-Xent encoder initialization.
Variant minus parent AP: {'mean': -0.01719939142846231, 'std': 0.019336498088935908, 'median': -0.01729904713599165, 'minimum': -0.04158881108701716, 'maximum': 0.010270929551297547}. Classification: UNSTABLE.
historical test exposure single synthetic dataset and temporal split CPU historical seed42 versus CUDA new fits; seed variability not device invariant five-seed dispersion is descriptive, not grouped population inference CuBLAS determinism warnings occurred; no bitwise reproducibility claim

## P172 — KNN Semantic-View Ablation

NO_REGISTERED_SEMANTIC_KNN_CHANNEL. Required: registered train-only semantic-view model. Metrics unavailable, never zero.

## P173 — Imbalance-Handling Ablation

`weighted_bce_off` → `weighted_bce`; COMPONENT_ABLATION; exact factor: positive-multiplier weighted BCE.
Variant minus parent AP: {'mean': 0.11153543674930644, 'std': 0.0007813231065210082, 'median': 0.11177690239132021, 'minimum': 0.11028577360979985, 'maximum': 0.11227626070450758}. Classification: MATERIAL_POSITIVE.
historical test exposure single synthetic dataset and temporal split CPU historical seed42 versus CUDA new fits; seed variability not device invariant five-seed dispersion is descriptive, not grouped population inference CuBLAS determinism warnings occurred; no bitwise reproducibility claim all five fine-tuning seeds start from the same frozen Phase7 seed42 backbone; not five independently pretrained backbones

## P174 — Graph-Augmentation Ablation

`causal_augmentation_off` → `causal_augmentation`; COMPONENT_ABLATION; exact factor: train-only relation masking.
Variant minus parent AP: {'mean': 0.0006340435806529654, 'std': 0.0005429524858731329, 'median': 0.0007081818328352751, 'minimum': -0.00013071256705093903, 'maximum': 0.0012777584513484208}. Classification: UNSTABLE.
historical test exposure single synthetic dataset and temporal split CPU historical seed42 versus CUDA new fits; seed variability not device invariant five-seed dispersion is descriptive, not grouped population inference CuBLAS determinism warnings occurred; no bitwise reproducibility claim all five fine-tuning seeds start from the same frozen Phase7 seed42 backbone; not five independently pretrained backbones

## P175 — Node-versus-Subgraph Prediction Ablation

`motif_full` → `no_subgraph_bce`; COMPONENT_ABLATION; exact factor: subgraph BCE coefficient only; typology and cross-scale supervision retained.
Variant minus parent AP: {'mean': 0.004060674852736222, 'std': 0.005821517541896242, 'median': 0.0001766796003745963, 'minimum': -0.0002977314993044696, 'maximum': 0.012575363922454015}. Classification: UNSTABLE.
historical test exposure single synthetic dataset and temporal split CPU historical seed42 versus CUDA new fits; seed variability not device invariant five-seed dispersion is descriptive, not grouped population inference CuBLAS determinism warnings occurred; no bitwise reproducibility claim only subgraph BCE ablated; typology/cross-scale remain; not full transaction-only versus dual-task matrix

## P176 — Post-Hoc-versus-Intrinsic Explanation Ablation

INTRINSIC_EXPLANATION_UNAVAILABLE. Required: same-model intrinsic masks and matched post-hoc explanations. Metrics unavailable, never zero.

## P177 — Explanation-Stability-Loss Ablation

NO_REGISTERED_EXPLANATION_STABILITY_LOSS. Required: registered explanation stability objective. Metrics unavailable, never zero.

## P178 — Motif-Consistency-Loss Ablation

MOTIF_CONSISTENCY_CONTRACT_UNRESOLVED. Required: explicit scientific mapping of P178 to an existing objective; cross-scale is probability consistency, not motif consistency. Metrics unavailable, never zero.

## P179 — Calibration and Abstention Ablation

elliptic2_feature_hgb: isotonic; Brier/ECE/AP deltas {'brier': -0.05378987427628604, 'ece': -0.14151985153539529, 'pr_auc': -0.03349662709149259, 'roc_auc': -0.0003286974755331018}. Full frozen coverage, abstention, selective error, review precision/recall and volume scenarios are retained in phase22_p179.json.
elliptic2_topology_free_native_context: platt; Brier/ECE/AP deltas {'brier': -0.02265794881534899, 'ece': -0.0626883324774496, 'pr_auc': 0.0, 'roc_auc': 0.0}. Full frozen coverage, abstention, selective error, review precision/recall and volume scenarios are retained in phase22_p179.json.
ethereum_hgb: identity; Brier/ECE/AP deltas {'brier': 0.0, 'ece': 0.0, 'pr_auc': 0.0, 'roc_auc': 0.0}. Full frozen coverage, abstention, selective error, review precision/recall and volume scenarios are retained in phase22_p179.json.

## P180 — Prediction-Only-versus-Explanation-Conditioned Retrieval Ablation

PHASE16_HUMAN_JUDGMENTS_REQUIRED. Required: completed frozen human qrels and final retriever selection. Metrics unavailable, never zero.

## P181 — Dense-versus-Lexical-versus-Hybrid Retrieval Ablation

PHASE16_HUMAN_JUDGMENTS_REQUIRED. Required: completed frozen human qrels and final retriever selection. Metrics unavailable, never zero.

## P182 — Reranker Ablation

PHASE16_HUMAN_JUDGMENTS_REQUIRED. Required: completed frozen human qrels and final retriever selection. Metrics unavailable, never zero.

## P183 — RAG-versus-No-RAG Report Ablation

PHASE17_PHASE18_REAL_REPORTS_UNAVAILABLE. Required: real paired reports and blinded human assessment. Metrics unavailable, never zero.

## P184 — Knowledge-Corpus Source Ablation

PHASE16_HUMAN_JUDGMENTS_REQUIRED. Required: completed frozen human qrels and final retriever selection. Metrics unavailable, never zero.

## P185 — Dashboard-Free Core-System Evaluation

All 18 before/after hashes identical. Backend loading 0.106453s; dashboard loading/view construction 0.399646s; overhead 0.293193s. Browser/startup and incremental memory not measured.

## Five-seed results and component value

Seeds: 13, 29, 42, 71, 101. No seed was dropped.

| Model | AP mean | SD | Median | Min | Max |
|---|---:|---:|---:|---:|---:|
| gcn | 0.0013764967873352459 | 0.0006093930966120584 | 0.001107799643531843 | 0.0008385262060832596 | 0.002187346658850527 |
| graphsage | 0.001728299049793563 | 0.0013701191877057823 | 0.0011854042833387857 | 0.0007629382051402694 | 0.004081116626435431 |
| gat | 0.003281642558734198 | 0.0027124464917105823 | 0.0030369993934945406 | 0.0008528891429208636 | 0.0073903614501212665 |
| gin | 0.0031002677044223255 | 0.0025012680933311575 | 0.002451955612661344 | 0.0007652720279241639 | 0.006504205318245488 |
| skip_gcn | 0.0016883264341504504 | 0.0008258350905900901 | 0.0014353908740639054 | 0.0010102776258115406 | 0.0031123500680193157 |
| scratch | 0.04153011672170882 | 0.016238881847835136 | 0.042447466636622855 | 0.016744792119629738 | 0.06146982932528207 |
| pretrained | 0.024330725293246508 | 0.009269125846830437 | 0.025148419500631205 | 0.012243568069713297 | 0.037364898986695844 |
| motif_full | 0.09325242287066698 | 0.13772647783645808 | 0.06130577770327881 | 0.002740528058968274 | 0.333865428138755 |
| no_temporal_channel | 0.023780175608726216 | 0.033262422241778306 | 0.008964059963158598 | 0.00408274756531584 | 0.08238479418806183 |
| no_subgraph_bce | 0.0973130977234032 | 0.1368143817824908 | 0.07179094849551124 | 0.0024427965596638046 | 0.3340421077391296 |
| weighted_bce_off | 0.34609834748828144 | 0.0007827184429030467 | 0.3458638543355987 | 0.345509936361688 | 0.3474596209139916 |
| weighted_bce | 0.4576337842375879 | 0.0002519502390652914 | 0.4577453945237914 | 0.45718849626694835 | 0.45778619706619555 |
| causal_augmentation_off | 0.34609834748828144 | 0.0007827184429030467 | 0.3458638543355987 | 0.345509936361688 | 0.3474596209139916 |
| causal_augmentation | 0.34673239106893444 | 0.000705909119445843 | 0.34662078356451576 | 0.34585874997750105 | 0.34782269082118494 |

## Bootstrap and statistical results

Prediction-level CIs and p-values are withheld: Phase21 established no validated AMLSim dependence groups. Zero resamples and zero tests executed; Holm adjustment is unavailable. Paired five-seed summaries are descriptive. Statistical-ready gate intentionally fails.

## Negative findings

49 run(s) predict zero positives at 0.5. Negative and sign-changing effects are retained in phase22_negative_findings.json. No retuning to rescue collapse. Components with no material observed gain may still have unresolved uncertainty; no equivalence claim.

## Compute and resources

{'new_fits': 60, 'reused_fits': 10, 'new_pretraining_stages': 4, 'cuda_runs': 60, 'cpu_runs': 10, 'training_seconds': 747.2851686000067, 'pretraining_seconds': 34.445321600011084, 'inference_seconds': 16.022019099938916, 'failed_runs': 0, 'ooms': 0}

Per-run parameter counts, runtime, process-lifetime peak RAM, CUDA allocated/reserved peaks, predictions, labels, IDs, traces and checkpoints are bound in phase22_runs. Device active GPU-hours and incremental RAM were not measured.

## Hypotheses and claims

Preregistered questions remain in phase22_hypotheses.yaml. Descriptive outcomes and blocked claims are in research_claims_phase22.yaml. No global architecture winner or cross-dataset mean. AMLSim results do not prove real blockchain effectiveness.

## Upstream gates and limitations

Phase16 final human qrels and canonical retriever are absent. Phase17 has zero real reports; Phase18 has zero real semantic/human report assessments. No partial labels, LLM judge or report fixtures were used as scientific evidence. P172/P177 components are absent. P178 cross-scale probability loss is not silently renamed motif consistency. P170 and P175 provide partial component coverage. Historical CPU seed42 and new CUDA fits limit seed-variance interpretation. Python 3.12 environment inherited despite Python 3.11 project convention.

## Ledger and Phase23 readiness

P001-P200 exactly once: {'complete': 105, 'PARTIAL': 4, 'planned': 36, 'partial': 55}; total 200. Only P169-P185 changed. Generated master plan must be rendered from YAML.
Core publication-artifact readiness: True, limited to explicit partial/blocked rows. Full scientific readiness: false. No Phase23 execution.

## Repository tree and authoritative artifacts

```text
src/cetra_aml/evaluation/phase22/
src/cetra_aml/schemas/phase22_ablation_result.schema.json
scripts/{run_phase22,validate_phase22}.py
tests/test_phase22.py
evaluation_registry/phase22_*
evaluation_registry/research_claims_phase22.yaml
artifacts/phase22/  (ignored local scores/checkpoints)
planning/master_work_breakdown.yaml
docs/{phase_22_report,phase_22_verification,master_execution_plan}.md
```

All eleven registered datasets remain: Elliptic, Elliptic++, AMLSim, IBM AML, Elliptic2, Ethereum Fraud, AMLworld, IEEE-CIS, PaySim, YelpChi, Amazon Fraud Graph. Existing source rights, missing primary evidence and feature-semantics issues remain in research_registry/source_audit.yaml.

## Verification and clean-clone reproduction

Exact commands, outputs, exit codes and failures: evaluation_registry/phase22_verification.json and docs/phase_22_verification.md. Expected failing readiness gates are not passes.

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_phase22.py -q
.\.venv\Scripts\python.exe scripts/validate_phase22.py
# Restore lawfully acquired checksum-matching private artifacts before real-local execution.
.\.venv\Scripts\python.exe scripts/run_phase22.py --train --resume
.\.venv\Scripts\python.exe scripts/run_phase22.py --p179
.\.venv\Scripts\python.exe scripts/run_phase22.py --p185
.\.venv\Scripts\python.exe scripts/run_phase22.py --report
.\.venv\Scripts\python.exe scripts/render_master_plan.py
.\.venv\Scripts\python.exe scripts/validate_phase22.py --real-local
```

Clean clone cannot reproduce private local scores/data/checkpoints by itself. No download is performed. e56f40a and pre-existing dirty edits are preserved; new work remains unstaged/uncommitted. Phase1 itself implements no real data integration, training, retrieval index, generated report or dashboard.

## Component value summary

Effects below are variant minus parent; removal variants are not component-inclusion effects.

| Component comparison | Scope | AP effect | Stability | Compute effect | Status |
|---|---|---:|---|---|---|
| P169-graphsage | AMLSim temporal transactions | 0.0003518022624583167 | SD 0.0016802794900559765 | mean measured training delta -2.1271117750002304 s; historical reuse excluded | UNSTABLE |
| P169-gat | AMLSim temporal transactions | 0.0019051457713989525 | SD 0.0025928705716380734 | mean measured training delta 0.6960027749883011 s; historical reuse excluded | NO_MATERIAL_EFFECT |
| P169-gin | AMLSim temporal transactions | 0.0017237709170870794 | SD 0.002970161910244886 | mean measured training delta -2.1185743500100216 s; historical reuse excluded | UNSTABLE |
| P169-skip_gcn | AMLSim temporal transactions | 0.00031182964681520444 | SD 0.000666869086409757 | mean measured training delta -1.8304416750033852 s; historical reuse excluded | UNSTABLE |
| P171-pretrained | AMLSim temporal transactions | -0.01719939142846231 | SD 0.019336498088935908 | mean measured training delta -0.8031099250147236 s; historical reuse excluded | UNSTABLE |
| P170-no_temporal_channel | AMLSim temporal transactions | -0.06947224726194078 | SD 0.13996546342379268 | mean measured training delta -1.0049140749979415 s; historical reuse excluded | UNSTABLE |
| P175-no_subgraph_bce | AMLSim temporal transactions | 0.004060674852736222 | SD 0.005821517541896242 | mean measured training delta -0.44054287500330247 s; historical reuse excluded | UNSTABLE |
| P173-weighted_bce | AMLSim temporal transactions | 0.11153543674930644 | SD 0.0007813231065210082 | mean measured training delta -5.81661727498431 s; historical reuse excluded | MATERIAL_POSITIVE |
| P174-causal_augmentation | AMLSim temporal transactions | 0.0006340435806529654 | SD 0.0005429524858731329 | mean measured training delta 4.699767799989786 s; historical reuse excluded | UNSTABLE |

## Architecture parameters, runtime and secondary metrics

| Architecture | Parameters | Mean ROC-AUC | Mean F1 | Mean MCC | New training seconds | Historical seed42 seconds |
|---|---:|---:|---:|---:|---:|---:|
| gcn | 1521 | 0.4604225693851423 | 0.0007028889561702282 | -0.0018990717381199569 | 10.796483600017382 | 7.615055600064807 |
| graphsage | 1841 | 0.4355937795714234 | 0.0037492968070926627 | -0.00048739438627332435 | 2.28803650001646 | 4.846855500014499 |
| gat | 1585 | 0.5727463132922512 | 0.002789647822224136 | -0.0016257481475631316 | 13.580494699970586 | 35.648841799935326 |
| gin | 2067 | 0.5630640238802325 | 0.0012143046086797015 | 0.00031076778987635897 | 2.3221861999772955 | 5.348546999972314 |
| skip_gcn | 1841 | 0.5208852193031732 | 0.003201514287125494 | 0.0034115348368113966 | 3.474716900003841 | 7.646424299920909 |

Historical CPU and new CUDA times are different execution conditions. Concurrent local verification may affect measured wall time. No device-independent speed claim.

## Additional scope disclosures

CuBLAS emitted determinism warnings during CUDA execution; seed control does not imply bitwise reproducibility. Phase8 five-seed fine-tuning holds the Phase7 seed42 backbone fixed. Relation masking changes ephemeral training relation-feature values, adds/removes zero raw nodes or edges and generates zero synthetic records; the total changed relation-value count was not instrumented. No new graph, temporal, or semantic component was created for these comparisons.
