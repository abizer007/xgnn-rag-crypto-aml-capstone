# Phase 7 completion report

## Scope and status

Phase 7 implements P029-P033 and the CETRA-MoTIF research candidate on the existing
AMLSim snapshot. All five tasks have implementation and real-data artifact evidence. The
canonical single-seed transaction matrix completed 2/2 frozen full-data runs; the
validation-only component budget completed 10/10 meaningful trials plus one 1,000-event
smoke trial; one post-freeze held-out-typology stress run also completed. No external
dataset blocked AMLSim execution.

This phase provides a candidate architecture and single-seed findings. It does not prove
global novelty, superiority, statistical significance, calibration, explanation quality,
or publication readiness. Source alerts are `SOURCE_ALERT_SUBGRAPH`, not legal proof of
money laundering.

| Task | Status | Component | Major artifact | Real AMLSim evidence | Blocker |
|---|---|---|---|---|---|
| P029 | complete | deterministic matched subgraphs and temporal-pooling baseline | `phase7_subgraph_registry.yaml` | V1 validation plus both canonical subgraph tests | none |
| P030 | complete | verified account↔transaction-event relation encoder | `phase7_relation_schema.yaml` | V2 validation and V5 relation channel | none |
| P031 | complete | four causal camouflage views and JS consistency | `camouflage.yaml` | matched validation and canonical test degradation | none |
| P032 | complete | transaction/subgraph heads, gated pooling, cross-scale loss | `cetra_motif.py` | full V5 transaction and subgraph runs | none |
| P033 | complete | source-verified typology head and held-out stress | `phase7_typology_held_out_evidence.json` | closed-set and fan-in-held-out regimes | none |

## Research hypotheses

| Hypothesis | Phase 7 status | Evidence basis |
|---|---|---|
| H7.1 subgraph context | `SUPPORTED_SINGLE_SEED` | canonical temporal V5 0.333865 vs frozen temporal baseline 0.039350; V1 validation 0.229063 |
| H7.2 motif-temporal fusion | `SUPPORTED_SINGLE_SEED` | full validation 0.002724 vs without-motif 0.002507 |
| H7.3 relation-aware modeling | `NOT_SUPPORTED` | without-relation validation 0.221898 exceeded full 0.002724 |
| H7.4 camouflage robustness | `SUPPORTED_SINGLE_SEED` | full had lower degradation than its no-consistency counterpart in three of four matched validation scenarios; relation masking did not support it |
| H7.5 multi-task supervision | `INCONCLUSIVE` | auxiliary losses raised validation subgraph PR-AUC 0.347239→0.356103 but lowered transaction PR-AUC 0.002854→0.002724 |

These statuses are recorded in `research_hypotheses_phase7.yaml`. A supported single-seed
hypothesis remains subject to multi-seed, statistical, dataset, and literature validation.

## Architecture

CETRA-MoTIF reuses the Phase 6 causal GRU event encoder and adds a bounded local-subgraph
channel, a ten-role causal motif channel, and a relation-specific heterogeneous channel.
Per-event softmax gates combine the four 16-dimensional channels. Motif-role conditioned
attention pools fused transactions for the subgraph representation. Separate heads predict
transaction risk, source-alert subgraph risk, and the verified source typologies `cycle`
and `fan_in`.

The total loss is unweighted transaction BCE plus 0.5 subgraph BCE, 0.2 known-typology
cross-entropy, 0.2 Bernoulli Jensen-Shannon camouflage consistency, and 0.1 bounded
cross-scale consistency. No class weighting, focal loss, resampling, threshold optimization,
or calibration is used.

The frozen model has 6,826 parameters: 6,214 shared-encoder, 2,961 temporal (included in
shared), 544 relation, 289 transaction-head, 289 subgraph-head, and 34 typology-head
parameters. The full mathematical contract is in `docs/cetra_motif_architecture.md`.

## Causality and leakage

