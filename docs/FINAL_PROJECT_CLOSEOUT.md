# Final project closeout

## 1. Closeout decision

CLOSEOUT-PATH-2 — RELEASE_PACKAGE_READY_WITH_FILE_REVIEW_REQUIRED.
The requested `publication_registry/phase24_final_claim_surface.json` is UNAVAILABLE.
No substitute historical receipt was fabricated. Existing Phase24 projection,
claim, reference and readiness checks all pass. Missing-file review is required
before accepting this as CLOSEOUT-PATH-1. The duplicate deck is retained/excluded.
This closeout is not a numbered phase and changes no audited outcome.

## 2. Master-plan state

P001–P200 exactly once: **117 complete, 58 partial, 4 PARTIAL, 21 planned**.
No new P-numbers; no status changes. The YAML and generated master plan retain
pre-closeout SHA256 values. Phase 1 implements no real data integration, training,
retrieval index, generated report, or dashboard.

## 3. Git state

Branch `main`; HEAD `e56f40a2414adb81b3ac124dd12de62047089142`.
Remote: https://github.com/abizer007/xgnn-rag-crypto-aml-capstone.git.
Initial: 668 dirty files = 16 modified + 652 untracked + 0 deleted.
Final: 752 dirty = 16 modified + 736 untracked + 0 deleted.
Index is empty. The base e56f40a alone omits the Phase21–24 reviewed overlay.
The local Git configuration has core.autocrlf=true and core.eol=lf. Recommended
staging/clone commands disable automatic newline conversion for this hash-bound
release. Read-only hash-object checks found 44 files altered by default Git
filters and zero with the recommended override. No Git objects were written.
Historical worktree inventories describe this checkout; after a future
commit, their two pre-commit snapshot tests explicitly skip until a new audit.
Payload checksum/link/privacy tests continue to run. The optional ZIP is verified
when present and is not required in a clone.
Git warned that the user-global ignore file could not be read in this sandbox;
repository ignore probes passed and every observed dirty file was classified.

## 4. Canonical deliverables

- [Paper](../paper/manuscript.md) and [LaTeX](../paper/manuscript.tex)
- [Capstone report](../capstone_report/report.md)
- [PowerPoint](../presentation/final_presentation.pptx)
- [Speaker notes](../presentation/speaker_notes.md)
- [Demo runbook](../presentation/demo_runbook.md)
- [Phase24 report](phase_24_report.md) and [verification](phase_24_verification.md)

All 1771 pre-closeout tracked/nonignored project files retain their exact hashes.
The PowerPoint matches all 18 titles/body records (16 core, 2 appendix); notes and
assets resolve. Original Markdown/LaTeX and scientific metrics were not edited.
Native PowerPoint rendering and LaTeX compilation were not rerun or claimed.

## 5. Phase24 validation

All seven requested modes pass; `AUDIT-GATE-2` remains unchanged. Phase23 check and
real-local mode each exit 1 with exactly the seven documented out-of-scope ledger
edits P194–P200. This version has no progression-aware Phase23 CLI option; the
supported current gate is Phase24. No historical guard was rewritten.

## 6. Release package

[Bundle](../release/CETRA-AML-FINAL/README.md): 63 files,
780478 bytes. [ZIP](../release/CETRA-AML-FINAL.zip):
393408 bytes, CRC and entry/byte parity verified.
Manifest SHA256: `82df61b5a600465210c2f3c9ca7b1d4f95f4d8851d4acf3b80ce966ad0c3b91c`.
ZIP SHA256: `95085e1c6ad1934d6077bcff50f38be1b466883f5c92893456fd2e6ad6458dc7`.

Manifest covers payload files except itself and checksum list. SHA256SUMS covers
payload plus manifest, excluding only itself. ZIP entries have fixed timestamps
and stable ordering. Publication tables and figures are existing selected outputs.
Provenance source pointers still identify full-repository evidence, not bundled
raw inputs. The ZIP is excluded from Git as a reproducible distribution duplicate.

## 7. Privacy scan

