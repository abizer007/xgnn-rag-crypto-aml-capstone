# Phase 6 Completion Report

## Scope and status

This is the authoritative handoff for Phase 6 P026-P028 only. Implementation is
complete and the canonical AMLSim execution matrix completed 8/8 full-split downstream
runs plus two label-independent pretraining stages. All canonical runs used seed 42,
unweighted binary cross-entropy, AdamW, a fixed 0.5 threshold, the immutable registered
splits, and CPU. The tracked result scope is
`FULL_REGISTERED_AMLSIM_SINGLE_SEED_TEMPORAL_FOUNDATION`.

| Task | Component | Status | Major artifact | Real-data evidence | Blocker |
|---|---|---|---|---|---|
| P026 | Causal temporal GNN and bounded-history temporal transformer | complete | `models/temporal.py`, `evaluation/temporal_data.py` | four full AMLSim runs | none |
| P027 | Paper-inspired causal Haar wavelet-temporal model | complete | Haar implementation and wavelet policy | two full AMLSim runs | none |
| P028 | NT-Xent temporal pretraining and downstream fine-tuning | complete | separable projection head and pretraining checkpoints | two pretraining + two full fine-tuning runs | none |

Implementation and scientific execution are separately visible in the per-run manifests.
AMLSim is the only current model-ready dataset; no missing external dataset delayed Phase 6.

## Temporal contract

AMLSim timestamps 0-199 are native discrete simulation steps only. They are not hours,
days, blocks, seconds, or calendar dates. Elapsed time is called **native-step delta**.
Events are ordered deterministically by timestamp ascending and then transaction ID
ascending. For multiple events at one timestamp, an earlier transaction ID may influence
a later transaction ID.

Every endpoint history follows **predict-before-update**: the source and destination
histories are captured, the current transaction is predicted, and only then is the event
appended to both account histories. Batches consume histories precomputed at those exact
causal cutoffs, so events in one batch cannot exchange state.

The random-split canonical policy processes the full event order but permits only
training-assigned events to update state. Validation and test events never update the
state used for random-split fitting. The temporal split trains only on native timestamps
0-139. During sequential validation (140-169) and test (170-199), state may evolve through
previously observed transaction features, but no evaluation label enters state or model
selection. Each loader call constructs a new local state; no run can inherit memory.

Phase 6 deliberately does not reuse Phase 5 whole-training-snapshot degrees or fitted
normalization. Every account receives a constant-safe base channel; current and historical
amount/timestamp inputs use fixed `log1p` transforms, and learned differentiation comes
from permitted bounded history. This prevents later training events or training-period
statistics from changing an earlier event input.

## Models and architecture matrix

All models preserve the transaction-risk contract:

`causal account representations -> source/destination transaction context -> transaction-level risk head`

The head concatenates source and destination representations, absolute difference,
elementwise product, and the current transaction features. It has one 16-unit hidden
layer and 1,105 parameters. No account-level fraud target was fabricated.

| Model | Parameters (encoder/head) | Layers | Hidden | History | Time encoding | Heads | State policy | Best epoch | Runtime random / temporal (s) |
|---|---:|---:|---:|---:|---|---:|---|---:|---:|
| Temporal GNN | 2,961 (1,856/1,105) | 1 | 16 | last 4 | sinusoidal native-step delta, dim 4 | - | ephemeral bounded history | 2 | 50.189 / 29.922 |
| Temporal transformer | 3,553 (2,448/1,105) | 1 | 16 | last 4 | same | 2 | per-event sparse history attention | 2 | 73.142 / 60.947 |
| Wavelet-temporal | 3,553 (2,448/1,105) | 1 | 16 | last 4 | same | 2 | causal Haar window then bounded attention | 2 | 59.487 / 57.032 |
| Contrastive temporal | 2,961 (1,856/1,105) | 1 | 16 | last 4 | same | - | pretrained encoder, new downstream head | 2 | 110.669 / 123.045 |

