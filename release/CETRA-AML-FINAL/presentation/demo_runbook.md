# Frozen local demonstration

Run from the reviewed the reviewed repository root worktree with the existing isolated dashboard environment.

```powershell
.\.venv-dashboard\Scripts\python.exe scripts/run_phase20_dashboard.py --real-local --validate
.\.venv-dashboard\Scripts\python.exe scripts/run_phase20_dashboard.py --real-local --smoke --port 8524
.\.venv-dashboard\Scripts\python.exe scripts/run_phase20_dashboard.py --real-local --headless --port 8524
```

The launch binds to 127.0.0.1. Open http://127.0.0.1:8524 locally. Stop the interactive server with Ctrl+C after the demonstration. The bounded smoke command records startup, health and shutdown and stops its own server.

1. Show the case queue and the frozen-package scope.
2. Open an Ethereum case: model score, governance, TreeSHAP, saved evidence and report-unavailable state. SHAP is not causality.
3. Open an Elliptic2 case: component context and explicit intrinsic-explanation limitation.
4. Open an AMLSim case: keep CONTROLLED_SYNTHETIC visible and explain prediction-unavailable handling.
5. Show provenance and package hash without exporting private identifiers.
6. Show the report-provider blocked state. Real-report quality remains BLOCKED_UPSTREAM [C21-4].

No live training, inference, retrieval, provider call, internet or external API is part of this demonstration. Runtime validation is not investigator usability evidence. Human review is required; score is not guilt and retrieved evidence is not a legal conclusion.

## Offline fallback

If startup or a case fails, stop the server and use final_presentation.pptx (or final_presentation.md), the saved Elliptic/imbalance figures and appendix. Explain the package fields and unavailable state from the runbook. Label this a static evidence walkthrough. Do not claim live execution succeeded. Never open raw datasets or partial annotations to improvise a case.
