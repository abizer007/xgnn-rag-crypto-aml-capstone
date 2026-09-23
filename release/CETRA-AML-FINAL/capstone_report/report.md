# CETRA-AML Final Capstone Report

## Executive summary

CETRA-AML is a research system for cryptocurrency AML prediction and investigation support. The delivered record combines data contracts, dataset-specific predictive pipelines, temporal and graph experiments, rare-event methods, governance interfaces, a versioned evidence corpus, retrieval infrastructure, and a local dashboard. Its final scientific state is deliberately partial. The paper and this report communicate the subset of claims that survived the final audit; they do not convert missing human evaluation or resource-blocked generation into success.

The final phase used independent codepaths to check split membership, frozen prediction parity, publication bindings, source/chunk lineage, and claim preservation. A separate clean environment was created, but required dependencies could not be installed offline. P194 retains explicit coverage gaps in full feature and graph derivation review. These limits are part of the final record. The project did not run new training, inference, retrieval, statistical experiments, or report-provider calls during final delivery.

Ledger at generation: `{'complete': 117, 'PARTIAL': 4, 'planned': 21, 'partial': 58}`. Audit gate: AUDIT-GATE-2. Full scientific readiness: false. Delivery acceptance is reported in the Phase 24 readiness record.

## 1. Problem, motivation and objectives

An investigation-support system must do more than rank examples. It must identify the target being predicted, disclose uncertainty, show appropriate explanatory context, and preserve the provenance of any evidence presented to a reviewer. Cryptocurrency datasets make this difficult because transaction, address, component, and simulator targets are not interchangeable. A model can perform well within one label construction while saying little about another chain or an operational AML decision.

The approved objectives therefore combine reproducible predictive research with auditable interfaces. The original architecture programme included motif-temporal learning, rare-event intervention, graph controls, evidence retrieval, and grounded reports. The final project scope follows actual evidence instead of assuming that every planned stage succeeded. Software implementation, scientific evaluation, and blocked work are separate states throughout this report.

## 2. Literature foundation and source governance

The evidence matrix organizes primary studies, their datasets and methods, verification states, and unresolved metadata. The canonical plan has priority for task numbering; original PDFs are the academic evidence; the reference sheet is secondary synthesis; approved framing and planning context have their own roles. Conflicts are retained rather than silently reconciled.

The technical manuscript uses a small locally checked literature set. Lawal and colleagues motivate careful examination of imbalance and instability [@P1]. Lin and colleagues describe wavelet-temporal graph representation [@P6]. Lu and Wang describe contrastive perturbed and KNN views [@P7]. Raseswaran and colleagues connect timestamp-related features and attribution on Elliptic++ [@P8]. These studies guide methodological questions, not a fabricated cross-paper leaderboard. Primary documents were inspected from existing local Git objects without downloading or redistributing publisher PDFs. The Phase 24 reference audit records the object identity and observed metadata; the original evidence matrix remains frozen.

## 3. Project organization and phase coverage

The project ledger is the machine-readable execution record. Acceptance wording and canonical numbering remain unchanged. Only final-phase task states are eligible for modification in this delivery. A task is not complete merely because a report mentions it, and a blocked dependency is not silently repaired by documentation.

| Phase | Task states | Interpretation |
| --- | --- | --- |
| 1 | {'complete': 5} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 2 | {'complete': 5, 'PARTIAL': 4} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 3 | {'complete': 5} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 4 | {'complete': 2} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 5 | {'complete': 4} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 6 | {'complete': 3} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 7 | {'complete': 5} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 8 | {'complete': 9} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 9 | {'planned': 7, 'complete': 2} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 10 | {'planned': 8} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 11 | {'complete': 8, 'partial': 1} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 12 | {'complete': 10} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 13 | {'complete': 5} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 14 | {'complete': 10} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 15 | {'complete': 8, 'partial': 1} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 16 | {'planned': 6} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 17 | {'partial': 7} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 18 | {'partial': 11} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 19 | {'partial': 6, 'complete': 5} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 20 | {'complete': 7, 'partial': 6} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 21 | {'complete': 6, 'partial': 12} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 22 | {'complete': 6, 'partial': 11} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 23 | {'complete': 8} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |
| 24 | {'partial': 3, 'complete': 4} | Implemented/evaluated scope is defined by linked task artifacts; partial/planned work remains incomplete. |