The transformer never builds global event-by-event or node-by-node attention. Its maximum
attention neighborhood is four earlier account events. The wavelet model is an honest
repository-compatible, paper-inspired adaptation, not an exact reproduction of a cited
architecture.

## Experiment matrix

| Model | Random experiment | Temporal experiment | Status |
|---|---|---|---|
| Temporal GNN | `phase6-full-temporal_gnn-amlsim_stratified_random_v1-s42-d4a39391df` | `phase6-full-temporal_gnn-amlsim_temporal_v1-s42-0f790e78d8` | 2/2 succeeded |
| Temporal transformer | `phase6-full-temporal_transformer-amlsim_stratified_random_v1-s42-1bd79384bb` | `phase6-full-temporal_transformer-amlsim_temporal_v1-s42-34bfedea4b` | 2/2 succeeded |
| Wavelet-temporal | `phase6-full-wavelet_temporal-amlsim_stratified_random_v1-s42-bb29ec1c7f` | `phase6-full-wavelet_temporal-amlsim_temporal_v1-s42-af12816329` | 2/2 succeeded |
| Contrastive temporal | `phase6-full-contrastive_temporal-amlsim_stratified_random_v1-s42-8157a8f681` | `phase6-full-contrastive_temporal-amlsim_temporal_v1-s42-bc09a33bd1` | 2/2 succeeded |

## Random-split results

These are exact full-data test metrics at threshold 0.5. AP is illicit-class average
precision / PR-AUC. Accuracy is diagnostic only and is not a selection metric.

| Phase 6 model | PR-AUC | ROC-AUC | Precision | Recall | Illicit F1 | Predicted + / actual + |
|---|---:|---:|---:|---:|---:|---:|
| Temporal GNN (scratch) | 0.010383 | 0.920664 | 0.000000 | 0.000000 | 0.000000 | 0 / 259 |
| Temporal transformer | 0.010273 | 0.903681 | 0.000000 | 0.000000 | 0.000000 | 0 / 259 |
| Wavelet-temporal | 0.004503 | 0.820161 | 0.000000 | 0.000000 | 0.000000 | 0 / 259 |
| Contrastively pretrained temporal | 0.007585 | 0.889239 | 0.000000 | 0.000000 | 0.000000 | 0 / 259 |

Unmodified Phase 5 static references:

| Static model | PR-AUC | ROC-AUC | Precision | Recall | Illicit F1 |
|---|---:|---:|---:|---:|---:|
| GCN | 0.001006 | 0.407753 | 0.000874 | 0.185328 | 0.001740 |
| GraphSAGE | 0.001132 | 0.423680 | 0.001095 | 0.023166 | 0.002091 |
| GAT | 0.003426 | 0.753793 | 0.000000 | 0.000000 | 0.000000 |
| GIN | 0.005941 | 0.756509 | 0.000000 | 0.000000 | 0.000000 |
| Skip-GCN | 0.001515 | 0.547236 | 0.001309 | 1.000000 | 0.002614 |

## Temporal-split results

| Phase 6 model | PR-AUC | ROC-AUC | Precision | Recall | Illicit F1 | Predicted + / actual + |
|---|---:|---:|---:|---:|---:|---:|
| Temporal GNN (scratch) | 0.039350 | 0.965618 | 0.000000 | 0.000000 | 0.000000 | 0 / 274 |
| Temporal transformer | 0.036221 | 0.966189 | 0.000000 | 0.000000 | 0.000000 | 0 / 274 |
| Wavelet-temporal | 0.010736 | 0.871015 | 0.000000 | 0.000000 | 0.000000 | 0 / 274 |
| Contrastively pretrained temporal | 0.012244 | 0.930180 | 0.000000 | 0.000000 | 0.000000 | 0 / 274 |

Unmodified Phase 5 static references:

