# Cryptocurrency AML Evaluation Under Temporal Shift: Feature Baselines, Graph Controls and Evidence Boundaries

Technical conference-paper draft. Venue neutral; neither submitted nor peer reviewed.

## Abstract

Cryptocurrency anti-money-laundering research must distinguish useful predictive rankings from evidence that can support an investigation. This study examines a frozen research record spanning Bitcoin transaction classification, Bitcoin component classification, Ethereum account classification, and controlled synthetic transaction experiments. CETRA-AML combines dataset-specific predictive pipelines with temporal evaluation, topology controls, imbalance interventions, calibration interfaces, and traceable investigation packages. The final analysis is constrained by an independent codepath audit of split membership, saved predictions, publication values, and claim provenance. On the registered temporal Elliptic comparison, the feature baseline exceeds the registered graph convolutional model in mean average precision; neural variation remains only partially supported because seed and execution device are not fully separated. Historical matched graph controls do not establish universal topology value. A positive weighted-loss component effect in AMLSim is descriptive evidence conditional on a shared pretrained backbone, while contrastive initialization remains inconclusive. These observations motivate evaluating model complexity against explicit controls and separating ranking from decision policy. The investigation architecture preserves source and citation lineage, but human retrieval judgments remain incomplete and real generated reports are absent. Historical test exposure, unresolved feature semantics and rights, incomplete leakage-audit coverage, and blocked offline dependency reproduction limit the conclusions. The contribution is a scoped empirical comparison and auditable research workflow, not a validated autonomous AML system.

Keywords: cryptocurrency; temporal evaluation; average precision; graph utility; class imbalance; evidence provenance.

## 1. Introduction

An AML model produces a statistical output about the target defined in its training data. That target may be a transaction label, an account label, a component label, or a simulator alert. These are different observation units with different error costs and different relationships to an actual investigation. Treating them as interchangeable obscures the question being evaluated. It also makes an apparently strong aggregate result difficult to interpret: success on a simulator does not establish operational performance, and a transaction ranking does not establish criminality.

CETRA-AML began with an architectural programme involving graph structure, temporal context, rare-event learning, and investigator support. The final paper takes the narrower scope justified by the frozen evidence. Its principal empirical statement concerns the registered feature-baseline and GCN comparison on temporal Elliptic. Its topology and component analyses preserve negative, descriptive, and inconclusive outcomes. Its retrieval and report interfaces are presented as engineering work with incomplete scientific evaluation. No final-phase model fitting, predictive inference, retrieval, statistical testing, or provider generation was used to fill missing evidence.

The paper makes three bounded contributions. First, it presents comparisons with dataset, target, split, and evidence class attached to each result. Second, it examines topology and component value through the controls actually executed, keeping their historical and synthetic boundaries visible. Third, it describes a provenance architecture that prevents missing retrieval judgments or report generation from being silently replaced by an apparent end-to-end success. The paper does not claim a new best-performing universal AML detector. The empirical conclusions below use the audited claim identifiers so that the reader can distinguish an observation from a confirmed hypothesis.

## 2. Related work

Lawal and colleagues examine instability and imbalance in an explainable Elliptic GCN study. Their abstract explicitly frames model limitations as a central finding and describes GNNExplainer-based examples [@P1]. This supports treating class imbalance and explanation availability as research questions rather than assuming that high apparent classification performance resolves them. CETRA-AML does not equate its own structural displays with that paper's explanation method.

Lin and colleagues introduce ChronoWave-GNN, combining wavelet representations with temporal encoding [@P6]. That design illustrates a distinct way of representing nonstationary transaction patterns. The present study does not reproduce its published performance or establish a cross-paper ranking: compatible targets, feature visibility, partition rules, and metric definitions would be required before making that comparison. Temporal language alone does not establish a prospective evaluation contract.

Lu and Wang's GCPAL constructs perturbed graph views and a KNN view for contrastive pretraining under label scarcity [@P7]. Its method motivates examining augmentation and initialization separately. CETRA-AML's registered contrastive lane must not be described as an exact reproduction of GCPAL, especially because no canonical KNN semantic channel was available for the final semantic-view ablation. An inconclusive local initialization comparison does not contradict every configuration of the published method.

