# Phase 25G independent scientific and reproducibility review

## Review verdict

Final readiness classification: `NOT_READY_FOR_SUBMISSION`.

Assessment execution verdict: stop. Authorization is absent, and independent review identified blocking inconsistencies in the current frozen protocol package. The locked partition remained unopened. The appropriate result is a documented preparation failure, not an invented final assessment.

## Scientific questions

1. **Is the research question clear?** Yes. The work separates topology identity from message-passing value on a chronological Elliptic transaction-ranking task.
2. **Are the comparators adequate?** For the stated development study, yes: HGB, feature-only MLP, literal no-edge architectural controls, real edges, and a degree/time-controlled GCN shuffle answer distinct questions. Broader operator and dataset replication remain future work.
3. **Is AP the correct primary metric?** Yes. Class imbalance and the ranking objective make AP more suitable than accuracy. AP must be accompanied by prevalence in temporal reporting.
4. **Do the topology experiments prove causality?** No. Matched interventions support model-behavior conclusions, not causal laundering explanations.
5. **Do five seeds support population inference?** No. They measure optimization variability on one graph and split. The paired intervals are descriptive.
6. **Is temporal generalization established?** No. Steps 42-49 were not assessed; H4 is `NOT_EXECUTED`.
7. **Is explanation evidence strong?** It is bounded sensitivity evidence. Only 2/20 audited cases show positive deletion advantage and 18/20 are exactly zero. It is not investigator validation or a causal account.
8. **Can the current frozen assessment be executed?** No. Artifact integrity passes, but protocol integrity does not.

## Reproducibility review

Strengths include immutable split identities, checksummed raw and prepared artifacts, registered configuration fingerprints, stored learning curves, per-run resource/provenance fields, frozen checkpoint and threshold identities, accessible SVG figures, and CPU/offline validation. All 31 selected checkpoints hash-match and restore; all 30 preserved neural validation vectors independently reproduce their registered metrics.

Material gaps are:

- The freeze receipt binds only three evaluation-code files, omitting nine transitive implementation/schema dependencies used by the runner. The recorded Git revision is cleanly named but does not encode the dirty working-tree content. A clean checkout cannot reconstruct the current evaluator.
- Fifteen frozen GCN fits used all-row tensorization while the protocol categorically forbids future node/edge/feature access. No future-to-development functional message or degree-normalization path was found, but the access-rule conflict remains.
- The runner does not emit two expected aggregate artifacts and lacks several prescribed temporal decision fields.
- Partial writes are not transactional or safely resumable.
- JSON Schema `date-time` is declared but not enforced by the validator, and the assessment schema does not require a sufficiently complete nested result/provenance shape.
- The HGB validation vector was not preserved, preventing independent 31-of-31 validation reproduction without reopening data.

These gaps require a separately versioned protocol, schemas, runner, and receipt. Phase 25F evidence must not be edited in place.

## Literature and source audit

The manuscript's core citations correspond to primary publication or preprint records for Elliptic, Elliptic2, GCN, GraphSAGE, GNNExplainer, TGN, TGAT, OGB, precision-recall analysis, calibration, focal loss, and effective-number weighting. The repository's `research_sources/papers/` directory is absent, which is already disclosed by `SRC-026` in `research_registry/source_audit.yaml`. Accordingly, local primary-PDF verification is unavailable in this checkout. Live bibliographic checks were partial because several publisher/preprint pages were not accessible. No citation is promoted beyond the evidence represented in the manuscript, and no final-result citation was added.

## Claim audit

- “Topology is informative” is supported only relative to the registered shuffle and is qualified by artificial self-edges.
- “Message passing hurts” is limited to the evaluated operators, split, features, and optimization policy.
- “No functional temporal path was observed” is not restated as “the strict access contract passed.”
- Explanation outputs are called model sensitivity, never causal evidence.
- Historical exposure remains explicit.
- Unknown labels remain excluded rather than mapped to benign.
- Accuracy is not used as the primary selection metric.
- No Phase 25F test metrics exist, and no Phase 25G final-assessment artifact exists.

## Required remediation before assessment

1. Choose a scientifically coherent temporal tensor-scope rule and encode it in a new protocol version.
2. Freeze the complete evaluator dependency closure and a reproducible repository state.
3. Close and enforce authorization and assessment schemas, including timestamp validation and exact scope/no-retuning attestations.
4. Emit every prescribed per-run and aggregate output, including frozen-policy precision/recall and paired/temporal summaries.
5. Implement atomic staging/commit or a checksum-validated resume policy.
6. Rerun independent preparation validation and create a new freeze receipt before seeking owner authorization.

Until all six are complete, the project is not ready for assessment execution or submission.