The detailed P001–P200 ledger is generated into the appendix. It reports exact task states and evidence paths, including uppercase PARTIAL records where those are the historical state. Phase 1 defines contracts only: it implements no real data integration, training, retrieval index, generated report, or dashboard. Later implementation does not retroactively change that historical statement.

## 4. System architecture and artifact contracts

The architecture separates data preparation, learning, score interpretation, investigation integration, and presentation. Each stage consumes versioned artifacts with explicit identities. The integration layer can expose an unavailable prediction or report state without fabricating a substitute. This is necessary because the project contains both successful engineering paths and incomplete scientific dependencies.

Records capture configuration, seed, environment, resource observations, dataset and split identities, elapsed time, artifact paths, and failure states. Hashes support identity checks; they do not prove that an experimental design is scientifically valid. The final audit consequently combines hash verification with checks of value bindings, target membership, source lineage, and claim status.

## 5. Dataset engineering and rights

Dataset adapters preserve native target meanings and unknown labels. Inputs are not concatenated solely because they concern financial activity. Elliptic and the Elliptic++ transaction view support transaction tasks; Ethereum supplies account features without a matching source edge/timeline contract; Elliptic2 supplies component classification; AMLSim supplies synthetic transactions and source alerts. Auxiliary fraud/spam benchmarks remain distinguishable from cryptocurrency AML ground truth.

| dataset | evidence_class | prediction_unit | rights |
| --- | --- | --- | --- |
| elliptic | REAL_BITCOIN | transaction node | PENDING_VERIFICATION |
| elliptic_plus_plus | REAL_BITCOIN | transaction or wallet address by selected view | PENDING_VERIFICATION |
| amlsim | CONTROLLED_SYNTHETIC | transaction edge | Apache-2.0 software; generated-data terms PENDING_VERIFICATION |
| elliptic2 | REAL_BITCOIN | subgraph | Apache-2.0 repository; dataset terms PENDING_VERIFICATION |
| ethereum_fraud | REAL_ETHEREUM | account row | PENDING_VERIFICATION |

Source: `publication/data/dataset_matrix.json`. AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. Pending terms do not permit redistribution. Auxiliary fraud/spam benchmarks are not cryptocurrency AML ground truth.

Acquisition, local schema validation, model readiness, and redistribution rights are different properties. A dataset may be technically readable while its licensing status remains pending. The rights appendix preserves every registry state and does not infer authorization from a source URL. No restricted raw data, model weights, private prediction arrays, or partial human annotations are included in the final deliverables.

## 6. Split methodology and leakage controls

Partition rules are tied to the observation unit. Transaction splits do not imply account separation. Component separation does not imply that every background node is isolated. Chronological evaluation requires a feature and topology visibility policy in addition to ordered timestamps. Source-aggregated Elliptic features with unverified temporal safety are excluded from the strict temporal view.

The final independent audit checks actual saved split arrays for target-index overlap and cardinality, inspects temporal boundaries and fit-partition provenance, checks calibration's declared validation partition, and compares seed target identities. Saved predictions are hash-verified and their AP is independently recomputed. These checks found no new mechanical contradiction in the inspected inputs. Full causal reconstruction of every feature, augmentation, graph view and historical selection action remains incomplete, so P194 is partial.

## 7. Feature baselines and static graph work

Feature baselines establish whether additional graph machinery provides value in the registered task. Static graph models were implemented and evaluated in compatible lanes, but their existence does not establish dominance. Feature, topology, target, and split must remain fixed or explicitly controlled when interpreting a difference.

**[C21-1; SUPPORTED]** The registered feature baseline exceeds the registered GCN in mean AP on the registered temporal Elliptic comparison.

| model | mean_AP | SD | minimum | maximum |
| --- | --- | --- | --- | --- |
| feature_baseline | 0.537159 | 0.001494 | 0.534861 | 0.538542 |
| gcn | 0.091332 | 0.051502 | 0.047058 | 0.151946 |
| temporal_gnn | 0.222064 | 0.154080 | 0.067927 | 0.391319 |
| cetra_motif_elliptic | 0.263868 | 0.205622 | 0.041306 | 0.444686 |
| cetra_rare_adapted | 0.234342 | 0.071965 | 0.133099 | 0.335574 |