Restricted datasets 0; partial human annotations 0; private checkpoints 0;
secret-pattern findings 0; unexpected large binaries 0. All archive entries,
text, PPTX XML/relationships and allowed binary types were checked. No private
case/wallet identifiers were detected. Pattern scanning is bounded and cannot
prove absence of arbitrary encoded secrets. No private data was copied.

## 8. Absolute-path portability

Release-facing text and PPTX XML contain zero machine-specific absolute paths.
Only paths/links in release copies were normalized, recorded in MANIFEST.json.
Historical verification receipts remain unchanged in the repository and are
summarized for the bundle. All bundle Markdown links resolve.

## 9. Dataset rights and source issues

11 datasets: elliptic, elliptic_plus_plus, amlsim, ibm_aml_synthetic, elliptic2,
ethereum_fraud, amlworld, ieee_cis, paysim, yelpchi, amazon_fraud_graph.
One explicit data licence (IBM AML CDLA-Sharing-1.0), one competition acceptance
state (IEEE-CIS), nine pending data-rights verifications. No rights upgrades.
Reference keys P1/P6/P7/P8 retain their audit metadata and verified local PDF/Git
object hashes. No web access or new DOI metadata. Remaining source interpretations
and metadata gaps stay in `research_registry/source_audit.yaml`, unchanged.

## 10. Reproduction boundary

P197 stays CLEAN_REPRODUCTION_BLOCKED_OFFLINE_DEPENDENCY: fresh Python 3.12,
no system-site packages, no network, failed offline dependency availability.
Python 3.11 is the contract but unverified in that clean audit. Copy hash parity
is not regenerated-output parity. Lawful private inputs remain necessary.
A clean-clone reproduction was NOT rerun or claimed successful.

After the user commits the explicit reviewed manifest, the conditional sequence is:

```powershell
git -c core.autocrlf=false clone https://github.com/abizer007/xgnn-rag-crypto-aml-capstone.git CETRA-AML
Set-Location CETRA-AML
git switch --detach <USER_CREATED_FINAL_COMMIT>
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install --no-index --find-links <LAWFUL_OFFLINE_WHEELHOUSE> -e ".[dev]"
.venv\Scripts\python.exe scripts/validate_master_plan.py
.venv\Scripts\python.exe scripts/render_master_plan.py --check
.venv\Scripts\python.exe scripts/validate_dataset_registry.py
.venv\Scripts\python.exe scripts/validate_evidence_matrix.py
.venv\Scripts\python.exe scripts/validate_phase24.py --require-final-delivery-ready
# Restore lawfully acquired private inputs and recorded dependencies before this check:
.venv\Scripts\python.exe scripts/validate_phase24.py --real-local
```

Placeholders require actual future commit/dependency/input provisioning. These
commands were NOT executed. Complete environment requirements remain in the
original reproducibility records. This bundle itself is not an executable clone.

## 11. Duplicate PowerPoint

Canonical: `presentation/final_presentation.pptx`.
Candidate: `presentation/final_presentation.revision.pptx`.
Both 159560 bytes and 18 slides; SHA256 for both:
`1f35f98d3cea445af3a9e38d7920506c419330b3dec68e2cff301ae66886f7e8`.
DUPLICATE_CANDIDATE_SAFE_TO_REMOVE after explicit user authorization. No deletion.
Exact mtimes are recorded in `release_registry/duplicate_powerpoint.json`.

## 12. Commit manifest

750 ready files; 2 explicitly excluded dirty files;
428 ignored/internal exclusion scopes; 0 unclassified/unknown files.
One missing requested audit-record issue remains for review. This issue is not an
unclassified on-disk file. Exclusions cover environments, raw/prepared private
inputs, predictions, checkpoints, partial annotations, caches and temporary work.
`.gitignore` was verified with positive and metadata-retention probes and unchanged.

## 13. Staging readiness

READY_TO_STAGE for the explicit manifest, after the user reviews the missing-file
issue. Dirty files partition exactly into commit manifest and explicit exclusions.
Never use `git add .` for this snapshot. No staging command was executed.