Transaction order remains native timestamp ascending then transaction ID ascending.
Histories, roles, and local contexts are captured before the current event updates state.
The bounded view uses at most two hops, eight events, and ten accounts. Future cycle closure,
fan-out, pass-through, chain extension, and alert membership cannot change an earlier
representation. Sparse graph construction exposes only verified account→event `sends` and
event→account `received_by` relations.

AMLSim's alert split is alert-ID disjoint, not account/entity disjoint. Phase 7 preserves
that fact. Transaction and edge overlap across subgraph splits is zero; account overlap is
quantified below.

## Test firewall

The primary endpoint—temporal-split transaction illicit PR-AUC versus the frozen Phase 6
Temporal GNN—was declared before testing. Development and component comparisons used
validation PR-AUC only. Eleven registered development records exist: one smoke plus ten
meaningful development trials, below the maximum of twelve. Every one records
`test_accessed: false`.

The full V5 configuration was frozen as `phase7-canonical-a4adeffb59cc`, fingerprint
`a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9`, before either test
evaluation. The firewall records two canonical test evaluations, one per immutable
transaction split, and rejects duplicates before training. The held-out typology run is
separately marked `POST_FREEZE_SECONDARY_STRESS_ONLY` and did not influence selection.

## Subgraph dataset

One negative is deterministically matched to every source alert. A bounded candidate search
matches edge count exactly and minimizes account-count then native-span difference. Negative
transactions have source `ALERT_ID=-1`, never reuse a negative edge, never overlap a source
alert transaction, and are selected without model predictions or test labels.

| Partition | Source alerts | Matched non-alerts |
|---|---:|---:|
| Train | 273 | 273 |
| Validation | 58 | 58 |
| Test | 60 | 60 |
| Total | 391 | 391 |

Across all 782 records, mean/P95/maximum edge count is 4.396/5/5; mean/P95/maximum account
count is 5.159/6/6; mean native-step span is 3.228. Shared account counts are 215
train-validation, 206 train-test, and 67 validation-test. All three shared transaction/edge
counts are zero, and source-alert/matched-negative transaction overlap is zero. The leakage
audit is `PASS`; no entity-disjoint claim is made.

## Transaction results

All test results use threshold 0.5. Phase 7 baselines remain validation-only under the
firewall; their test cells are intentionally not accessed.

### Random split

| Model | Evidence role | PR-AUC | ROC-AUC | Precision | Recall | Illicit F1 | Predicted + |
|---|---|---:|---:|---:|---:|---:|---:|
| CETRA-MoTIF | canonical test | 0.193767 | 0.959235 | 0 | 0 | 0 | 0 / 198,487 |
| Phase 7 V1/V2/V3/V4 | validation only | — | — | — | — | — | test not accessed |
| Frozen Phase 6 Temporal GNN | frozen reference | 0.010383 | 0.920664 | 0 | 0 | 0 | 0 / 198,487 |

The random-split PR-AUC absolute change is +0.183384, approximately +1,766% relative to the
frozen reference. This describes one canonical seed, not statistical significance.

### Temporal split — primary endpoint

| Model | Evidence role | PR-AUC | ROC-AUC | Precision | Recall | Illicit F1 | Predicted + |
|---|---|---:|---:|---:|---:|---:|---:|
| CETRA-MoTIF | canonical test | 0.333865 | 0.974215 | 0 | 0 | 0 | 0 / 200,118 |
| Phase 7 V1/V2/V3/V4 | validation only | — | — | — | — | — | test not accessed |
| Frozen Phase 6 Temporal GNN | frozen reference | 0.039350 | 0.965618 | 0 | 0 | 0 | 0 / 200,118-reference split |

The primary absolute PR-AUC change is +0.294515 and the relative change is +748.443%.
CETRA-MoTIF produced a higher PR-AUC than the frozen temporal baseline in this canonical
single-seed experiment. Threshold collapse remains unchanged: every test probability is
below 0.5, and Phase 8—not Phase 7—owns imbalance and decision treatment.

