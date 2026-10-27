# Verified research results

## Scientific status

The final focused result is a frozen retrospective assessment on the original Elliptic transaction-node task. Its permanent classification is:

`FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE`

Earlier work had already exposed information from native steps 42–49. The later freeze prevents additional selection against those steps but does not convert them into a prospectively untouched test set. Results should be read as reproducible retrospective evidence.

## Dataset and protocol

- Dataset: Elliptic Bitcoin transaction graph.
- Prediction unit: transaction node.
- Retained input: 93 source-local numeric features.
- Known-label split: native steps 1–34 training, 35–41 validation, 42–49 assessment.
- Unknown labels: preserved as unknown; used only where graph context permits and never treated as benign supervision.
- Assessment population: 8,841 labeled transactions, 408 illicit positives, 4.614863% prevalence.
- Primary metric: average precision (AP).
- Neural seeds: 13, 29, 42, 71, and 101.
- Frozen runs: six five-seed neural families plus one deterministic HGB run, 31 total.

The corrected GCN generation uses strict source-materialization scope and supersedes historical GCN development generations for the final manuscript's matched comparisons. Historical files remain preserved.

## Development and assessment AP

| Model family | Development AP | Assessment AP | Assessment − development | Assessment SD |
|---|---:|---:|---:|---:|
| Histogram Gradient Boosting | 0.924415 | 0.536940 | −0.387475 | — |
| Feature-only MLP | 0.909190 | 0.512858 | −0.396332 | 0.009218 |
| GCN — no edge | 0.909782 | 0.502709 | −0.407073 | 0.010444 |
| GCN — real edges | 0.709006 | 0.372351 | −0.336655 | 0.023691 |
| GCN — shuffled edges | 0.560324 | 0.158399 | −0.401926 | 0.021264 |
| GraphSAGE — no edge | 0.908956 | 0.489940 | −0.419017 | 0.006914 |
| GraphSAGE — real edges | 0.834790 | 0.504007 | −0.330783 | 0.009276 |

Every family loses at least 0.331 AP from development validation to the assessment interval. HGB is strongest when the eight assessment steps are pooled, but this does not establish dominance in every period.

## Paired topology effects

| Registered contrast | Mean AP effect | Direction over five seeds | Interpretation |
|---|---:|---|---|
| GCN real − no edge | −0.130358 | Negative 5/5 | Real-edge message passing has negative net utility relative to the literal no-edge GCN |
| GCN real − shuffled | +0.213953 | Positive 5/5 | Genuine edge identity is better than the registered shuffled control |
| GraphSAGE real − no edge | +0.014068 | Positive 5/5 | Small positive assessment effect; development direction reverses |
| GraphSAGE real − feature MLP | −0.008850 | Negative 5/5 | Feature MLP remains slightly stronger in the registered pairing |

Topology-information value and net message-passing utility are different estimands. A real graph may preserve useful pairings relative to a false graph while a model's aggregation still degrades performance relative to no inter-node messages.

![Paired topology effects](../../publication/phase25h/figures/paired_topology_effects.svg)

## Temporal behavior

| Step | Rows | Illicit | Prevalence | Highest mean AP |
|---:|---:|---:|---:|---|
| 42 | 2,154 | 239 | 11.096% | HGB, 0.884776 |
| 43 | 1,370 | 24 | 1.752% | GCN real, 0.031556 |
| 44 | 1,591 | 24 | 1.508% | HGB, 0.058877 |
| 45 | 1,221 | 5 | 0.410% | HGB, 0.024200 |
| 46 | 712 | 2 | 0.281% | HGB, 0.181373 |
| 47 | 846 | 22 | 2.600% | HGB, 0.040352 |
| 48 | 471 | 36 | 7.643% | GraphSAGE real, 0.187019 |
| 49 | 476 | 56 | 11.765% | GraphSAGE real, 0.243536 |

Low-support steps make rank changes unstable. Native steps are dataset indices, not attributed external events.

![Temporal AP and prevalence](../../publication/phase25h/figures/temporal_ap_and_prevalence.svg)

## Other component evidence

### CETRA-MoTIF and CETRA-RARE

The corrected Phase 25C AMLSim study contains five registered seeds per arm. Full CETRA-MoTIF with inverse-frequency BCE reached mean validation AP 0.667736. CETRA-RARE reached 0.727044; its paired improvement over inverse-frequency BCE was 0.059308 and positive for all five original matched seeds. This is controlled synthetic development evidence, not real-chain confirmation. The longer matched CETRA-RARE comparison has zero completed scientific runs and remains inconclusive.

### Explainability

Twenty deterministic real-edge GraphSAGE validation cases were analyzed by bounded incoming-receptive-field occlusion. Mean deletion fidelity was 0.074902 versus 0.060955 for same-size random deletion, a mean advantage of 0.013947. The advantage was positive in only 2/20 cases and zero in 18/20. Anonymous Elliptic features and small overlapping contexts prevent semantic or causal claims.

### Retrieval and report generation

The frozen retrieval snapshot contains 228 method/query records over 48 queries, 4,398 hits, 155 unique chunks, and 14 sources. Structural citation completeness is 1.0. Human relevance metrics are unavailable because the judgment set is incomplete. Six canonical report cases produced zero real reports; semantic grounding and generated-report quality therefore remain blocked.

## Threats to validity

- Historical exposure prevents a pristine test-set interpretation.
- One graph and one contiguous interval do not establish cross-graph generalization.
- Five seeds measure optimization variation, not independent dataset uncertainty.
- Step-level conclusions with two or five positives are especially weak.
- The shuffled control can contain artificial self-edges.
- Architectures differ in capacity and inductive bias.
- The assessment does not establish causality, calibration, operational utility, or legal validity.
- Raw data, predictions, and checkpoints are not publicly redistributed; exact numerical verification requires lawful restoration of checksum-matching artifacts.

## Evidence map

- [Post-assessment verification](../phase25/phase25h_post_assessment_verification.md)
- [Scientific result narrative](../../publication/phase25h/scientific_results.md)
- [Model-family table](../../publication/phase25h/tables/model_family_results.csv)
- [Paired effects](../../publication/phase25h/tables/paired_topology_effects.csv)
- [Temporal results](../../publication/phase25h/tables/temporal_results.csv)
- [Corrected GCN report](../phase25/phase25h_corrected_gcn_benchmark.md)
- [CETRA-RARE benchmark](../phase25/phase25c_rare_benchmark.md)
- [Explainability evidence](../phase25/phase25e_explainability_evidence.md)
- [Retrieval evidence](../phase25/phase25e_retrieval_and_grounding.md)