Raseswaran and colleagues study timestamp-related features on Elliptic++ and use SHAP to examine model attribution [@P8]. Their work motivates explicit attention to time information and feature interpretation. It does not justify assigning semantic names to anonymous fields in another dataset, or treating an attribution as a causal explanation. These methodological distinctions inform the present protocol. No literature result is transcribed into the CETRA-AML result tables, and no novelty priority is inferred from this limited source set.

## 3. Problem formulation and research questions

For each registered task, an observation has an identifier, permitted features, a target state, and partition membership. Supervised learning uses known targets only; unknown labels remain unknown. A score ranks observations within that task. A decision policy may subsequently allocate review capacity or abstain. Neither the score nor the policy creates a legal determination.

The empirical questions are deliberately limited. RQ1 asks how the registered feature baseline and graph model compare on the temporal Elliptic task. RQ2 asks whether the available matched topology controls establish a general benefit from explicit graph structure. RQ3 asks what the frozen AMLSim component comparisons reveal about initialization, temporal fusion, and imbalance handling. An engineering question asks how prediction, explanation, and source evidence can be connected without treating unvalidated downstream services as scientific results.

These questions have different evidence strengths. RQ1 has a supported registered claim. RQ2 remains inconclusive about universal topology value. RQ3 includes descriptive effects and inconclusive hypotheses. The engineering question is addressed through contracts and saved artifacts, not through investigator performance or report-quality measurements.

## 4. Datasets and experimental protocol

The evaluated record includes Elliptic and an Elliptic++ transaction view, Ethereum account features, Elliptic2 components, and AMLSim transactions. The dataset matrix distinguishes evaluated core and supporting uses from registered but scientifically unused resources. Ethereum account data lack a source edge table and native timeline suitable for the same graph/temporal claims. Elliptic2 component classification is not transaction-node classification. AMLSim is controlled synthetic evidence; its source alerts are not real criminal ground truth.

| dataset | evidence_class | prediction_unit | rights |
| --- | --- | --- | --- |
| elliptic | REAL_BITCOIN | transaction node | PENDING_VERIFICATION |
| elliptic_plus_plus | REAL_BITCOIN | transaction or wallet address by selected view | PENDING_VERIFICATION |
| amlsim | CONTROLLED_SYNTHETIC | transaction edge | Apache-2.0 software; generated-data terms PENDING_VERIFICATION |
| elliptic2 | REAL_BITCOIN | subgraph | Apache-2.0 repository; dataset terms PENDING_VERIFICATION |
| ethereum_fraud | REAL_ETHEREUM | account row | PENDING_VERIFICATION |

Source: `publication/data/dataset_matrix.json`. AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. Pending terms do not permit redistribution. Auxiliary fraud/spam benchmarks are not cryptocurrency AML ground truth.

Random, temporal, address, and component partitions answer different questions. The temporal Elliptic view uses local source features and excludes source aggregates whose temporal safety is unverified. Registered splits are immutable. Normalization and imputation provenance identify the allowed training partition; calibration uses validation predictions under its separate policy. Future-label access is prohibited. Transductive visibility is not described as inductive generalization, and component separation is not expanded into an unsupported claim about the full background graph.

The final audit independently checked the saved target-index partitions and reproduced AP from saved predictions. It did not reconstruct every feature transformation, causal graph view, augmentation, or historical selection decision. That coverage gap is explicit, so the paper does not claim that every leakage risk has been eliminated. Historical test exposure predates the final protocol and limits confirmatory independence. The reused test data cannot be described as a pristine prospective holdout.

## 5. Methods and implemented framework

The predictive layer uses task-specific pipelines. Classical feature baselines provide a comparison against additional architectural complexity. Static graph models use registered graph representations where such representations exist. Temporal models operate on a declared event order and visibility policy. The presence of a graph in the source data does not imply that every model consumes it, and an account-level tabular task is not made into a graph task merely to share an architecture name.