## 14. Suggested commit commands — not executed

```powershell
Set-Location D:\Capstone
git -c core.autocrlf=false add --pathspec-from-file=release_registry/final_commit_manifest.txt
git diff --cached --stat
git diff --cached --check
git commit --file=release_registry/final_commit_message.txt
```

The message is “Finalize CETRA-AML audited capstone delivery”; its body records
known blockers and the reproducibility limitation. These commands are a handoff,
not permission to stage or commit automatically.

## 15. Suggested tag — not executed

```powershell
git tag -a capstone-final-2026 -m "Audited capstone delivery; full science incomplete"
```

## 16. Final project readiness

Capstone delivery, paper draft, report, presentation, bounded demo and publication
artifacts remain ready. FULL_SCIENTIFIC_EVIDENCE_COMPLETE=false and
FULL_PROJECT_SCIENTIFIC_READY=false. Release package ready with file review.
No production, regulatory, validated RAG or validated real-report claim is made.

## 17. Future research

See [future research](FUTURE_RESEARCH.md). Human qrels, real generation/assessment,
valid cross-dataset/cross-chain mappings, inductive evaluation, intrinsic
explanation, P172/P176/P177/P178, P180–P184 and rights verification remain open.
Continuation needs separately versioned protocols and must preserve v1 artifacts.

## 18. Validation and tests

Historical authoritative suite: **704 passed, 3 skipped, 4 warnings**, 198.71 s.
Historical CPU smoke: 3 passed. Neither was rerun: no scientific/core code changed.
Closeout targeted tests: **18 passed** (packaging plus existing repository hygiene).
Only a new offline release test module was added; targeted checks are recorded in
`release_registry/targeted_checks.json`. Full prior suite is not represented as a
new closeout run. All scientific operation counters are zero.

| Command actually run | Exit | Result |
| --- | ---: | --- |
| `.venv/Scripts/python.exe scripts/run_phase23.py --check` | 1 | EXPECTED PROGRESSION GUARD: P194–P200 |
| `.venv/Scripts/python.exe scripts/validate_phase23.py --real-local` | 1 | EXPECTED PROGRESSION GUARD: P194–P200 |
| `.venv/Scripts/python.exe scripts/validate_phase24.py` | 0 | PASS |
| `.venv/Scripts/python.exe scripts/validate_phase24.py --real-local` | 0 | PASS |
| `.venv/Scripts/python.exe scripts/validate_phase24.py --require-audit-ready` | 0 | PASS |
| `.venv/Scripts/python.exe scripts/validate_phase24.py --require-paper-ready` | 0 | PASS |
| `.venv/Scripts/python.exe scripts/validate_phase24.py --require-capstone-ready` | 0 | PASS |
| `.venv/Scripts/python.exe scripts/validate_phase24.py --require-presentation-ready` | 0 | PASS |
| `.venv/Scripts/python.exe scripts/validate_phase24.py --require-final-delivery-ready` | 0 | PASS |
| `.venv/Scripts/python.exe -m ruff format --check src tests scripts` | 0 | PASS |
| `.venv/Scripts/python.exe -m ruff check src tests scripts` | 0 | PASS |
| `.venv/Scripts/python.exe -m mypy src` | 0 | PASS |
| `.venv/Scripts/python.exe scripts/validate_master_plan.py` | 0 | PASS |
| `.venv/Scripts/python.exe scripts/render_master_plan.py --check` | 0 | PASS |
| `.venv/Scripts/python.exe scripts/validate_dataset_registry.py` | 0 | PASS |
| `.venv/Scripts/python.exe scripts/validate_evidence_matrix.py` | 0 | PASS |
| `git diff --check` | 0 | PASS |
| `.venv-dashboard/Scripts/python.exe scripts/run_phase20_dashboard.py --real-local --validate` | 0 | PASS |
| `.venv-dashboard/Scripts/python.exe scripts/run_phase20_dashboard.py --real-local --smoke --port 8524` | 0 | PASS |
| `.venv/Scripts/python.exe -m pytest tests/test_final_release.py tests/test_registries_and_hygiene.py -q` | 0 | PASS |
| `.venv/Scripts/python.exe -m ruff format --check src tests scripts` | 0 | PASS |
| `.venv/Scripts/python.exe -m ruff check src tests scripts` | 0 | PASS |
| `git diff --check` | 0 | PASS |

