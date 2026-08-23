# CETRA-AML Reproducibility

## Supported environment

The package supports Python `>=3.11,<3.13`; Python 3.11 is the clean-clone baseline. Default tests
are offline and CPU-compatible. Frozen Phase 9A evidence records Python 3.12.13, NumPy 1.26.4,
scikit-learn 1.9.0, and SHAP 0.49.1.

## Clean-clone setup

```powershell
git clone https://github.com/abizer007/xgnn-rag-crypto-aml-capstone.git
cd xgnn-rag-crypto-aml-capstone
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev,phase4,phase5,phase6,phase7,phase8,explainability]"
```

The declared extras are syntactically defined in `pyproject.toml`: `dev` supplies quality tools;
`phase4`–`phase8` supply registered modeling dependencies; `explainability` pins SHAP 0.49.1 and
adds the supported tabular dependencies. The separate `rag` and `dashboard` extras exist for future
phases and do not mean those systems are implemented.

## Raw-data policy and checksums

Raw/proprietary datasets are never committed. Obtain them from the original sources under their
terms and place them only as documented in [dataset acquisition](dataset_acquisition.md). File
presence is not licence approval. The bounded local inventory and SHA-256 registry live under
[`data_registry/checksums/raw/`](../data_registry/checksums/raw/); dataset-specific readiness and
blockers live in [`data_registry/datasets.yaml`](../data_registry/datasets.yaml).

Run registry and source-contract checks before preparation:

```powershell
.\.venv\Scripts\python.exe scripts\validate_dataset_registry.py
.\.venv\Scripts\python.exe scripts\validate_data_contracts.py
.\.venv\Scripts\python.exe scripts\validate_data_fixtures.py
.\.venv\Scripts\python.exe scripts\validate_dataset_cards.py
.\.venv\Scripts\python.exe scripts\generate_dataset_catalog.py --check
```

## Preparation and immutable splits

Dataset commands fail closed when inputs or capabilities are missing. AMLSim's historical Phase 3
pipeline is:

```powershell
.\.venv\Scripts\python.exe -m cetra_aml.data prepare --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.data build-splits --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.data build-graph --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.data build-structural-features --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.data build-temporal-features --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.data detect-motifs --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.data validate-splits --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.data audit-splits --dataset amlsim
```

Never regenerate a registered split casually. Split identifiers, memberships, fingerprints, and
leakage audits are immutable evidence. Training preprocessing must use only permitted training
rows; validation/test statistics must not influence normalization, imputation, feature selection,
or semantic KNN views.

## Model and explanation reproduction

Historical model commands and frozen configuration identifiers are recorded in their phase reports
and registries. Canonical experiments should not be rerun merely to obtain different metrics.

The clean-clone Phase 9A contract is:

```powershell
.\.venv\Scripts\python.exe scripts\validate_phase9a.py
.\.venv\Scripts\python.exe -m pytest tests\test_phase9a.py -q
```

These commands validate committed schemas, fingerprints, evidence, privacy rules, numerical
diagnostics, and focused unit behavior. Recomputing the real 703-account explanation additionally
requires:

- the lawfully acquired checksum-matching Ethereum account source;
- the registered prepared/quarantine and immutable split artifacts;
- the exact frozen MDA-D HGB artifact and preprocessing/feature-order fingerprints;
- SHAP 0.49.1 and the declared explainability dependencies.

The canonical explainer uses CPU interventional TreeSHAP in probability space and a deterministic
512-account training-only background. CUDA may be available but was intentionally not used.

## Complete offline quality gate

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
.\.venv\Scripts\python.exe scripts\validate_phase7.py
.\.venv\Scripts\python.exe scripts\validate_phase8.py
.\.venv\Scripts\python.exe scripts\validate_multi_dataset_activation_a.py
.\.venv\Scripts\python.exe scripts\validate_multi_dataset_activation_b.py
.\.venv\Scripts\python.exe scripts\validate_multi_dataset_activation_c.py
.\.venv\Scripts\python.exe scripts\validate_multi_dataset_activation_d.py
.\.venv\Scripts\python.exe scripts\validate_phase9a.py
.\.venv\Scripts\python.exe -m pytest tests\test_smoke_graph.py -q
git diff --check
```

The `--real-local` MDA-A/B modes are separate because they require local raw/prepared payloads.
GNU Make users can use the corresponding targets; direct commands above are the portable Windows
contract.

## CPU/GPU and ignored artifacts

Default validators and tests require no GPU. Some historical MDA-D neural runs used CUDA, while
the canonical Phase 9A SHAP computation used CPU. Hardware, runtime, environment, and resource
scope are recorded per evidence file; missing portable peak measurements remain explicit.

Ignored local/heavy artifacts include raw and prepared payloads (except compact manifests), model
checkpoints, prediction arrays, embeddings, local complete explanation matrices/JSONL, retrieval
indexes, caches, logs, credentials, environments, and third-party publisher PDFs. Compact schemas,
registries, checksums, manifests, firewalls, and evidence summaries remain versioned.