CETRA-MoTIF extends a causal event encoder with local-subgraph, motif, and relation channels, followed by gated fusion and task-specific heads. Its source definitions distinguish transaction supervision, subgraph supervision, typology supervision, and consistency terms. A structural motif is a contextual pattern, not evidence of intent. Architecture documentation and frozen configurations govern what was actually implemented; component names are not expanded into new unverified acronyms.

CETRA-RARE changes rare-event objectives while retaining the registered backbone. The existing research includes weighted objectives, focal variants, frozen-embedding sampling, and a structure-constrained adaptation. Such methods must generate or select synthetic training examples only within permitted training anchors. The final-phase paper reports only the component conclusions included in the audited claim set; it does not promote earlier exploratory gains into new validated findings.

Graph-utility controls compare topology conditions within their own matched settings. Removing or shuffling connectivity asks a different question from comparing unrelated model families. CETRA-GUARD and the historical control records are consequently discussed as bounded checks on incremental topology value. Their interpretation must retain the original task, feature set, and development status.

## 6. Evaluation methodology

Average precision is the primary ranking endpoint in the presented comparisons. It summarizes precision across recall increments and is sensitive to the concentration of rare positive examples near the top of a ranking. Accuracy alone can conceal failure to retrieve positive cases. Thresholded precision, recall, and F1 answer a different question from ranking performance; a strong ranking does not guarantee that a fixed decision threshold produces useful review candidates.

Registered seed summaries retain every specified run. Dispersion is reported descriptively, without turning a small collection of runs into population uncertainty. Some neural runs use different CPU and CUDA execution histories, and CuBLAS warnings prevent a claim of bitwise determinism. The AMLSim fine-tuning comparisons also share a frozen pretrained backbone, so they do not measure variation across independently pretrained models.

Existing bootstrap and test results retain their own scope. When a confidence interval and a multiplicity-adjusted test point in different directions, the evidence remains mixed. Absence of statistical significance is not equivalence, and statistical significance is not practical importance. Phase 24 performs no new bootstrap, significance test, threshold optimization, or calibration fit. Recomputed AP is solely a read-only check of the frozen numerical record.

## 7. Results

**[C21-1; SUPPORTED]** The registered feature baseline exceeds the registered GCN in mean AP on the registered temporal Elliptic comparison.

| model | mean_AP | SD | minimum | maximum |
| --- | --- | --- | --- | --- |
| feature_baseline | 0.537159 | 0.001494 | 0.534861 | 0.538542 |
| gcn | 0.091332 | 0.051502 | 0.047058 | 0.151946 |
| temporal_gnn | 0.222064 | 0.154080 | 0.067927 | 0.391319 |
| cetra_motif_elliptic | 0.263868 | 0.205622 | 0.041306 | 0.444686 |
| cetra_rare_adapted | 0.234342 | 0.071965 | 0.133099 | 0.335574 |

Source: `publication/data/five_seed.json`. AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed.

![fig_five_seed_elliptic](../publication/figures/fig_five_seed_elliptic.png)

Generated Phase 23 figure; scope and provenance: `publication/provenance/fig_five_seed_elliptic.json`.

The comparison is confined to the specified models, split, and runs. It does not show that every feature model exceeds every graph model, and it does not establish transfer to an unseen chain or institution. The registered means and dispersion are imported from the publication projection; they are not independently typed values.

**[C21-2; PARTIALLY_SUPPORTED]** Some registered neural models show between-run variation on temporal Elliptic; seed and execution device are not fully separated.

Variation makes a single run an inadequate basis for a broad architecture claim. Device history and seed effects are not fully separated, so the data do not identify a single cause of the observed spread. The finding motivates retaining individual runs and their configuration/device bindings in the research record.

**[C21-3; INCONCLUSIVE]** The available matched controls do not establish universal incremental topology value. Graph utility remains specific to the evaluated setting.

| comparison | mean | minimum | maximum |
| --- | --- | --- | --- |
| real_minus_no_edge | -0.047478 | -0.054524 | -0.039296 |
| real_minus_shuffled | 0.038443 | 0.018336 | 0.059621 |

Source: `publication/data/graph_utility.json`. Historical development matched controls only; not new final-test topology estimates. Real/no-edge/shuffled controls do not establish universal graph value.

