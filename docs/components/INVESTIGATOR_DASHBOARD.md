# Investigator dashboard

## Purpose

The investigator dashboard is a local research interface for exploring saved, checksum-validated case packages. It supports evidence inspection and workflow prototyping; it does not monitor a blockchain or make autonomous AML decisions.

## Technology and runtime

- Framework: Streamlit.
- Visualization: Plotly where available.
- Launcher: `scripts/run_phase20_dashboard.py`.
- App entry point: `dashboard/streamlit_app.py`.
- Binding: loopback only (`127.0.0.1`).
- Optional package extras: `dashboard`.

Install and validate fixture packages:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dashboard]"
.\.venv\Scripts\python.exe scripts\run_phase20_dashboard.py --fixture --validate
```

Launch fixture mode:

```powershell
.\.venv\Scripts\python.exe scripts\run_phase20_dashboard.py --fixture --serve
```

Run a bounded local health smoke:

```powershell
.\.venv\Scripts\python.exe scripts\run_phase20_dashboard.py --fixture --smoke
```

Real-local mode reads only configured saved case packages:

```powershell
.\.venv\Scripts\python.exe scripts\run_phase20_dashboard.py --real-local --data-root <approved-path> --serve
```

## Supported views

- Case selector and capability/status overview.
- Saved graph nodes and edges with bounded sizes.
- Transaction/event table and native-step timeline.
- Saved risk score, uncertainty, calibration/abstention state where available.
- Separate feature, structural, motif, and missing-explanation states.
- Ranked evidence with source identity, authority, jurisdiction, date, and passage provenance.
- Historical-case candidates clearly separated from established matches.
- Saved generated report display when a valid bound report exists.
- Analyst feedback and review-state events in fixture/real namespaces.
- Deterministic redacted Markdown/JSON export of approved saved content.
- Read-only Phase 25D scientific-status sidecar.

## Data and security boundaries

The loader reads a checksum-pinned replay manifest, integration configuration, source metadata, and manifest-listed package files. It does not follow package provenance into raw data, model weights, annotations, or qrels. Package paths are constrained after symlink resolution. Text is rendered through literal controls rather than unsafe HTML.

Telemetry and file watching are disabled by the launcher. There is no external iframe, remote image renderer, blockchain lookup, or automatic evidence navigation.

## Current limitations

- No authentication, authorization, multi-user deployment, or production hardening.
- No real-time ingestion, alert streaming, or autonomous investigation.
- Fixture packages are UI evidence, not scientific or operational results.
- Phase 25D result integration is partial/read-only and not bound to every historical case.
- Missing reports, qrels, calibrated scores, or explanations remain visibly unavailable.
- Human usefulness, investigation capacity, false-positive cost, and accessibility are not fully evaluated.
- A valid score or explanation is not proof of criminal conduct.

Authoritative contract: [`docs/investigator_dashboard_contract.md`](../investigator_dashboard_contract.md). Phase 25 integration status: [`docs/phase25/phase25d_dashboard_integration.md`](../phase25/phase25d_dashboard_integration.md).
