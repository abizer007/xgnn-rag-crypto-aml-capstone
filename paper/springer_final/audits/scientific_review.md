# Review A: independent scientific and methodological review

Review mode: separate agent inspection of source code, frozen checkpoint identities, preserved prediction vectors, source records, and the complete scientific draft. This is an internal automated review, not external peer review or human author approval. Source files and original evidence were not changed by the reviewer.

## Outcome

**Scientific interpretation is acceptable with the bounded retrospective qualification.** No critical scientific blocker remains in the drafted argument. Final disposition requires the two wording corrections below, completion of generated tables from `reconciliation.json`, the final quantitative claim-ledger check, figure-source matching, and technical compilation/release review. This review does not certify those separate production gates.

The same-checkpoint reconciliation independently recomputes AP for all 62 preserved vectors (31 development, 31 assessment). It binds the 31 source records and checkpoint byte hashes to the frozen inventory. It finds no discrepancy in registered AP beyond tolerance 1e-12. Historical GCN development metrics are excluded from the primary matched comparison. The corrected GCN real development-to-assessment decline is 0.3235354317606623; that replaces the false original claim that every decline is at least 0.331 AP.

## Critical issues

None found in the complete scientific draft. The following potential blockers were explicitly checked and are correctly handled:

- Real GCN is compared with corrected Phase25H development checkpoints; historical Phase25A/B values do not enter the new primary result table.
- All assessment AP family means and paired contrasts agree with the independently recomputed checkpoint-bound vectors.
- GraphSAGE's development-to-assessment sign reversal is reported, together with its small magnitude and its deficit against MLP in every matched assessment seed.
- HGB and the feature-only MLP remain prominent; no selectively favorable graph-only leaderboard is presented.
- Historical test exposure appears in abstract, introduction, limitations and conclusion; freezing is not described as restoration of an untouched test set.
- Seeds and native steps are not interpreted as independent datasets, and no unregistered significance testing appears.
- Step 43 leadership is described with AP 0.031556 and 24 positives, without causal market-event attribution.
- The shuffled operator's artificial self-edges and duplicate architecture loops are described; its contrast is not an architecture-independent information measure.
- The manuscript distinguishes computational tensor scoping from stronger cutoff-aware raw decoding, preserving the inherited non-GCN preparation limitation.
- Explanation evidence is explicitly validation-case sensitivity evidence, separate from final assessment and causal laundering claims.
- Authorship and declarations remain visible completion placeholders. They prevent actual submission readiness until human completion.

## Major issues and dispositions

| ID | Concern | Disposition |
|---|---|---|
| A-M1 | Frozen retrospective evidence has historical test exposure and one graph. | **Bounded, not removable from existing evidence.** Manuscript makes this prominent and makes no pristine/prospective claim. Independent untouched replication remains future work. |
| A-M2 | The null comparison can include artificial self-edges and is not a clean randomized simple graph. | **Bounded, not removable without a new experiment.** Exact operator, preserved degree/time constraints and duplicated self-message consequence are stated. No new null or retraining was introduced. |
| A-M3 | Inherited MLP/GraphSAGE source materialization differs from corrected GCN raw-decoding guarantee. | **Resolved in draft.** Narrow computational-tensor guarantee is stated separately from stronger corrected loader. Source-audit entry must accompany publication release. |
| A-M4 | GCN and GraphSAGE have different parameter counts, so the reversal cannot isolate a root-path mechanism. | **Resolved in draft.** 10,497 versus 20,545 parameters and non-isolation of root separation are explicit. |
| A-M5 | Main generated table markers were still being populated when review began. | **Pending final integration check.** All seven families must match `audits/reconciliation.json`, and paired means/SD must use matched seeds; no HGB SD. Root owns table integration. |

## Minor issues and requested corrections

