# CETRA-AML Final Presentation

Core presentation with appendix. All scientific limitations are part of the visible content.

## Slide 1: CETRA-AML

Temporal evaluation, graph utility and evidence boundaries

## Slide 2: The investigation problem

A prediction ranks a dataset target.
An investigation needs provenance and human judgment.
A score does not establish criminality.

## Slide 3: What the project built

Dataset-specific prediction pipelines
Temporal and topology controls
Governance and model-appropriate context
A local evidence-inspection prototype

## Slide 4: Three evidence classes

REAL_BITCOIN: transaction and component tasks
REAL_ETHEREUM: account features
CONTROLLED_SYNTHETIC: AMLSim transactions

## Slide 5: Temporal evaluation and leakage

Use the declared target unit and frozen split.
Restrict feature and graph visibility.
Historical test exposure remains disclosed.
Full derivation-audit coverage is incomplete.

## Slide 6: Average precision

AP measures how positives concentrate near the top of a ranking.
Thresholded decisions answer a different question.
Accuracy can conceal rare-positive failure.

## Slide 7: Temporal Elliptic comparison

The registered feature baseline exceeds the registered GCN in mean AP.

**[C21-1; SUPPORTED]** The registered feature baseline exceeds the registered GCN in mean AP on the registered temporal Elliptic comparison.

**[C21-2; PARTIALLY_SUPPORTED]** Some registered neural models show between-run variation on temporal Elliptic; seed and execution device are not fully separated.

![fig_five_seed_elliptic](../publication/figures/fig_five_seed_elliptic.png)

## Slide 8: Graph utility remains conditional

Matched controls do not establish universal topology value.
The evidence is historical and setting-specific.

**[C21-3; INCONCLUSIVE]** The available matched controls do not establish universal incremental topology value. Graph utility remains specific to the evaluated setting.

## Slide 9: Imbalance intervention in AMLSim

A positive weighted BCE component effect is descriptive synthetic evidence.

**[C22-P173-weighted_bce; DESCRIPTIVE_ONLY]** A positive weighted BCE component effect is observed in controlled synthetic AMLSim; the claim remains descriptive under the frozen shared backbone.

![fig_imbalance](../publication/figures/fig_imbalance.png)

## Slide 10: What the evidence changed

Contrastive initialization remains inconclusive.
Sophisticated components were not consistently helpful.
Direct temporal-channel removal retains other history.

**[C22-P171-pretrained; INCONCLUSIVE]** The frozen AMLSim comparison does not establish a reliable benefit from contrastive encoder initialization.

**[C22-P170-no_temporal_channel; INCONCLUSIVE]** The direct temporal fusion-channel ablation remains inconclusive and retains indirect causal context.

## Slide 11: Explanation and review governance

Ethereum: TreeSHAP interface
Elliptic2: component context
AMLSim: motif and structural context
Human review remains required

## Slide 12: The investigator-support prototype

Frozen cases and source provenance
Explicit prediction/report unavailable states
Local dashboard with no live generation

**[C21-4; BLOCKED_UPSTREAM]** Final retrieval and real generated-report quality remain blocked: human qrels are incomplete and real generated reports are absent.

## Slide 13: Unresolved scientific work

Human relevance judgments incomplete
Real report generation blocked
Cross-chain transfer not evaluated
Intrinsic explanation incomplete

**[C21-4; BLOCKED_UPSTREAM]** Final retrieval and real generated-report quality remain blocked: human qrels are incomplete and real generated reports are absent.

**[C21-5; INCONCLUSIVE]** Bitcoin-to-Ethereum predictive transfer is not scientifically evaluable under the available feature and target contracts.

**[C22-P176; BLOCKED]** Post-Hoc-versus-Intrinsic Explanation Ablation

## Slide 14: Demonstration

Ethereum: score, governance, TreeSHAP, source evidence
Elliptic2: component context and explanation limits
AMLSim: synthetic banner and unavailable states
Fallback: frozen figures and runbook

## Slide 15: Reproducibility and responsible use

Reviewed worktree overlay required
Clean environment blocked by offline dependencies
Risk score is not guilt; retrieved evidence is not a legal conclusion
No autonomous adverse action

## Slide 16: Contributions and conclusion

A supported task-specific comparison
Descriptive and inconclusive findings retained
Traceable publication and investigation artifacts
Final delivery over partial scientific evidence

**[C21-1; SUPPORTED]** The registered feature baseline exceeds the registered GCN in mean AP on the registered temporal Elliptic comparison.

**[C21-3; INCONCLUSIVE]** The available matched controls do not establish universal incremental topology value. Graph utility remains specific to the evaluated setting.

**[C22-P173-weighted_bce; DESCRIPTIVE_ONLY]** A positive weighted BCE component effect is observed in controlled synthetic AMLSim; the claim remains descriptive under the frozen shared backbone.

## Slide 17: Appendix: intervention boundaries

P170: direct temporal fusion removed, other history retained
P174: relation values masked, raw edges retained
P175: subgraph BCE removed, other supervision retained

**[C22-P170-no_temporal_channel; INCONCLUSIVE]** The direct temporal fusion-channel ablation remains inconclusive and retains indirect causal context.

**[C22-P174-causal_augmentation; INCONCLUSIVE]** train-only relation masking

**[C22-P175-no_subgraph_bce; INCONCLUSIVE]** subgraph BCE coefficient only; typology and cross-scale supervision retained

## Slide 18: Appendix: offline fallback

Open the frozen Elliptic and imbalance figures.
Explain unavailable reports and human evaluation.
Show artifact provenance and the task ledger.
No internet, inference or provider is needed.

**[C21-1; SUPPORTED]** The registered feature baseline exceeds the registered GCN in mean AP on the registered temporal Elliptic comparison.

**[C21-4; BLOCKED_UPSTREAM]** Final retrieval and real generated-report quality remain blocked: human qrels are incomplete and real generated reports are absent.
