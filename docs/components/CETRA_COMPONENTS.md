# CETRA research components

## CETRA-MoTIF

**Motif-Temporal Interaction Fusion** is the Phase 7 research candidate. Its implementation combines four 16-wide channels:

1. a causal temporal event encoder;
2. a bounded local-subgraph representation;
3. deterministic causal motif-role indicators;
4. typed sends/receives relation messages.

A learned simplex gate fuses the channels. Transaction, subgraph, and source-typology heads are trained with auxiliary camouflage and cross-scale objectives. Inputs are ordered by native time and event identity; representations are captured before the current event updates endpoint history.

Phase 25 corrected the native training path and ran five-seed AMLSim development comparisons. Full inverse-frequency CETRA-MoTIF reached mean validation AP 0.667736. Ablation effects varied: removing temporal or motif channels reduced mean AP more consistently than removing relation or auxiliary components. The evidence is synthetic, validation-only, and does not establish global novelty or real-chain superiority.

Sources: [architecture contract](../cetra_motif_architecture.md), [convergence](../phase25/phase25c_motif_convergence.md), and [ablation](../phase25/phase25c_motif_ablation.md).

## CETRA-RARE

**Rare-Event Adaptive Reweighting and Ranking Enhancement** changes the CETRA-MoTIF transaction objective without redesigning the frozen backbone. It combines:

- normalized effective-number class weights;
- asymmetric focal terms in stable logit space;
- deterministic bounded structure-aware hard-negative selection;
- a pairwise ranking-preservation term;
- an optional training-only mean-logit separation margin.

The original five-seed AMLSim comparison used matched seeds and the same corrected full backbone. Mean validation AP was 0.727044 for CETRA-RARE, 0.667736 for inverse-frequency BCE, and 0.632233 for unweighted BCE. CETRA-RARE exceeded inverse-frequency BCE in all five seeds, but its fixed 0.5 F1 and calibration diagnostics were poor. The longer matched comparison has no completed scientific CETRA-RARE runs and remains `INCONCLUSIVE_PENDING_FIVE_MATCHED_RUNS`.

Sources: [architecture](../cetra_rare_architecture.md), [original benchmark](../phase25/phase25c_rare_benchmark.md), and [extended benchmark](../phase25/phase25e_extended_rare_benchmark.md).

## CETRA-GUARD

CETRA-GUARD is the authoritative project candidate name; the repository does not record an approved acronym expansion and this release does not invent one. It tests graph information as a bounded correction to a strong feature model.

The feature expert is an HGB model over 93 strict source-local Elliptic attributes. A temporal expert supplies a graph-dependent logit. A small reliability gate uses cross-fitted, earlier-only evidence to bound a residual correction:

```text
s_guard = s_feature + gate * tau * tanh(s_temporal - s_feature)
```

If graph evidence is unavailable, the score exactly falls back to the feature expert. The no-harm loss is a conservative training pressure, not a mathematical operational guarantee. Development evidence did not show that real topology reliably beats its controls or that GUARD exceeds the feature expert. Novelty remains pending literature verification.

Source: [CETRA-GUARD architecture](../cetra_guard_architecture.md).

## Graph learning

The repository implements classical baselines, feature MLPs, GCN, GraphSAGE, temporal encoders, and subgraph models. Elliptic controls use:

- **real edges** under the registered chronological visibility rule;
- **no edges**, which preserves the architecture's node-local/root pathway while removing inter-node messages;
- **shuffled edges**, which changes endpoint pairings under the registered degree/time constraints.

The final assessment shows architecture-dependent effects: GCN real edges are better than the registered shuffle but worse than no edges; GraphSAGE real edges have a small positive effect over no edges during assessment.

## Explainability

Feature-level TreeSHAP is implemented for a frozen Ethereum HGB with exact prediction-parity and deterministic background checks. Graph sensitivity uses exact bounded receptive fields, individual edge occlusion, deletion/insertion tests, random baselines, feature-dimension occlusion, perturbation stability, and matched-seed comparisons on 20 GraphSAGE validation cases.

These methods explain checkpoint behavior. They do not identify causes, beneficial owners, intent, or criminal conduct. Anonymous features and weak per-case deletion advantage limit interpretation. A weighted-edge GNNExplainer surrogate was not introduced because the registered sparse layers do not accept edge weights.

Sources: [Phase 9A](../phase_9a_report.md) and [Phase 25E explainability](../phase25/phase25e_explainability_evidence.md).

## Retrieval and RAG

The knowledge subsystem provides versioned source records, parsed chunks, provenance, structured and semantic retrieval, citation lineage, context packing, grounded-report schemas, and evaluation manifests. The frozen retrieval run covers 48 queries and 228 method/query executions.

Structural citation completeness is verified, but semantic relevance is not: the human judgment set is incomplete. Six real report attempts produced no outputs, so claim support, contradiction, and semantic citation quality remain unavailable. Templates or fixtures are never relabeled as genuine generation.

Sources: [retrieval contract](../retrieval_contract.md), [RAG strategy](../rag_strategy.md), and [Phase 25E status](../phase25/phase25e_retrieval_and_grounding.md).

## Investigator dashboard

The dashboard is a loopback-only Streamlit research interface. It presents checksum-validated saved packages through graph, transaction, timeline, risk, explanation, evidence, historical-case, report, workflow, feedback, and export views. It fails closed on manifest/configuration errors and renders missing scientific capabilities as unavailable.

It is not authenticated, real-time, or autonomous and has no completed human usability study. See the [dashboard guide](INVESTIGATOR_DASHBOARD.md).