The matched topology evidence is historical development evidence. Its directions differ across the specified controls, making a blanket interpretation particularly inappropriate. An unfavorable no-edge comparison in one setting is not proof that graph structure is universally useless. Conversely, a favorable shuffled-edge comparison is not evidence that topology always helps. The engineering implication is to justify graph complexity with a matched control relevant to the intended task.

## 8. Ablation and component analysis

**[C22-P173-weighted_bce; DESCRIPTIVE_ONLY]** A positive weighted BCE component effect is observed in controlled synthetic AMLSim; the claim remains descriptive under the frozen shared backbone.

| task | variant | AP_delta | SD | classification |
| --- | --- | --- | --- | --- |
| P170 | no_temporal_channel | -0.069472 | 0.139965 | UNSTABLE |
| P171 | pretrained | -0.017199 | 0.019336 | UNSTABLE |
| P173 | weighted_bce | 0.111535 | 0.000781 | MATERIAL_POSITIVE |

Source: `publication/data/component_value.json`. AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. No subjective ranking; ordered by task ID.

![fig_imbalance](../publication/figures/fig_imbalance.png)

Generated Phase 23 figure; scope and provenance: `publication/provenance/fig_imbalance.json`.

The weighted BCE observation is conditional on AMLSim, its temporal split, the frozen historical backbone, and the registered fine-tuning runs. It is retained as DESCRIPTIVE_ONLY. The observed ranking effect does not establish that weighted BCE resolves AML imbalance, nor does it turn a shared-backbone comparison into independent pretraining replication.

**[C22-P171-pretrained; INCONCLUSIVE]** The frozen AMLSim comparison does not establish a reliable benefit from contrastive encoder initialization.

Contrastive initialization is therefore not advertised as a demonstrated successful contribution. The local evidence is compatible with instability or a setting-specific failure to establish incremental benefit; it cannot decide the value of all contrastive learning methods.

**[C22-P170-no_temporal_channel; INCONCLUSIVE]** The direct temporal fusion-channel ablation remains inconclusive and retains indirect causal context.

The temporal intervention removes the direct fusion channel while retaining other causal history information. P174 masks relation values rather than deleting raw graph edges. P175 removes a subgraph BCE coefficient while retaining typology and cross-scale supervision. These distinctions define the actual interventions and prevent stronger causal claims than the ablations support. The semantic KNN channel, intrinsic explanation comparison, explanation-stability loss, and motif-consistency contract remain unavailable or unresolved.

## 9. Investigator support, explainability and governance

The integration architecture assembles frozen predictive evidence, a governance decision, model-appropriate context, and retrieved source metadata into an investigation package. Ethereum's HGB lane has a TreeSHAP interface; Elliptic2 and AMLSim provide structural or motif context under their own limitations. The existence of an attribution interface is not a finding about causal laundering factors. Intrinsic graph explanation remains unavailable in the relevant blocked comparison.

Calibration and review governance are separated from model ranking. The frozen calibration protocol uses validation partitions, records its selected mapping, and keeps decision capacity and abstention policies explicit. The paper does not add a calibration-effect claim outside the audited claim set. A calibrated score still refers to the dataset-specific target, not guilt; abstention does not mean safety, and deprioritization does not mean benignity.

**[C21-4; BLOCKED_UPSTREAM]** Final retrieval and real generated-report quality remain blocked: human qrels are incomplete and real generated reports are absent.

The corpus has mechanically resolvable source and chunk lineage, but that property is not semantic entailment. Human qrels are incomplete, no canonical retriever is selected, real generated reports are absent, and real blinded report assessments are unavailable. Saved retrieval scores cannot substitute for relevance judgments. The local dashboard demonstrates package inspection and explicit unavailable states; no investigator usability or time-saving study is claimed.

## 10. Discussion

The strongest supported comparison favors the registered feature baseline over the registered GCN in a particular temporal task. That result shifts attention from adding complexity to establishing its incremental value. The appropriate response is to preserve the counterexample and examine task-compatible controls, not to declare an architecture family obsolete. Results from distinct target units and evidence classes must remain separate.