| Static model | PR-AUC | ROC-AUC | Precision | Recall | Illicit F1 |
|---|---:|---:|---:|---:|---:|
| GCN | 0.001108 | 0.428398 | 0.000404 | 0.014599 | 0.000786 |
| GraphSAGE | 0.001185 | 0.392522 | 0.001328 | 0.018248 | 0.002476 |
| GAT | 0.007390 | 0.832625 | 0.000000 | 0.000000 | 0.000000 |
| GIN | 0.006504 | 0.842221 | 0.000000 | 0.000000 | 0.000000 |
| Skip-GCN | 0.001276 | 0.493524 | 0.001371 | 1.000000 | 0.002739 |

Ranking improved relative to several static references, especially on the temporal split,
while every Phase 6 model predicted zero illicit transactions at the fixed threshold.
This is severe minority collapse, not an implementation failure. Phase 6 does not change
the unweighted loss, tune the threshold, rebalance labels, or begin the Phase 8 imbalance
benchmark.

## Contrastive pretraining

The objective is symmetric NT-Xent / InfoNCE at temperature 0.2. A positive pair is two
independently augmented causal views of the same event context. Negatives are other event
contexts in the batch; this creates a documented false-negative risk when different events
share latent behavior. Fraud labels are not an input to view creation, pair construction,
negative sampling, encoder pretraining, or the projection head.

Augmentations use 0.1 feature masking, 0.1 bounded historical-event dropout, and 0.1
oldest-history truncation. They act only on already permitted past histories. Pretraining
uses one epoch, batch size 4,096, projection dimension 16, and all training-assigned events.
Random-split validation/test events are excluded. Temporal pretraining ends at timestamp
139; timestamps 140-199 are rejected. The projection head is absent from downstream
fine-tuning.

| Split | Pretraining events | Final loss | Pretraining runtime (s) | Scratch PR-AUC | Pretrained PR-AUC | Scratch ROC-AUC | Pretrained ROC-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Random | 926,263 | 6.233118 | 89.208 | 0.010383 | 0.007585 | 0.920664 | 0.889239 |
| Temporal | 923,579 | 6.273617 | 101.279 | 0.039350 | 0.012244 | 0.965618 | 0.930180 |

The matched pretrained runs completed and therefore demonstrate functional P028 transfer,
but did not improve downstream test ranking over the same scratch encoder in this seed.
No superiority, significance, or generalization claim is made.

## Wavelet evidence

The causal signal per historical endpoint event is direction, fixed-log amount,
transaction type, and native-step delta. Windows contain the last four permitted account
events and use deterministic left-zero padding. A two-level orthonormal Haar decomposition
produces one coarse component and temporal-scale detail components; the flattened
pre-attention representation dimension is 28 after sinusoidal time expansion. No
coefficient is described as frequency in Hz.

The transform runs independently at each event cutoff. The adversarial test changes a
future activity amount to a large spike and proves that all earlier histories and Haar
coefficients remain bitwise unchanged. Known-sequence values, dimensions, padding,
gradient flow, and end-to-end training also pass.

## Leakage and temporal-causality audit

| Control | Canonical behavior | Result |
|---|---|---|
| Event order | timestamp ascending, then transaction ID ascending | PASS |
| Current event | predicted before either endpoint history update | PASS |
| Same timestamp | only earlier transaction IDs may affect later IDs | PASS |
| Random state | only training-assigned events update state | PASS |
| Temporal training | maximum native timestamp 139 | PASS |
| Evaluation state | prior observed features allowed; labels hidden | PASS |
| Pretraining boundary | random training membership only; temporal 0-139 only | PASS |
| Future spike | cannot change earlier histories or Haar coefficients | PASS |
| Event batching | independent precomputed histories; batch vs isolated scores match | PASS |
| Run isolation | fresh local history state per loader call | PASS |
| Preprocessing | fixed transforms; no fitted future statistics | PASS |
| Global topology | no full-graph degree, PageRank, components, or future edge input | PASS |

