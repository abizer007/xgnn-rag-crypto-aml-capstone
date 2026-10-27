# Phase 25G publication addendum

This is a preparation-only, development-evidence package. The locked steps 42-49 retrospective assessment was not executed. Independent verification restored all 31 frozen checkpoints and reproduced all 30 stored neural validation prediction records, but it identified blocking protocol/output-contract inconsistencies. Final readiness is `NOT_READY_FOR_SUBMISSION`.

Figures 1-4 and 6 remain the checksum-bound Phase 25F development figures. Figure 5 remains the pending temporal-scope figure. They are referenced by the Phase 25G publication manifest rather than duplicated. Tables in this directory distinguish measured validation evidence from `NOT_EXECUTED` assessment fields.

Rebuild:

```powershell
.venv\Scripts\python.exe scripts\prepare_phase25g.py
.venv\Scripts\python.exe scripts\build_phase25g_publication.py
.venv\Scripts\python.exe scripts\validate_phase25g.py
```

Do not run the Phase 25F assessment command unless an owner authorization exists *and* the blocking Phase 25G findings have been resolved through a separately versioned protocol and freeze receipt.