Temporal evaluation is a question about information availability as well as calendar order. A chronological partition cannot repair features that were computed from future observations. This is why the publication distinguishes the verified split intersections from the incomplete end-to-end audit of every derived feature. The final audit strengthens traceability but does not retroactively make historical experimentation confirmatory.

The investigator-support layer illustrates a second separation: valid software integration is not evidence of improved investigations. Citation hashes can establish which source was used; they cannot establish that a passage supports a conclusion, that the source applies to a jurisdiction, or that an investigator finds the output useful. Keeping these missing evaluations visible is part of the research result rather than a formatting caveat.

## 11. Limitations, reproducibility and responsible use

The evidence is limited by historical test exposure, a small registered run set, mixed CPU/CUDA execution, and non-bitwise GPU determinism. Target semantics differ across datasets. AMLSim supplies controlled synthetic evidence only. Anonymous feature semantics and some source aggregate temporal properties remain unresolved. There is no demonstrated inductive, cross-dataset, or Bitcoin-to-Ethereum transfer result. Intrinsic explanation and several loss/channel ablations remain incomplete. Human retrieval qrels, real generated reports, and blinded report assessments are unavailable.

Dataset cards retain pending or unresolved licence states. Public accessibility and local possession do not establish redistribution permission. This manuscript distributes aggregates and source-bound figures, not restricted raw inputs or private annotations. Bibliographic observations are recorded separately without rewriting the frozen source audit. The technical manuscript is separate from any literature-review manuscript.

Publication artifacts are bound to the reviewed worktree overlay; Git HEAD alone does not contain the complete project. Python 3.12 was observed while the project contract specifies 3.11. A fresh environment was created without system-site packages, but its no-index installation failed on an unavailable dependency. Clean publication regeneration was therefore not established. The original environment's successful checks are not described as a clean reproduction. Scientific reruns additionally require lawful datasets, predictions, and checkpoints.

CETRA-AML is research and investigation support. Risk score is not guilt, SHAP is not causality, and motif is not criminal proof. Retrieved evidence is not a legal conclusion. Human review is required. No autonomous criminality or sanctions determination, account closure, SAR filing, or legal decision is authorized. Neither production readiness nor regulatory compliance is claimed.

## 12. Conclusion

The audited record supports a specific temporal Elliptic feature-baseline comparison, while graph universality and several component hypotheses remain inconclusive. The AMLSim weighted-loss effect is descriptive and synthetic. The engineering contribution connects evidence to claims and keeps missing science visible. Completing the delivery artifacts does not complete all planned scientific work. Subsequent scientific work would need independent human qrels, a frozen retriever, feasible real report generation and blinded assessment, verified transfer semantics, stronger leakage coverage, resolved rights, and an actually reproducible clean environment. None of those missing results is manufactured by this final phase.

## References

[P1] Oluwatosin Lawal; Awele Okolie; Callistus Obunadike. *An Explainable Graph Neural Network Framework for Anti-Money Laundering in Cryptocurrency Transactions Using the Elliptic Dataset*. International Journal of Network Security & Its Applications, 2025. DOI: 10.5121/ijnsa.2025.17602.

[P6] Ziqian Lin; Qining Luo; Dongze Wu; Jie Shen; Lingying Li; Xunyi Nong; Zhenkai Qin. *Detecting Illicit Transactions in Bitcoin: A Wavelet-Temporal Graph Transformer Approach for Anti-Money Laundering*. Scientific Reports, 2026. DOI: 10.1038/s41598-025-23901-3.

[P7] Hanbin Lu; Haosen Wang. *Graph Contrastive Pre-training for Anti-money Laundering*. International Journal of Computational Intelligence Systems, 2024. DOI: 10.1007/s44196-024-00720-4.

[P8] Kanistan Raseswaran; Jeyakumar Samantha Tharani; Vallipuram Muthukkumarasamy. *Behavioural Analysis for Money Laundering Activity in the Bitcoin Network*. 2025 IEEE International Conference on Blockchain and Cryptocurrency, 2025. DOI: 10.1109/ICBC64466.2025.11185094.
