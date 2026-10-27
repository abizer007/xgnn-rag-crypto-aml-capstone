# Phase 25G supplementary audit

## S1. Evidence boundary

The package uses development-validation evidence only. No owner authorization receipt exists, no steps 42-49 prediction vector was read or generated, and no Phase 25G final-assessment record exists.

## S2. Freeze verification

All 31 checkpoints exist, match the frozen SHA-256 values, restore on CPU, and produce a finite three-row synthetic output with the registered 93-feature dimensionality. All 30 stored neural validation-prediction artifacts match their hashes and reproduce AP, ROC-AUC, F1-selected thresholds, positive score orientation, row count, label support, and transaction-identity alignment. The HGB checkpoint restores, but its validation probability vector was not preserved, so independent 31-of-31 validation reproduction is unavailable.

## S3. Blocking findings

Fifteen frozen GCN checkpoints used Phase 25A/B full-graph tensorization, including 36,824 post-validation rows. The existing graph audit found zero future-to-training and zero future-to-development directed message paths; the Phase 25G degree audit also found no visible source whose normalization depended on a future outgoing edge. This does not demonstrate functional prediction leakage, but it still conflicts with the frozen protocol's strict no-future-access wording and differs from the Phase 25C tensor scope. The frozen runner also omits prespecified aggregate files, omits frozen-policy precision and recall from time-step rows, and lacks safe recovery from a partial write.

The freeze receipt binds only three evaluator files and omits nine transitive code/schema dependencies. Its recorded commit does not capture the dirty working-tree state from which the evaluator was frozen. In addition, authorization timestamp format is declared but not enforced, and the assessment schema does not require a complete result/provenance structure. These defects require a separately versioned protocol, schemas, runner, and receipt.

## S4. Topology qualification

The GCN shuffle preserves exact directed in-degree, out-degree, and destination-time strata, with zero temporal-order violations. It introduces 53 artificial self-edges per registered run. Real-versus-shuffled therefore does not isolate every possible structural factor.

Ten GraphSAGE run audits contain GCN self-loop wording even though the registered model uses an explicit GraphSAGE root transform without added self-loops. The defect is explanatory metadata, not checkpoint computation.

## S5. Statistical boundary

Matched effects use all five seeds. The seeds quantify optimization variability on one graph and one split; they are not independent dataset replications and do not justify population-level significance claims.

## S6. Temporal and hypothesis status

H1-H4 are `NOT_EXECUTED` for retrospective assessment. No step-42 or step-43-49 performance claim is made. Any later temporal report must show positive prevalence with AP, distinguish pooled AP from descriptive per-step summaries, and avoid causal attribution to the historical shutdown.
