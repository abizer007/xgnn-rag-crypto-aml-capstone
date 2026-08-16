# Phase 4 Completion Report

## Scope and integrity statement

This report covers P020 and P021 only. Phase 4 establishes reproducible, leakage-safe
classical and feed-forward baselines over registered prepared feature views. No model
reads raw CSV input. No graph neural network, graph convolution, learned neighborhood
aggregation, temporal GNN, graph transformer, contrastive graph learner, explainer,
calibrator, retrieval component, LLM investigation-report generator or dashboard was
implemented. **P022 remains planned** and Phase 5 was not started.

Only AMLSim is model-ready. The executed evidence is a deterministic CPU **smoke
subsample**, not a full-data benchmark or a formal comparative result. The sample uses
10,000 training, 5,000 validation and 5,000 test rows inside each immutable registered
split. It has very small positive validation/test support and must not be used for
substantive model ranking claims.

## P001–P200 coverage

| Range | State after Phase 4 |
|---|---|
| P001–P006 | Complete; existing Phase 1/2 contracts preserved |
| P007–P010 | Partial, exactly as recorded by Phase 3 |
| P011 | `BLOCKED_SCHEMA` |
| P012 | `BLOCKED_VALIDATION` |
| P013–P014 | Partial |
| P015–P019 | Complete Phase 3 infrastructure |
| P020 | **Complete**: required classical and H1 hybrid baselines |
| P021 | **Complete**: four MLP views and optional two-stage encoder baseline |
| P022–P200 | Planned; no work started |

## Repository tree

```text
configs/models/phase4/
├── models.yaml
├── smoke.yaml
├── development.yaml
└── full.yaml
evaluation_registry/
├── feature_views/amlsim.yaml
├── prediction_tasks/amlsim_transaction_alert_membership_v1.yaml
├── phase4_model_readiness.yaml
├── phase4_artifact_registry.yaml
└── phase4_smoke_evidence.json
src/cetra_aml/
├── evaluation/{readiness,features,preprocessing,metrics,classical,neural,phase4}.py
├── evaluation/__main__.py
├── models/mlp.py
└── schemas/{feature_view_registry,phase4_model_readiness,prediction_task,
    phase4_artifact_registry,phase4_smoke_evidence}.schema.json
scripts/
├── freeze_phase4_smoke_evidence.py
└── validate_phase4.py
tests/test_phase4.py
docs/{phase_4_model_readiness,phase_4_baselines,phase_4_report}.md
```

## Prediction and feature contracts

AMLSim's registered target is transaction-edge alert membership: `TX_ID` identifies an
observation and prepared `fraud` preserves source `IS_FRAUD`/alert linkage. It is not
account-risk ground truth, a motif label or independently adjudicated criminal conduct.
There are zero prepared unknown labels; the general contract excludes unknowns from
loss, class weights and supervised metrics.

F0–F6 are available subject to their source artifacts. F2/F4/F6 use transductive
full-public-graph structural features and are restricted to stratified random runs. F3
and F5 use causal Phase 3 temporal fields. F7 is unsupported because the existing motif
artifact is scoped to source alerts and would encode target membership. The temporal
trainer fails closed for every non-causal view.

## Implemented baselines

P020 includes most-frequent and stratified dummies, unweighted and balanced logistic
regression, modified-Huber SGD, decision tree, random forest, extra trees and histogram
gradient boosting. H1 runs logistic regression, random forest and histogram gradient
boosting over F6.

P021 includes `MLP-Transaction` (F1), `MLP-Structural` (F2), `MLP-Temporal` (F3) and
`MLP-Hybrid` (F6). These are ordinary dense feed-forward networks. The optional H3
baseline trains an MLP encoder, extracts embeddings without validation/test labels and
fits balanced logistic regression on training embeddings only. H4 score fusion was
optional and was not implemented.

## Smoke execution evidence

All 19 registered smoke runs succeeded with seed 42. Values below are exact but are
implementation smoke evidence only. `AP` is positive-class average precision and F1
uses the fixed Phase 4 threshold.

| Model | View | Split | Test AP | Test F1 |
|---|---|---|---:|---:|
| Dummy most frequent | F1 | random | 0.001400 | 0.000000 |
| Dummy stratified | F1 | random | 0.001400 | 0.000000 |
| Logistic regression | F1 | random | 0.001492 | 0.000000 |
| Logistic regression balanced | F1 | random | 0.001501 | 0.003692 |
| Modified-Huber SGD | F1 | random | 0.001400 | 0.000000 |
| Decision tree | F1 | random | 0.030021 | 0.021352 |
| Random forest | F1 | random | 0.374010 | 0.098361 |
| Extra trees | F1 | random | 0.003570 | 0.002793 |
| Histogram gradient boosting | F1 | random | 0.123433 | 0.187500 |
| Logistic hybrid | F6 | random | 0.057266 | 0.025974 |
| Random forest hybrid | F6 | random | 0.235002 | 0.200000 |
| Histogram gradient boosting hybrid | F6 | random | 0.559538 | 0.461538 |
| MLP transaction | F1 | random | 0.003051 | 0.000000 |
| MLP structural | F2 | random | 0.006803 | 0.000000 |
| MLP temporal | F3 | temporal | 0.005506 | 0.000000 |
| MLP hybrid | F6 | random | 0.006116 | 0.000000 |
| MLP encoder + logistic | F6 | random | 0.019700 | 0.009868 |
| Logistic temporal | F3 | temporal | 0.018376 | 0.027100 |
| Dummy most frequent | F1 | temporal | 0.001400 | 0.000000 |

