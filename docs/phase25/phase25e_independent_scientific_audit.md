# Phase 25E Independent Scientific Audit

## Decision

**Scientific readiness: `CONDITIONAL_RESEARCH_MANUSCRIPT_READY`.** Software and evidence-lineage
readiness are substantially stronger than external validation readiness. The paper is suitable for
supervisor review with the limitations below, but publication submission still depends on matched
extended CETRA-RARE evidence, human retrieval judgments, genuine grounded reports, and an
independent environment reproduction.

No verbatim external review or authoritative numbered criticism artifact exists in the repository.
This audit preserves the ten operational categories defined by the Phase 25A audit rather than
inventing a reviewer statement.

## Ten-category audit

| # | Category | Phase 25E classification | Current evidence |
|---:|---|---|---|
| 1 | Training adequacy and convergence | `PARTIALLY_RESOLVED` | Phase 25B provides five-seed GCN convergence; extended inverse-frequency CETRA-MoTIF has five patience stops. Extended CETRA-RARE is pending. |
| 2 | Working CUDA execution and resource evidence | `RESOLVED` | Fail-closed RTX 4050 execution, telemetry, smoke evidence, run time, and memory are registered. This resolves operability, not scientific validity. |
| 3 | CETRA-MoTIF relation-channel attribution | `RESOLVED_BY_CORRECTED_CLAIM` | Inactive-channel influence was repaired and tested. The new five-seed relation effect has mixed directions, so the component claim is inconclusive rather than harmful. |
| 4 | CETRA-RARE advantage over ordinary weighting | `PARTIALLY_RESOLVED` | Original matched five-seed AP is higher for all seeds. The extended matched comparison is absent, so a convergence-fair advantage remains inconclusive. |
| 5 | CETRA-GUARD predictive/topology superiority | `RESOLVED_BY_CORRECTED_CLAIM` | Superiority is not claimed; existing feature and topology controls do not support it. |
| 6 | Elliptic evaluation reliability | `PARTIALLY_RESOLVED` | Long budgets, five seeds, explicit controls, train-only preprocessing and locked-test firewalls improve the development protocol. Historical test exposure and anonymous feature semantics remain. |
| 7 | Graph and leakage controls | `PARTIALLY_RESOLVED` | Literal no-edge and degree/time-preserving shuffled controls are complete. A Phase 25B overbroad tensorization boundary was found and corrected for Phase 25C; indirect structural feature content remains unknown. |
| 8 | Multi-seed and statistical evidence | `PARTIALLY_RESOLVED` | Uniform-device five-seed studies and descriptive paired seed-bootstrap intervals exist. One fixed split and graph/account dependence prevent population-level inference. |
| 9 | Graph explainability | `PARTIALLY_RESOLVED` | Twenty checkpoint-bound GraphSAGE cases have deletion/insertion, random baseline and stability diagnostics. The +0.013947 mean deletion advantage is small, cases are dependent, and no human usefulness study exists. |
| 10 | Retrieval and grounded-report effectiveness | `OPEN` | 48 queries and 4,398 hits have structural lineage. ANN_A has 281/1,365 partial judgments and ANN_B has 0; no complete adjudicated qrels exist and zero judgments were used for metrics. Genuine report count is zero, so semantic grounding is blocked. |

## Methodological findings

- **Training:** the 200-epoch ceiling disadvantaged four of five inverse-frequency seeds and BCE
  seed 13. Extended results can change rankings, so unmatched budgets are not compared as if fair.
- **Graph value:** real connectivity contains non-random signal but does not beat feature/no-edge
  controls under the evaluated architectures. Feature prediction, neighbour aggregation, structural
  context, visualization and explanation are distinct claims.
- **Calibration:** isotonic calibration changes mean ECE from 0.363617 to 0.000180 and Brier from
  0.178044 to 0.000564, but late development has only 125 positives in 79,203 rows. Aggregate ECE
  cannot establish minority-class probability reliability.
- **Subgraphs:** simple construction-related baselines reach near-perfect AP. The benchmark is
  synthetic and shortcut-prone, not distinctive evidence of laundering-pattern discovery.
- **Retrieval/RAG:** structural citation validity is not semantic support. No effectiveness or
  generated-report claim is permitted without genuine judgments and outputs.
- **Test access:** all new Phase 25 records state that the locked test partition was not accessed;
  historical exposure remains disclosed.

## Readiness split

- **Software/evidence package:** ready for supervisor review, subject to the final quality-gate run.
- **Technical manuscript:** conditionally ready because it states negative and blocked findings.
- **Scientific closure:** partial.
- **Publication submission:** blocked by missing matched extended RARE runs, external human evidence,
  real grounded generation, rights resolution, and independent clean-environment reproduction.

The detailed claim bindings and source hashes are in
`evaluation_registry/phase25e/claim_to_evidence.json` and
`evaluation_registry/phase25e/publication_manifest.json`.