Source: `publication/data/five_seed.json`. AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed.

**[C21-2; PARTIALLY_SUPPORTED]** Some registered neural models show between-run variation on temporal Elliptic; seed and execution device are not fully separated.

The stronger feature result is specific to temporal Elliptic and the registered model comparison. Variability remains partially supported rather than a resolved account of neural instability because the device history is not fully separated from seed. The engineering record retains individual runs so that this limitation is inspectable.

## 8. Temporal modeling and contrastive initialization

The temporal lane establishes event order and restricts context to the information permitted by its protocol. Contrastive initialization is a separate methodological choice and should be compared against an appropriate unpretrained control. A method proposed in the literature does not become a successful project contribution solely because its interface has been implemented.

**[C22-P171-pretrained; INCONCLUSIVE]** The frozen AMLSim comparison does not establish a reliable benefit from contrastive encoder initialization.

The frozen AMLSim comparison remains inconclusive. No final-phase retraining was used to rescue it. That outcome is retained alongside the original architecture motivation so that the report explains what the evidence changed.

## 9. CETRA-MoTIF

CETRA-MoTIF combines the project's causal temporal encoder with bounded subgraph context, motif roles, and relation-specific representations. Gated fusion feeds transaction and auxiliary heads. Its architecture documentation defines the relation semantics, event ordering, pooling, and objectives. The report uses those definitions and does not invent expanded names for project acronyms.

**[C22-P170-no_temporal_channel; INCONCLUSIVE]** The direct temporal fusion-channel ablation remains inconclusive and retains indirect causal context.

The direct temporal-channel intervention retains other causal context. Similarly, the subgraph BCE intervention retains typology and cross-scale terms. These experiments cannot be described as removing every temporal or subgraph influence. Architecture effects remain scoped to the tested backbone and synthetic setting rather than evidence that each proposed channel was useful.

## 10. CETRA-RARE and class imbalance

The rare-event work examines loss weighting, focal variants, training-only sampling, and structure-constrained augmentation under frozen split and model contracts. Generated samples may use permitted training anchors only. Sampling, ranking, calibration, and decision thresholds are distinct interventions; changing one does not establish improvements in the others.

**[C22-P173-weighted_bce; DESCRIPTIVE_ONLY]** A positive weighted BCE component effect is observed in controlled synthetic AMLSim; the claim remains descriptive under the frozen shared backbone.

| task | variant | AP_delta | SD | classification |
| --- | --- | --- | --- | --- |
| P170 | no_temporal_channel | -0.069472 | 0.139965 | UNSTABLE |
| P171 | pretrained | -0.017199 | 0.019336 | UNSTABLE |
| P173 | weighted_bce | 0.111535 | 0.000781 | MATERIAL_POSITIVE |

Source: `publication/data/component_value.json`. AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. No subjective ranking; ordered by task ID.

The observed weighted BCE effect is descriptive, based on AMLSim and a shared historical backbone. It does not establish real-world prevalence, operational utility, or independent pretraining replication. P174 masks relation values; it does not remove raw graph edges. P175 removes the subgraph BCE coefficient, not every auxiliary supervision term. P172, P176, P177 and P178 retain their unavailable channel, explanation, loss or contract states.

## 11. Graph utility and CETRA-GUARD

Matched controls help separate explicit topology from the contribution of native attributes or context. They must be interpreted within the same task and comparison design. A ranking of unrelated models cannot isolate graph value. The historical controls are useful evidence about the tested setting but do not create a new untouched holdout.

**[C21-3; INCONCLUSIVE]** The available matched controls do not establish universal incremental topology value. Graph utility remains specific to the evaluated setting.

| comparison | mean | minimum | maximum |
| --- | --- | --- | --- |
| real_minus_no_edge | -0.047478 | -0.054524 | -0.039296 |
| real_minus_shuffled | 0.038443 | 0.018336 | 0.059621 |

Source: `publication/data/graph_utility.json`. Historical development matched controls only; not new final-test topology estimates. Real/no-edge/shuffled controls do not establish universal graph value.

The project therefore treats graph utility as conditional. This is a reason to test relevant controls before assuming that graph complexity is valuable, not proof that graphs are unnecessary. The negative or inconclusive outcome remains a research finding rather than an engineering failure to be concealed.