The machine-readable authority is `evaluation_registry/phase4_smoke_evidence.json`.
Every record carries the source experiment-record checksum, configuration checksum,
preprocessing hash, partition counts and explicit `full_data_result: false`. Local
models, fitted preprocessors, candidate histories and prediction arrays remain under
ignored artifact paths and are not committed.

## Registered dataset status

| Dataset | Phase 4 status / blocker |
|---|---|
| AMLSim | Eligible; random and temporal prepared views used |
| Elliptic | Ineligible: partial preparation/licence pending |
| Elliptic++ | Ineligible: partial preparation/licence pending |
| IBM AML | Ineligible: scalable preparation pending |
| Elliptic2 | Ineligible: zero-byte, misnamed partial file |
| Ethereum fraud | Ineligible: contradictory duplicate labels |
| IEEE-CIS | Ineligible: submission template only |
| PaySim | Ineligible: partial preparation/terms pending |
| YelpChi / Amazon Fraud | Ineligible: prepared export and licence pending |
| AMLworld | Ineligible: unavailable authoritative local release |

Auxiliary illicit-address sources remain enrichment-only and are not prediction tasks.
No status was changed to create additional experiments.

## Verification

Successful Phase 4 execution completed in Python 3.12.13 with NumPy 1.26.4,
scikit-learn 1.9.0 and PyTorch 2.8.0+cpu:

- bounded Phase 4 smoke suite: 19/19 succeeded;
- focused Phase 4 tests: 8 passed;
- required sanity, classical, hybrid, MLP and temporal configurations all emitted
  schema-valid local experiment records.

The final completion gate produced these exact successful results:

- `ruff format --check .`: 114 files already formatted;
- `ruff check .`: all checks passed;
- `mypy src`: no issues in 42 source files;
- `pytest -q`: 79 passed, with one non-failing joblib CPU-count warning, in 52.17 s;
- `pytest tests/test_smoke_graph.py -q`: 3 passed in 0.10 s;
- master-plan validator: P001-P200 exactly once, 24 phases, references and artifacts
  resolve;
- generated-plan check: Markdown matches the YAML ledger;
- dataset-registry validator: all 11 sources valid;
- evidence-matrix validator: P1-P26 and S1 present with hashes verified;
- Phase 2 contract, fixture, card and report validators: all passed;
- generated dataset catalog check: matches the role registry;
- Phase 3 validator: 13 roles, 53 inventory records and AMLSim artifacts valid;
- Phase 4 validator: 11 readiness records, AMLSim eligible, F0-F7 registered and
  19 local experiment records schema-valid.

Commands actually run for the final gate were the repository's Ruff format and lint
commands, `mypy src`, full and graph-smoke pytest commands, every validator listed
above, and the catalog and master-plan generation checks. An initial ad hoc
`mypy src tests scripts` invocation was not a valid project target because `scripts/`
is deliberately excluded and contains no typed package; the configured strict
`mypy src` target then passed. Development and full training profiles were not run.

## Created and changed files

The tree above lists all new Phase 4 files. Existing files changed in the same change
are `README.md`, `Makefile`, `pyproject.toml`, the metric registry, experiment-result
schema, package version, model/evaluation package descriptions, master YAML ledger,
generated master plan and the package-version smoke assertion. Raw data and Phase 3
prepared artifacts were not modified. The pre-existing untracked `data/Elliptic2/`
folder was not changed.

## Unresolved issues and limitations

- AMLSim example-data terms and simulator commit remain pending; the dataset is
  synthetic and not cryptocurrency transaction evidence.
- Only AMLSim has complete prepared Phase 4 inputs.
- Smoke partitions contain only 6–7 positives in validation/test; the displayed model
  values are unstable and unsuitable for scientific ranking.
- No development or full-data profile was executed.
- No five-seed protocol, confidence interval, significance test or formal ablation was
  run; those later-phase protocols remain untouched.
- `peak_ram` currently records Python `tracemalloc` scope, not whole-process resident
  memory. GPU runs were not executed and peak VRAM is zero for CPU evidence.
- Outputs are uncalibrated. No operational threshold, alert budget, abstention or
  confidence-governance claim is made.
- F6 cannot be used for temporal evaluation until Phase 3 produces an approved
  split-visible causal structural artifact.

The next-phase boundary is P022 GCN. It remains a future task, not an implied next action
in this change. No Phase 5 work is present.

## Clean-clone reproduction

After lawful placement of the same AMLSim raw snapshot and verification of its source
terms/checksums:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[phase4,dev]"
.\.venv\Scripts\python.exe -m cetra_aml.data prepare --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.data build-splits --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.data build-graph --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.data build-structural-features --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.data build-temporal-features --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.evaluation run-suite --profile smoke
.\.venv\Scripts\python.exe scripts/freeze_phase4_smoke_evidence.py
.\.venv\Scripts\python.exe scripts/validate_phase4.py
```

Phase 4 does not implement real integration for any additional dataset, train any graph
neural network, build a retrieval index, generate an investigation report, or build a
dashboard.