## Subgraph results

| Transaction-training split | PR-AUC | ROC-AUC | Precision | Recall | F1 | Balanced accuracy | Predicted + |
|---|---:|---:|---:|---:|---:|---:|---:|
| Random | 0.596982 | 0.559167 | 0.500000 | 1.000000 | 0.666667 | 0.500000 | 120 / 120 |
| Temporal | 0.488109 | 0.436667 | 0.495798 | 0.983333 | 0.659218 | 0.491667 | 119 / 120 |

The head runs on real source-alert/matched-negative subgraphs, but the temporal model's
ranking is below chance by ROC-AUC and its fixed-threshold behavior is nearly all-positive.
This is weak structural discrimination, not evidence of a useful deployed subgraph rule.

## Typology results

Closed-set evaluation uses source labels only; 60 matched negatives are `UNAVAILABLE` and
excluded. Both canonical models predicted `fan_in` for every known test alert.

| Regime | Macro F1 | Cycle P/R/F1 (n=31) | Fan-in P/R/F1 (n=29) |
|---|---:|---|---|
| Closed set, random-trained V5 | 0.325843 | 0 / 0 / 0 | 0.483333 / 1 / 0.651685 |
| Closed set, temporal-trained V5 | 0.325843 | 0 / 0 / 0 | 0.483333 / 1 / 0.651685 |

The held-out stress trained with 164/28 `cycle` source alerts and zero `fan_in` in
train/validation, then tested 199 `fan_in` alerts against 199 matched negatives. Binary
risk PR-AUC was 0.485384, ROC-AUC 0.519002, and F1 0.673647 with 374/398 predicted positive.
Mean held-out fan-in embedding distance to the known cycle centroid was 0.819373
(standard deviation 0.144010). No OOD threshold was selected. Ordinary supervised unseen
class F1 is `NOT_APPLICABLE`; no unseen-class success is claimed.

## Camouflage robustness

Canonical temporal test results at a 0.15 perturbation budget:

| Perturbation | Clean PR-AUC | Perturbed PR-AUC | Relative drop | Rank correlation | Mean |Δ probability| |
|---|---:|---:|---:|---:|---:|
| Historical edge masking | 0.333865 | 0.338600 | -1.418% | 0.980951 | 0.0000302 |
| Feature attenuation | 0.333865 | 0.328699 | 1.547% | 0.993254 | 0.0000196 |
| Relation masking | 0.333865 | 0.333479 | 0.116% | 0.999030 | 0.0000075 |
| History truncation | 0.333865 | 0.338734 | -1.458% | 0.974420 | 0.0000469 |

Negative drop means the perturbed ranking was higher in this run; it is not presented as a
general benefit. On matched validation views, consistency-trained full V5 versus the same
architecture without consistency had relative drops of 1.214% vs 1.347% (feature), 7.251%
vs 7.308% (edge), -21.365% vs -21.317% (truncation), and 1.041% vs 1.024% (relation).
Three of four favor consistency by the registered lower-degradation rule; relation masking
does not. The effect is small and single-seed.

## Validation-only component diagnostics

| Variant | Transaction PR-AUC | ROC-AUC | Subgraph PR-AUC | Typology macro F1 |
|---|---:|---:|---:|---:|
| V1 temporal + pooled subgraph | 0.229063 | 0.917905 | 0.431297 | disabled |
| V2 temporal + heterogeneous relation | 0.000971 | 0.314430 | 0.770268 | disabled |
| V3 + motif-role fusion | 0.002645 | 0.659395 | 0.366127 | disabled |
| V4 + camouflage consistency | 0.002545 | 0.650260 | 0.366793 | disabled |
| V5 full CETRA-MoTIF | 0.002724 | 0.677878 | 0.356103 | 0.355556 |
| V5 without motif | 0.002507 | 0.628629 | 0.380234 | 0.355556 |
| V5 without subgraph | 0.000890 | 0.260602 | 0.347554 | 0.355556 |
| V5 without relation | 0.221898 | 0.908979 | 0.368953 | 0.355556 |
| V5 without camouflage consistency | 0.002721 | 0.677046 | 0.354834 | 0.355556 |
| V5 without auxiliary losses | 0.002854 | 0.675215 | 0.347239 | 0.355556 |