## 12. Calibration, abstention and review governance

The governance layer records calibration mappings, validation-based policy selection, review capacity, abstention and escalation. Its inputs remain attached to model and target identities. Calibration is fitted under a validation policy instead of using canonical test labels for tuning. Final Phase 24 checks inspect those frozen bindings without refitting.

Ranking quality and policy behavior must be discussed separately. A decision threshold can fail to surface positives even when ranking contains information. Conversely, directing more cases to review does not establish improved investigations. The final claim set does not include a new general calibration benefit, so this chapter documents implementation and protocol rather than adding an empirical conclusion.

## 13. Explainability and structural context

Model-appropriate explanation avoids applying a single narrative to incompatible models. Ethereum's HGB interface uses TreeSHAP. Elliptic2 exposes component structure; AMLSim exposes motif and structural context. These outputs describe model behavior or observed structure. They are not causal laundering factors, and a motif is not criminal proof.

Intrinsic graph explanation remains unavailable in the blocked final comparison. No project display is described as an intrinsic explanation simply because it contains a graph. Anonymous source features retain their identifiers where semantics cannot be verified. The system must expose that uncertainty to a reviewer instead of assigning plausible but invented behavioral meanings.

## 14. Corpus construction and retrieval engineering

The knowledge pipeline preserves source identity, version, jurisdiction, procedural status, currentness, and chunk anchors. Structured authority resources are separate from narrative retrieval. Publication dates may remain UNKNOWN, and a frozen snapshot does not establish present legal applicability. Citation resolution checks whether a referenced source and location exist; it does not decide whether the source entails a report statement.

The structural audit resolves 18 sources, 457 pages, 603 chunks and 3682 anchors. These are corpus inventory counts, not quality scores. Source: `evaluation_registry/phase24_p195_grounding_audit.json`.

Retrieval infrastructure includes lexical, dense, hybrid, and reranking routes. The final audit reads saved route/query/result lineage without performing retrieval. Human relevance judgments are incomplete, partial labels were not accessed, and no canonical retriever is selected. Retrieval scores are not pseudo-qrels. The report does not describe the retrieval stack as scientifically validated for relevance.

## 15. Report generation and report assessment

**[C21-4; BLOCKED_UPSTREAM]** Final retrieval and real generated-report quality remain blocked: human qrels are incomplete and real generated reports are absent.

Real-context generation remained resource/provider blocked. Synthetic fixture reports exist for deterministic engineering checks and remain FIXTURE_ONLY. They are not real investigation reports. Real semantic-support labels and blinded human report assessments are absent. As a result, report grounding, hallucination rate, citation precision/recall and investigator usefulness cannot be reported as completed science.

The interfaces still contribute engineering value by handling source bindings, failure states and unavailable output. That implementation does not discharge the missing evaluation. Recovering generation would require separately authorized resources and a valid downstream human assessment protocol; Phase 24 does not initiate that work.

## 16. Integration and dashboard

The integration layer assembles frozen packages and validates their component identities. The local dashboard presents a case queue, model evidence, governance, explanatory context, source provenance and explicit blocked states. It is a prototype for inspecting research outputs, not an autonomous adverse-action system.

The final demo uses the isolated dashboard environment and localhost only. It does not train, invoke a provider, or perform new inference. The primary route shows Ethereum, Elliptic2 and synthetic AMLSim packages with their respective limitations. An offline fallback uses generated publication figures and prepared slide content. Runtime health is an engineering check; no human usability study is implied.

## 17. Evaluation, ablation and negative findings

Final evaluation retains dataset-specific scores, seed variation, uncertainty qualifications, and failed or blocked studies. AP is the main imbalance-aware ranking metric; accuracy is not used as a universal model-selection shortcut. Statistical evidence retains its original scope, including mixed directions between adjusted tests and intervals. No final-phase significance test is added.

The negative-findings record includes inconclusive universal topology value, inconclusive contrastive initialization, unstable component behavior, fixed-threshold difficulties, unavailable transfer semantics, and blocked retrieval/report evaluation. A blocked experiment has no metric; it is not a zero-valued failure. The final failure catalogue distinguishes scientific observations, engineering blockers, and context.

## 18. Publication infrastructure and final audit

