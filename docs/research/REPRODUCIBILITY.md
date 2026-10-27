# Reproducibility guide

## Two reproducibility levels

**Code reproducibility** means a clean clone can install the package, validate schemas and registries, run the CPU/offline tests, and execute synthetic fixtures.

**Numerical scientific reproducibility** means recomputing the registered metrics from the exact lawful data, split, checkpoint, and prediction artifacts used in the study. Those large or restricted artifacts are not in Git. A clean clone alone cannot reproduce the Phase 25H numbers.

Absence of the private bundle must result in `UNAVAILABLE`, not synthetic replacement or fabricated success.

## Environment

- Supported baseline: Python 3.11 (`>=3.11,<3.13`).
- Source layout: `src/cetra_aml`.
- Default tests: CPU-compatible and offline.
- Scientific execution may require optional `ml`, `graph`, `explainability`, or CUDA dependencies.
- The dashboard uses optional Streamlit and Plotly dependencies.

```powershell
git clone https://github.com/abizer007/xgnn-rag-crypto-aml-capstone.git
Set-Location xgnn-rag-crypto-aml-capstone
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev,ml,graph]"
```

## Clean-clone gates

```powershell
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m mypy src
.\.venv\Scripts\python.exe -m pytest -q

.\.venv\Scripts\python.exe scripts\validate_dataset_registry.py
.\.venv\Scripts\python.exe scripts\validate_dataset_cards.py
.\.venv\Scripts\python.exe scripts\validate_evidence_matrix.py
.\.venv\Scripts\python.exe scripts\validate_master_plan.py
.\.venv\Scripts\python.exe scripts\render_master_plan.py --check
.\.venv\Scripts\python.exe -m pytest tests\test_smoke_graph.py -q
```

The master execution plan is generated from `planning/master_work_breakdown.yaml`; do not edit `docs/master_execution_plan.md` manually.

## Dataset restoration

1. Read the relevant [dataset card](../../data_registry/dataset_cards/) and [acquisition guide](../dataset_acquisition.md).
2. Obtain the data from the recorded official source under its terms.
3. Place files under the dataset-specific ignored local path.
4. Verify expected schema, checksums, source conflicts, and preparation status.
5. Build or validate only the registered split for the intended prediction unit.

Raw datasets must not be committed. Presence does not resolve a pending licence or source conflict.

## Phase 25H scientific verification

The public repository contains schemas, verifier code, aggregate tables, public figures, and narrative evidence. Exact independent verification additionally requires the preserved authorized assessment bundle and the dependencies named by its freeze receipt.

After restoring checksum-matching artifacts:

```powershell
.\.venv\Scripts\python.exe scripts\verify_phase25h_post_assessment.py --no-write
.\.venv\Scripts\python.exe -m pytest -q tests\test_phase25h_post_assessment.py
```

Expected verified state:

- classification `FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE`;
- 31/31 completed runs;
- 8,841 aligned assessment rows and 408 positives;
- zero independently unverified calculations;
- no training, inference, retuning, checkpoint replacement, or threshold selection.

The historical `scripts/validate_phase25h.py` is a pre-authorization/non-assessment lifecycle validator. Its rejection of a present authorization receipt after assessment is expected and must not be “fixed” to manufacture a release pass.

## Figure and manuscript reproduction

The focused package is under `paper/springer_final/`. Public result figures can be regenerated from registered public tables with:

```powershell
.\.venv\Scripts\python.exe paper\springer_final\scripts\generate_figures.py
```

See [paper reproduction notes](../../paper/springer_final/REPRODUCE.md) for the exact LaTeX build and evidence prerequisites. The manuscript is technically compiled but requires human author and venue review.

## Dashboard

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dashboard]"
.\.venv\Scripts\python.exe scripts\run_phase20_dashboard.py --fixture --validate
.\.venv\Scripts\python.exe scripts\run_phase20_dashboard.py --fixture --serve
```

The server binds to `127.0.0.1`. Fixture mode is UI evidence only. Real mode requires saved case packages and does not create missing scientific results.

## Determinism and identities

The repository records deterministic seeds, configuration fingerprints, dataset/split identifiers, prediction and checkpoint hashes, environment/hardware metadata, elapsed time, resource peaks, artifact paths, and failure state where required by the relevant schema. These identity controls detect mismatches; they do not by themselves validate the scientific design.

## Known platform constraints

- Some historical scientific runs used CUDA and cannot be reproduced on CPU within practical time.
- Several data sources require manual access, credentials, or licence acceptance.
- Windows path and line-ending warnings can appear without indicating content changes.
- External URLs may become unavailable; the registry state and source audit remain the authority.
- Restricted source PDFs, model weights, prediction arrays, vector indexes, private authorization receipts, and final university binaries are intentionally excluded.

## What this release does not reproduce

This release performs no new data integration, training, inference, retrieval-index construction, generated investigation report, or dashboard experiment. It publishes code, contracts, evidence summaries, selected public artifacts, and verification instructions for work already completed.