The bounded real-local dashboard checked 18 packages, passed health, then
terminated and reaped its process. No remote-network attempt was detected.
Package tests check archive parity, hashes, schema, safe paths, privacy patterns,
relative links, immutable originals, ledger boundary and commit partition.

## 19. Repository tree and created files

```text
paper/                       frozen canonical paper + bindings
capstone_report/             frozen report + appendices
presentation/                frozen deck, duplicate retained, notes/demo
publication/                 frozen aggregate tables/figures/cards
publication_registry/        frozen claims/scope/reference metadata
release/CETRA-AML-FINAL/      portable submission bundle
release/CETRA-AML-FINAL.zip   deterministic distribution archive
release_registry/            inventory, receipts, schemas, Git handoff
scripts/, src/, tests/       existing implementation; new packaging tests only
docs/FINAL_PROJECT_CLOSEOUT.md
docs/FUTURE_RESEARCH.md
```

No pre-existing project file was changed during closeout. New files:

- `docs/FINAL_PROJECT_CLOSEOUT.md`
- `docs/FUTURE_RESEARCH.md`
- `release/CETRA-AML-FINAL.zip`
- `release/CETRA-AML-FINAL/FINAL_STATUS.md`
- `release/CETRA-AML-FINAL/MANIFEST.json`
- `release/CETRA-AML-FINAL/README.md`
- `release/CETRA-AML-FINAL/SHA256SUMS.txt`
- `release/CETRA-AML-FINAL/audit_summary/CLAIM_SCOPE.md`
- `release/CETRA-AML-FINAL/audit_summary/PHASE23.md`
- `release/CETRA-AML-FINAL/audit_summary/PHASE24.md`
- `release/CETRA-AML-FINAL/audit_summary/VERIFICATION.md`
- `release/CETRA-AML-FINAL/capstone_report/README.md`
- `release/CETRA-AML-FINAL/capstone_report/appendices/dataset_rights.md`
- `release/CETRA-AML-FINAL/capstone_report/appendices/task_ledger.md`
- `release/CETRA-AML-FINAL/capstone_report/asset_map.yaml`
- `release/CETRA-AML-FINAL/capstone_report/claim_ledger.json`
- `release/CETRA-AML-FINAL/capstone_report/report.md`
- `release/CETRA-AML-FINAL/capstone_report/report.tex`
- `release/CETRA-AML-FINAL/docs/responsible_use.md`
- `release/CETRA-AML-FINAL/paper/README.md`
- `release/CETRA-AML-FINAL/paper/audited_claim_ledger.json`
- `release/CETRA-AML-FINAL/paper/manuscript.md`
- `release/CETRA-AML-FINAL/paper/manuscript.tex`
- `release/CETRA-AML-FINAL/paper/references.bib`
- `release/CETRA-AML-FINAL/paper/table_figure_map.yaml`
- `release/CETRA-AML-FINAL/paper/venue_adaptation_notes.md`
- `release/CETRA-AML-FINAL/presentation/asset_map.yaml`
- `release/CETRA-AML-FINAL/presentation/claim_ledger.json`
- `release/CETRA-AML-FINAL/presentation/demo_checklist.md`
- `release/CETRA-AML-FINAL/presentation/demo_runbook.md`
- `release/CETRA-AML-FINAL/presentation/final_presentation.md`
- `release/CETRA-AML-FINAL/presentation/final_presentation.pptx`
- `release/CETRA-AML-FINAL/presentation/slides.json`
- `release/CETRA-AML-FINAL/presentation/speaker_notes.md`
- `release/CETRA-AML-FINAL/publication/cards/dataset_amazon_fraud_graph.md`
- `release/CETRA-AML-FINAL/publication/cards/dataset_amlsim.md`
- `release/CETRA-AML-FINAL/publication/cards/dataset_amlworld.md`
- `release/CETRA-AML-FINAL/publication/cards/dataset_elliptic.md`
- `release/CETRA-AML-FINAL/publication/cards/dataset_elliptic2.md`
- `release/CETRA-AML-FINAL/publication/cards/dataset_elliptic_plus_plus.md`
- `release/CETRA-AML-FINAL/publication/cards/dataset_ethereum_fraud.md`
- `release/CETRA-AML-FINAL/publication/cards/dataset_ibm_aml_synthetic.md`
- `release/CETRA-AML-FINAL/publication/cards/dataset_ieee_cis.md`
- `release/CETRA-AML-FINAL/publication/cards/dataset_paysim.md`
- `release/CETRA-AML-FINAL/publication/cards/dataset_yelpchi.md`
- `release/CETRA-AML-FINAL/publication/figures/fig_five_seed_elliptic.png`
- `release/CETRA-AML-FINAL/publication/figures/fig_five_seed_elliptic.svg`
- `release/CETRA-AML-FINAL/publication/figures/fig_imbalance.png`
- `release/CETRA-AML-FINAL/publication/figures/fig_imbalance.svg`
- `release/CETRA-AML-FINAL/publication/tables/ablation_matrix.md`
- `release/CETRA-AML-FINAL/publication/tables/ablation_matrix.tex`
- `release/CETRA-AML-FINAL/publication/tables/blocked_studies.md`
- `release/CETRA-AML-FINAL/publication/tables/blocked_studies.tex`
- `release/CETRA-AML-FINAL/publication/tables/component_value.md`
- `release/CETRA-AML-FINAL/publication/tables/component_value.tex`
- `release/CETRA-AML-FINAL/publication/tables/failure_catalogue.md`
- `release/CETRA-AML-FINAL/publication/tables/five_seed.md`
- `release/CETRA-AML-FINAL/publication/tables/five_seed.tex`
- `release/CETRA-AML-FINAL/publication/tables/graph_controls.md`
- `release/CETRA-AML-FINAL/publication/tables/graph_controls.tex`
- `release/CETRA-AML-FINAL/publication/tables/graph_utility.md`
- `release/CETRA-AML-FINAL/publication/tables/graph_utility.tex`
- `release/CETRA-AML-FINAL/publication_registry/phase24_audited_claims.yaml`
- `release/CETRA-AML-FINAL/publication_registry/phase24_manuscript_scope.yaml`
- `release/CETRA-AML-FINAL/publication_registry/phase24_reference_audit.json`
- `release/CETRA-AML-FINAL/reproducibility/README.md`
- `release_registry/artifact_integrity.json`
- `release_registry/commit_privacy_scan.json`
- `release_registry/dataset_rights_summary.json`
- `release_registry/duplicate_powerpoint.json`
- `release_registry/final_closeout.json`
- `release_registry/final_commit_exclusions.txt`
- `release_registry/final_commit_manifest.txt`
- `release_registry/final_commit_message.txt`
- `release_registry/final_worktree_manifest.json`
- `release_registry/frozen_input_hashes.json`
- `release_registry/git_filter_audit.json`
- `release_registry/gitignore_audit.json`
- `release_registry/initial_git_forensics.json`
- `release_registry/release_privacy_scan.json`
- `release_registry/schemas/closeout.schema.json`
- `release_registry/targeted_checks.json`
- `release_registry/validation_results.json`
- `tests/test_final_release.py`

## 20. Worktree boundary

No stage, commit, push, tag, reset, clean, restore, checkout, rebase, amend,
GitHub release, or duplicate deletion. Temporary packaging scripts/receipts stay
under ignored `tmp/closeout/`; they are excluded from the release and commit.
The worktree manifest excludes ignored/private content and uses a documented
null self-hash/size to avoid recursion. Every other included file has its actual
byte size and SHA256. Regenerate the closeout inventories after any later edits;
these receipts describe the pre-commit state and do not predict the future commit.