| ID | Exact issue | Required correction / status |
|---|---|---|
| A-m1 | Abstract says GraphSAGE "gains 0.014068 AP ... in every assessment seed", which can imply the identical numeric gain per seed. | **Requested.** Say its **mean** gain is 0.014068 AP and the difference is positive in all five seeds. Individual gains range 0.000122521 to 0.028854295. |
| A-m2 | PR-curve prose calls seed 42 "preidentified". The plotting convention is not established as frozen experimental preregistration. | **Requested.** Call 42 a fixed display convention chosen without selecting the best observed seed; do not imply prospective display registration. |
| A-m3 | Generic formulation writes all model scores as sigmoid of a neural logit, although HGB returns positive-class probabilities directly. | **Requested and acknowledged by authoring agent.** Clarify neural sigmoid versus HGB predict_proba. |
| A-m4 | Validation prevalence 8.621791% was queried during review. | **Verified, no correction needed.** 100×675/7829=8.62179077787712%; training 100×3462/29894=11.5809192480096%; assessment 100×408/8841=4.614862572107228%. |
| A-m5 | HGB uses sklearn defaults beyond its three explicit hyperparameters and random_state. | **Verify final table/text.** State learning_rate 0.08, max_iter 100, max_leaf_nodes 31, random_state 42 and default remaining settings. Do not invent class weighting or disabled internal early stopping. |

## Equations and implementation correspondence

The directed GCN equation matches multiplicity-counted outgoing-source and incoming-destination degrees after one architecture self-loop per node is appended. The GraphSAGE equation correctly separates a biased root transform from a bias-free incoming-neighbor mean transform, with an empty-neighborhood zero aggregate. Both stacks use LayerNorm, ReLU and dropout after each of two width 64 layers and a final linear head. Weighted BCE is training-only; positive weight 26432/3462. AP uses grouped score thresholds and recall increments. The two topology contrasts compare separately trained, validation-selected checkpoints rather than post-training edge deletion or causal interventions.

The objective, AP, prefix and contrast equations serve specific parts of the argument. No novel loss, unsupported architecture or unmeasured temporal mechanism is manufactured.

## Temporal, convergence and operational checks

Native assessment positives 239, 24, 24, 5, 2, 22, 36, 56 sum 408; labeled denominators 2154, 1370, 1591, 1221, 712, 846, 471, 476 sum 8841. Leading-family AP and low-support qualifications match source-bound temporal records. Pooled AP is correctly distinguished from mean step AP and AP of mean seed scores. Budget 500 covers whole steps 48/49 and cannot demonstrate selective ranking there.

All 30 neural runs stop below epoch 200 under registered policy. Seed 42 corrected GCN selected/stopped epochs are real 102/122, no-edge 72/100, shuffle 142/162. Early-stop eligibility after 100 explains selection before 100. The text does not claim global convergence.

Real GraphSAGE P@500 0.3852 is below no-edge 0.3900 despite its positive pooled AP contrast. HGB P@100 1.0 and R@100 0.245098 are accurately paired. The manuscript correctly avoids equating rank performance with calibrated risk or analyst benefit.

## Remaining review limits

This review establishes correspondence to the available project evidence, not independent collection of a second dataset. Original academic PDFs were unavailable locally, so the separate bibliography audit governs literature verification. Actual author metadata, institutional approvals, legal terms, similarity screening, venue requirements and human scientific approval remain outside automated scientific verification. The final released source must be rechecked after integration to close pending items; this report must not be relabeled as human or external review.

## Final integration recheck

All requested wording corrections were inspected in the integrated source: the abstract explicitly reports a mean GraphSAGE gain; seed 42 is an illustrative identifier-based plotting choice; and HGB direct positive-class probabilities are distinguished from neural sigmoid scores. HGB's three explicit parameters and original seed are recorded without inventing class weighting or disabling internal early stopping.

The reviewer separately regenerated and matched the exact displayed strings in seven performance rows, four paired-contrast rows, four budget rows and eight temporal rows against preserved records. All passed at displayed precision. The reviewed source checksum and exact numerical integration check are recorded in `scientific_review_table_check.log`. This closes A-M5 and A-m1, A-m2, A-m3 and A-m5 for the reviewed source. A-m4 needed no correction. No unresolved scientific correction remains; technical compilation, final claim-ledger checks and human approval remain separate gates.

Final focused audit execution: read-only same-checkpoint reconciliation PASS for 62 archives; four reconciliation tests passed in 0.47 seconds; focused Ruff format check and lint passed. The existing post-assessment verifier completed PASS for 31 runs and zero unverified calculations, with inference_rerun=false. Its default output command rewrote the deterministic verification record byte-identically: SHA256 c656df7b060701ad982e758cff7fcc9a5e84fab9fa4c6194b5dcfcd75608b610 before and after. Future invocations should use `--no-write`. No assessment, checkpoint, threshold or scientific result bytes changed.