Phase 23 converts frozen registries into publication tables, figures, cards and provenance sidecars. Phase 24 independently resolves these cells and hashes and checks all registered claim statuses. Paper, report and presentation use generated views from the same publication source. Numeric consistency is checked across outputs rather than relying on manual transcription.

The audit is INDEPENDENT_CODEPATH_AUDIT. It is not an independent external human review. P194 retains incomplete derivation coverage; P195 separates structural grounding from unavailable semantic quality; P196 preserves the entire registered claim set; P197 reports a real but dependency-blocked clean-environment attempt. Final writing proceeds only under the documented scoped gate.

## 19. Reproducibility and worktree identity

The reviewed worktree contains intentional uncommitted Phase21–23 changes on top of the recorded base commit. A clean clone of that commit alone cannot reproduce the delivered record. The reproduction package specifies source hashes, code hashes, outputs and private-input requirements. The final audit copies only its reviewed public closure into a separate temporary snapshot and excludes raw datasets, private annotations, secrets and large checkpoints.

The clean venv does not inherit system-site packages. Its offline installation failed on a missing exact dependency, and publication import consequently failed. Snapshot hash parity is not regenerated-output parity. Python 3.11 remains unverified; the available runtime is 3.12. Successful checks in the existing environment support local engineering integrity only. Reproduction commands and exact receipts accompany this report.

## 20. Responsible use and remaining work

The project supports research and human investigation. A risk score is not guilt; SHAP is not causality; a motif is not proof; a retrieved source is not a legal conclusion. Abstention is not safety and deprioritization is not benignity. Human review is required. The system does not authorize automated criminality or sanctions decisions, account closure, SAR filing or other legal action. Production readiness and regulatory compliance are not claimed.

Remaining scientific work is concrete: complete independent human qrels, select a canonical retriever, obtain feasible real-context generation, collect blinded report assessments, establish compatible cross-dataset feature/target semantics, build defensible inductive evaluation, complete intrinsic explanation and unresolved loss contracts, resolve dataset rights/currentness, and perform clean Python 3.11 reproduction where possible. This is a list of unresolved research conditions, not a new planned phase beyond P200.

## 21. Final contributions and project state

The supported scientific statement concerns a particular feature/graph comparison; descriptive synthetic component effects and inconclusive topology findings remain separately labeled. Engineering contributions include versioned contracts, frozen result projection, source lineage, fail-closed integration, and a local inspection interface. Incomplete retrieval/report science is disclosed alongside these contributions.

The final delivery phase does not imply that all scientific work succeeded. The exact ledger is the authoritative status statement. Publication drafts and a presentation can be prepared over an explicitly partial evidence state while FULL_PROJECT_SCIENTIFIC_READY and FULL_SCIENTIFIC_EVIDENCE_COMPLETE remain false.

## References

[P1] Oluwatosin Lawal; Awele Okolie; Callistus Obunadike. *An Explainable Graph Neural Network Framework for Anti-Money Laundering in Cryptocurrency Transactions Using the Elliptic Dataset*. International Journal of Network Security & Its Applications, 2025. DOI: 10.5121/ijnsa.2025.17602.

[P6] Ziqian Lin; Qining Luo; Dongze Wu; Jie Shen; Lingying Li; Xunyi Nong; Zhenkai Qin. *Detecting Illicit Transactions in Bitcoin: A Wavelet-Temporal Graph Transformer Approach for Anti-Money Laundering*. Scientific Reports, 2026. DOI: 10.1038/s41598-025-23901-3.

[P7] Hanbin Lu; Haosen Wang. *Graph Contrastive Pre-training for Anti-money Laundering*. International Journal of Computational Intelligence Systems, 2024. DOI: 10.1007/s44196-024-00720-4.

[P8] Kanistan Raseswaran; Jeyakumar Samantha Tharani; Vallipuram Muthukkumarasamy. *Behavioural Analysis for Money Laundering Activity in the Bitcoin Network*. 2025 IEEE International Conference on Blockchain and Cryptocurrency, 2025. DOI: 10.1109/ICBC64466.2025.11185094.

## Appendices

See [task ledger](appendices/task_ledger.md), [dataset rights](appendices/dataset_rights.md), [audit coverage](../audit_summary/PHASE24.md), and [verification receipts](../audit_summary/VERIFICATION.md). The paper and report share generated assets and claim bindings; neither overwrites the existing review manuscript.