## Compute

The host reported `Intel64 Family 6 Model 186 Stepping 2, GenuineIntel`, PyTorch
2.8.0+cpu, Python 3.12.13, and no CUDA. Eight sequential full runs used 564.432 seconds
of recorded end-to-end run time: 334.507 seconds supervised training and 190.486 seconds
contrastive pretraining. Training throughput ranged from 26,665.6 to 97,312.9 events/s;
test inference throughput ranged from 115,347.8 to 315,991.4 events/s. Per-run causal
history construction took about 23.4-29.9 seconds. The logical bounded state is 640,000
bytes for 10,000 accounts, four events, four float32 signal values.

The slowest run was contrastive temporal on the temporal split at 123.045 seconds,
including 101.279 seconds of pretraining. No canonical run was aborted or compute-blocked.
Python `tracemalloc` peaks were 21.851-73.470 MiB, but exclude native tensor allocations
and history tensors allocated before tracing. A point-in-time process observation during
contrastive pretraining was approximately 1.0 GiB working set; it is not claimed as a
measured peak. Peak VRAM was 0 MiB.

## Failures, blockers, and limitations

An initial bounded implementation audit detected that reusing Phase 5 whole-training
snapshot degrees and train-fit scaling would violate event-level causality. The in-progress
full artifacts were removed before evidence freeze, the loader was corrected to constant-safe
account inputs and fixed transforms, all smoke runs were repeated, and only the corrected
feature fingerprint appears in the eight frozen full records.

Existing dataset states remain unchanged: Elliptic, Elliptic++ and IBM AML are partial;
Elliptic2 is `BLOCKED_SCHEMA`; Ethereum fraud is `BLOCKED_VALIDATION`; AMLworld is blocked
on access; IEEE-CIS lacks required tables; PaySim remains partial; YelpChi and Amazon Fraud
await prepared exports and licence resolution. AMLSim terms, simulator revision, and the
independent evidentiary meaning of alert membership remain pending verification.

Limitations include one seed, two supervised epochs, one pretraining epoch, history length
four, a small model family, fixed threshold, unweighted loss, synthetic AMLSim data,
possible in-batch false negatives, and non-whole-process memory measurement. These are
functionality and foundation results, not the final ablation, imbalance, or statistical study.

## Phase 7 readiness

P029 may consume causal event/account representations and immutable transaction IDs to
construct separately registered subgraph targets. P030 may reuse the causal event-history
API while adding only verified relation semantics. P031 may benchmark camouflage robustness
against these frozen Phase 6 encoders. P032 may attach a separately contracted subgraph
head without changing transaction supervision. P033 may use verified AMLSim source alert
typologies while preserving the distinction between motif candidates and labels. None of
P029-P033 is implemented here.

## Verification

Pre-change validation passed with 73 formatted files, clean Ruff lint, strict mypy over
48 source files, Phase 3/4/5 validators, a valid P001-P200 ledger, and 112/112 tests in
159.11 seconds. Phase 6 bounded profiling then completed fixture forward/backward checks,
the eight-run smoke matrix, and the corrected eight-run full matrix.

Final command results are recorded after the complete regression gate below:

- Ruff format check: 79 files already formatted; Ruff lint: all checks passed.
- Strict mypy: no issues in 51 source files.
- Full pytest: 128 passed with four non-failing environment/PyTorch warnings in
  141.30 seconds. Focused Phase 6 pytest: 16 passed with three PyTorch warnings in
  27.93 seconds. CPU graph smoke: 3 passed in 0.54 seconds.
- Master plan: P001-P200 exactly once across 24 phases; generated Markdown matched.
- Dataset registry, evidence matrix, Phase 2 contracts/fixtures/cards/report/catalog,
  Phase 3, Phase 4, Phase 5 and Phase 6 validators: all passed.
