# Phase 25F scientific review

## Review decision

**Development study: PASS WITH MAJOR SCOPE LIMITATIONS. Final experimental confirmation: PENDING PROJECT OWNER AUTHORIZATION.**

The focused package is scientifically coherent for the claim it actually supports: under one frozen Elliptic temporal-validation protocol, the evaluated real-edge GCN and GraphSAGE models rank below strong feature-only and literal no-edge controls. The package does not support a universal claim that graph learning is ineffective, a prospective final-test claim, a causal laundering explanation, or a deployment claim.

## Evidence reviewed

- immutable Elliptic split and source-local 93-feature policy;
- one frozen deterministic HGB fit;
- 30 neural checkpoints across six families and five matched seeds;
- stored validation metrics and learning curves;
- real, no-edge, and degree-and-time-controlled shuffled GCN topology;
- real and no-edge GraphSAGE topology;
- a 20-case checkpoint-bound graph-occlusion study;
- the frozen authorization-gated final-assessment protocol and receipt;
- publication inputs and outputs with SHA-256 fingerprints.

The review did not use or produce Phase 25F predictions for steps 42–49.

## Core findings

1. **Strong non-message-passing models lead validation.** HGB reaches AP 0.924415. Feature MLP, no-edge GCN, and no-edge GraphSAGE cluster around 0.909.
2. **Real topology is informative relative to false topology.** Real GCN exceeds shuffled GCN by mean paired AP 0.148682.
3. **Message passing is harmful relative to literal no-edge controls.** Real GCN trails no-edge GCN by 0.200776; real GraphSAGE trails no-edge GraphSAGE by 0.074166.
4. **The effects are seed-consistent but not independently replicated.** All four central paired directions are the same in all five seeds, but the seeds share one graph and one split.
5. **Explanation evidence is narrow.** The mean deletion advantage over random is 0.013947 and is positive in only 2/20 cases.

## Scientific strengths

### Direct falsification of graph value

The study does not infer graph utility from a comparison between unrelated model families. It intervenes on the topology while preserving architecture and seed. This is the strongest design feature. The real-versus-shuffled and real-versus-no-edge contrasts answer separate questions and correctly allow a mixed result.

### Feature-policy isolation

The feature vector excludes transaction identity, native time, and source aggregate features. A feature-only result therefore cannot be explained by accidentally importing source-provided neighborhood aggregates into the nominally local view.

### Convergence transparency

Every neural record stores best epoch, stopping epoch, training time, and the full validation curve. The study does not claim uniform full convergence. Near-ceiling best epochs are disclosed as a limitation.

### Temporal and authorization firewall

The protocol freezes the split, checkpoints, thresholds, hypotheses, code hashes, and output contract before assessment. Owner authorization is validated before test arrays can be loaded. Historical test exposure is explicitly disclosed.

### Claim-to-evidence traceability

Claims, evidence, figures, and tables are machine-readable and fingerprinted. Figures are accessible SVGs with PNG previews. HGB is represented as one deterministic fit rather than fabricated seed variance.

## Major limitations

### One graph is not a population of graphs

Five initializations characterize optimization variability only. The paired standard deviations and bootstrap intervals must not be treated as inference over independent datasets, blockchains, jurisdictions, or time periods.

### The final partition is not pristine

The wider project has historical test exposure. Freezing prevents further adaptation, but it cannot restore prospective independence. Any eventual result is retrospective and must retain the exact assessment classification.

### Architecture coverage is narrow

The matrix tests GCN and GraphSAGE, not all relational models. Temporal event models, edge-feature models, heterogeneous graphs, relation-specific aggregation, and motif or subgraph objectives could behave differently.

### Convergence is controlled, not proved

Common budgets improve fairness. They do not prove that each family reached its best attainable solution. Extending only selected families after seeing outcomes would be biased; a longer-budget study must be separately frozen and matched.

### Explanation validity is model-local

Deletion and insertion are perturbation diagnostics. The selected 20 cases overlap in graph context, lack investigator relevance labels, and do not establish causality, intent, or typology validity.

### Operational translation is absent

Validation AP is not a deployable AML policy. Calibration, review capacity, false-positive cost, human factors, fairness, privacy, and redress remain outside the focused result.

## Red-team checks

| Risk | Assessment | Required wording |
|---|---|---|
| “Graphs contain no signal” | Rejected by real > shuffled GCN | Topology is informative but evaluated aggregation has negative net utility |
| “GNNs are always worse” | Unsupported | Limit to GCN/GraphSAGE, this feature view, split, and training policy |
| “No-edge is graph-free” | Too broad | Literal inter-node messages removed; root/self transforms retained |
| “Five seeds prove significance” | Unsupported | Descriptive matched-seed effects on one graph |
| “Explanations reveal laundering” | Unsupported | Model sensitivity rather than causal evidence |
| “Final confirmation is complete” | False | Owner authorization absent; no Phase 25F test metrics exist |
| “Locked test is pristine” | False | Historical exposure disclosed; retrospective classification required |
| “Elliptic2 confirms the same result” | False | Different unit, split, feature semantics, and training budget |

## Final recommendation

The manuscript is suitable for supervisor review as a focused, negative-or-mixed result paper. It is not ready for a final-result abstract or submission claim until the project owner decides whether to authorize the frozen retrospective assessment. Even after authorization, the paper must preserve historical-exposure language and should not call the result prospective.