These bounded validation results show several components are not uniformly beneficial.
The unexpectedly strong without-relation and V1 results motivate later multi-seed and
ablation work; they do not justify changing the already declared V5 test candidate.

Canonical temporal mean gates were temporal 0.722068, relation 0.186489, motif 0.064660,
and subgraph 0.026783. Illicit means were 0.708909, 0.193118, 0.065440, and 0.032533.
These are descriptive diagnostics, not explanations.

## Candidate novelty ledger

Standard prior methodology includes GRU temporal encoding, relation-specific message
functions, attention pooling, gated multi-view fusion, multi-task learning, and consistency
regularization. In-house repository components are the precise causal AMLSim motif-role
definitions, motif-conditioned pooling implementation, four-channel event/subgraph fusion,
bounded cross-scale interval loss, and the documented causal camouflage policy. Every
entry remains `literature_audit_still_required: true`; no global novelty claim is made.

## Failure cases

The seed registry stores identifiers, not raw sensitive rows. For each canonical split it
contains ten highest-scoring false positives, ten lowest-scoring illicit transactions, and
ten highest-ranked illicit transactions (30 identifiers per split). The dominant model-level
failure patterns are transaction threshold collapse, nearly all-positive subgraph decisions,
cycle-class collapse in the typology head, and validation sensitivity to relation-channel
inclusion. This seed is preparatory and is not the final P188 catalogue.

## Compute

The host used PyTorch 2.8.0+cpu, Python 3.12.13, no CUDA, and the same Intel64 CPU family
reported in Phase 6. Deterministic subgraph extraction was observed at 4.627 seconds.
Canonical history/context construction totaled 21.739/61.743 seconds. Canonical training
totaled 157.475 seconds and end-to-end run time totaled 189.401 seconds. Test inference was
240,459 events/s random and 379,015 events/s temporal; subgraph inference was 4,615 and
4,416 subgraphs/s. Python `tracemalloc` peaks were 166.764 and 167.688 MiB but exclude
native tensor allocations. Peak VRAM was 0 MiB. The secondary held-out training stage took
172.189 seconds. Ten meaningful development runs totaled 55.245 seconds end to end.

## Limitations and blockers

- AMLSim is synthetic and the local snapshot is not a commit-pinned simulator run.
- Results use one seed; no bootstrap interval or significance test is present.
- Only source `cycle` and `fan_in` typologies are verified; alerts are not legal proof.
- Subgraph splits share accounts and are not entity-disjoint.
- The transaction head still collapses at threshold 0.5; the subgraph and typology heads
  have their own opposite/class collapse patterns.
- No class weighting, focal loss, resampling, calibration, abstention, formal explanation,
  retrieval, report generation, or dashboard is implemented.
- Elliptic, Elliptic++, and IBM AML remain partial; Elliptic2 is `BLOCKED_SCHEMA`;
  Ethereum fraud is `BLOCKED_VALIDATION`; AMLworld access is blocked; IEEE-CIS lacks
  required tables; PaySim is partial; YelpChi and Amazon Fraud await prepared exports and
  licence resolution. None was silently promoted.

## Phase 8 readiness

The common transaction logits, fused embeddings, immutable partitions, fixed 0.5 baseline,
subgraph membership, and separate source typology masks allow P034 class weighting and P035
focal loss to change only the transaction loss. P036 SMOTE/SMOTE-Tomek and P037 Graph
Tran-SMOTE can consume training-only fused representations after split. P038 graph
augmentation can use the causal view interface without changing raw data. P039 synthesis
can target registered training subgraphs; P040 can validate realism/contamination against
the immutable positive/negative registry. P041 can mask permitted training labels while
preserving validation/test. P042 can compare every imbalance method against the frozen
CETRA-MoTIF and Phase 5/6 references. None of P034-P042 is implemented here.