- Model artifact validation: 36 Phase 5/6 downstream records validated, including the
  eight full Phase 6 records. The explicit smoke pretraining CLI completed with 2,048
  events, maximum timestamp 69, loss 6.200537, and `labels_consumed=false`.
- `git diff --check`: exit 0; only Windows LF-to-CRLF notices were emitted.
- `make --version`: exit 1 because `make` was not recognized on PATH. All Make target
  bodies required for completion were executed directly.

```powershell
.\.venv\Scripts\python.exe -m ruff format --check src tests scripts
.\.venv\Scripts\python.exe -m ruff check src tests scripts
.\.venv\Scripts\python.exe -m mypy src
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe scripts\validate_master_plan.py
.\.venv\Scripts\python.exe scripts\render_master_plan.py --check
.\.venv\Scripts\python.exe scripts\validate_dataset_registry.py
.\.venv\Scripts\python.exe scripts\validate_evidence_matrix.py
.\.venv\Scripts\python.exe scripts\validate_data_contracts.py
.\.venv\Scripts\python.exe scripts\validate_data_fixtures.py
.\.venv\Scripts\python.exe scripts\validate_dataset_cards.py
.\.venv\Scripts\python.exe scripts\validate_phase2_report.py
.\.venv\Scripts\python.exe scripts\generate_dataset_catalog.py --check
.\.venv\Scripts\python.exe scripts\validate_phase3.py
.\.venv\Scripts\python.exe scripts\validate_phase4.py
.\.venv\Scripts\python.exe scripts\validate_phase5.py
.\.venv\Scripts\python.exe scripts\validate_phase6.py
.\.venv\Scripts\python.exe -m pytest tests\test_smoke_graph.py -q
git diff --check
```

GNU Make availability is checked separately. If it is unavailable, the versioned
`validate-phase6`, `phase6-check`, and `phase6-amlsim` bodies above are the direct commands;
no Make target is claimed as executed when only its body ran.

## Coverage, repository changes, and reproduction

P001-P006 and P015-P028 are complete; P007-P010 and P013-P014 remain partial; P011 is
`BLOCKED_SCHEMA`; P012 is `BLOCKED_VALIDATION`; P029-P200 remain planned. Ledger counts
are 20 complete, six partial, one `BLOCKED_SCHEMA`, one `BLOCKED_VALIDATION`, and 172 planned.

Major Phase 6 additions are:

```text
configs/models/phase6/{models,smoke,full}.yaml
evaluation_registry/{phase6_artifact_registry.yaml,phase6_feature_policy.yaml,phase6_evidence.json}
src/cetra_aml/models/temporal.py
src/cetra_aml/evaluation/{temporal_data.py,phase6.py}
src/cetra_aml/schemas/{phase6_experiment,phase6_evidence}.schema.json
scripts/{freeze_phase6_evidence.py,validate_phase6.py}
tests/test_phase6.py
docs/phase_6_report.md
```

Supporting updates extend the model CLI, package exports, feature registry/schema, README,
Make/CI gates, package version, master YAML ledger, and generated execution plan. Raw data,
split memberships, Phase 5 results, labels, and metric definitions were not changed.

Clean-clone reproduction after lawful placement and verification of the same AMLSim snapshot:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev,phase4,phase5,phase6]"
.\.venv\Scripts\python.exe -m cetra_aml.data prepare --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.data build-splits --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.data build-graph --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.models train-suite --phase 6 --profile full
.\.venv\Scripts\python.exe scripts\freeze_phase6_evidence.py
.\.venv\Scripts\python.exe scripts\validate_phase6.py
```

Phase 6 implements no real integration beyond the existing AMLSim pipeline, no P029-P033
model, imbalance benchmark, calibration, uncertainty, explanation, retrieval index,
generated investigation report, dashboard, five-seed study, or statistical significance
test. All files remain unstaged and uncommitted.