## Verification and reproduction

The canonical execution produced two full transaction records, ten development records,
one smoke record, and one held-out stress record. Commands actually run and final results:

- `python -m ruff format --check src tests scripts`: 85 files already formatted.
- `python -m ruff check src tests scripts`: all checks passed.
- `python -m mypy src`: no issues in 54 source files.
- `python -m pytest`: 152 passed in 24.51 seconds with four non-failing
  joblib/PyTorch environment warnings. The first full run had 150 passes and two contract
  bookkeeping failures (new metric IDs and version assertion); both were corrected before
  the successful final run.
- `python -m pytest tests/test_phase7.py -q`: 24 passed in 2.24 seconds.
- `python -m pytest tests/test_smoke_graph.py -q`: 3 passed in 0.10 seconds.
- Master-plan validation found P001-P200 exactly once across 24 phases; generated Markdown
  matched the YAML ledger.
- Dataset registry, evidence matrix, Phase 2 contracts/fixtures/cards/report/catalog, and
  Phase 3, 4, 5, 6, and 7 validators all passed. Phase 7 validation confirmed five models,
  ten test-free development trials, two canonical runs, 782 subgraphs, and P029-P033.
- Model artifact validation accepted all 49 local Phase 5-7 experiment records.
- `git diff --check`: exit 0; only Windows LF-to-CRLF notices were emitted.
- `make --version`: unavailable because GNU Make is not installed. All required Make target
  bodies were executed directly; no Make target itself is claimed as run.

Clean-clone reproduction after lawful placement and verification of the same AMLSim snapshot:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev,phase4,phase5,phase6,phase7]"
.\.venv\Scripts\python.exe -m cetra_aml.data prepare --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.data build-splits --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.data build-graph --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.models build-subgraphs --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.models train-suite --phase 7 --profile development --mode development
.\.venv\Scripts\python.exe -m cetra_aml.models freeze-phase7
.\.venv\Scripts\python.exe -m cetra_aml.models train-suite --phase 7 --profile full --mode canonical
.\.venv\Scripts\python.exe -m cetra_aml.models typology-stress
.\.venv\Scripts\python.exe scripts\freeze_phase7_evidence.py
.\.venv\Scripts\python.exe scripts\validate_phase7.py
```

## Coverage and authoritative handoff

P001-P006 and P015-P033 are complete; P007-P010 and P013-P014 remain partial; P011 is
`BLOCKED_SCHEMA`; P012 is `BLOCKED_VALIDATION`; P034-P200 remain planned. Ledger counts are
25 complete, six partial, one `BLOCKED_SCHEMA`, one `BLOCKED_VALIDATION`, and 167 planned.

Major Phase 7 files are:

```text
configs/models/phase7/{models,smoke,development,full,camouflage,frozen_canonical}.yaml
evaluation_registry/{phase7_artifact_registry,phase7_subgraph_registry,phase7_test_firewall}.yaml
evaluation_registry/{phase7_evidence,phase7_typology_held_out_evidence}.json
evaluation_registry/{research_hypotheses_phase7,research_claims_phase7,candidate_novelty_phase7}.yaml
src/cetra_aml/evaluation/{phase7,phase7_data}.py
src/cetra_aml/models/cetra_motif.py
src/cetra_aml/schemas/*phase7*.schema.json
scripts/{freeze_phase7_evidence,validate_phase7}.py
tests/test_phase7.py
docs/{cetra_motif_architecture,phase_7_report}.md
```

This document is the authoritative Phase 7 handoff. All changes remain unstaged and
uncommitted. Phase 7 implements no new dataset acquisition, Phase 8 imbalance benchmark,
calibration, abstention, retrieval index, generated investigation report, dashboard,
five-seed study, or significance test.
