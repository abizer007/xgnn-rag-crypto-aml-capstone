# Phase 24 — Final Audit and Delivery Report

## 1. Final decision

`FINAL-PATH-1 — AUDITED_SCOPED_FINAL_DELIVERABLES_READY_WITH_UPSTREAM_SCIENCE_INCOMPLETE`.

## 2. Project readiness distinction

The publication artifacts, audits, paper draft, capstone report, presentation, and bounded demo package are ready for review. `FULL_SCIENTIFIC_EVIDENCE_COMPLETE=false` and `FULL_PROJECT_SCIENTIFIC_READY=false` remain explicit.

## 3. Phase23 frozen parent

The Phase 23 parent remains the authority for its publication inventory and failure catalogue: 16 tables, 10 figures, 60 model/configuration/split cards, 11 dataset cards, 1 corpus card, 23 mapped claims, and final failure counts of 75 `SCIENTIFIC_FAILURE`, 19 `ENGINEERING_BLOCKER`, and 8 `SCIENTIFIC_CONTEXT`. Phase 24 did not rewrite those records.

## 4. Phase24 audit protocol

The protocol is frozen in [phase24_audit_protocol.yaml](/D:/Capstone/evaluation_registry/phase24_audit_protocol.yaml). Its fingerprint is `70f1755b9335822cdc862b5e96b64729256241512440cd64925905ae90b55975`, with freeze time `2026-09-23T05:28:30.106881+00:00`.

## 5. P194 leakage audit

P194 is partial because the independent checks found no new critical issue while several model-specific and temporal provenance questions remain unresolved. Split target-unit disjointness, registered temporal ranges, train-only preprocessing records, calibration bindings, and five-seed identities were checked. Historical test exposure remains disclosed.

## 6. P195 grounding/citation audit

P195 is partial. Structural source, page, chunk, anchor, query, result, route, and citation lineage passed. Semantic retrieval quality is blocked by incomplete human qrels and zero real generated reports.

## 7. P196 research-claim audit

P196 is complete. Twenty-three claims were audited; their statuses and artifact bindings are preserved, and the publication surfaces contain no unsupported claim promotion.

## 8. P197 clean-environment reproduction audit

P197 is partial. A fresh no-system-site-packages environment was created and hash parity passed, but offline dependency installation prevented a full clean execution. No network or package download was used.

## 9. Audit-gate decision

The gate is `AUDIT-GATE-2`: no critical integrity finding, with a reproduction limitation. This gate permits scoped delivery while retaining the scientific and environment boundaries.

## 10. Final manuscript scope

The frozen title is “Cryptocurrency AML Evaluation Under Temporal Shift: Feature Baselines, Graph Controls and Evidence Boundaries.” The scope covers dataset-specific feature/graph comparisons, temporal evaluation, and descriptive synthetic component effects, plus provenance and governance interfaces.

## 11. Conference paper

The paper is available as [paper/manuscript.md](/D:/Capstone/paper/manuscript.md) and [paper/manuscript.tex](/D:/Capstone/paper/manuscript.tex), with registry-bound tables, figures, references, and an audited claim ledger. LaTeX compilation was unavailable locally; the Markdown draft is authoritative.

## 12. Capstone report

The complete report is available as [capstone_report/report.md](/D:/Capstone/capstone_report/report.md) and [capstone_report/report.tex](/D:/Capstone/capstone_report/report.tex), with phase coverage, limitations, dataset-rights appendix, asset map, and claim ledger.

## 13. Final presentation

The presentation contains 18 slides with speaker notes, claim mappings, source asset map, and visible blocker language. The reviewable PowerPoint is [presentation/final_presentation.pptx](/D:/Capstone/presentation/final_presentation.pptx).

## 14. Demonstration package

The primary path is the existing local dashboard smoke flow documented in [presentation/demo_runbook.md](/D:/Capstone/presentation/demo_runbook.md). The fallback is the static artifact walkthrough and checklist. The bounded smoke started, answered health, and shut down cleanly without provider calls.

## 15. Post-writing claim audit

Generated Markdown surfaces were checked for allowed claim identifiers, defined references, placeholders, dangerous causality language, and required scientific boundaries. Paper, report, and presentation ledgers point to the same frozen audited claim set.

## 16. Reference audit

The reference audit resolves keys `P1`, `P6`, `P7`, and `P8` to existing local primary PDFs. Missing metadata remains explicit; invented references are `0`.

## 17. Responsible-use consistency

The deliverables retain the responsible-use restrictions: scores are not guilt probabilities, motifs are not criminal proof, abstention is not safety, and the system is not represented as production or regulatory ready.

## 18. Remaining scientific blockers

Incomplete human qrels and absent real reports constrain retrieval and report claims. Cross-chain transfer, inductive evaluation, intrinsic explanations, explanation stability, and several causal or semantic studies remain blocked or inconclusive. Synthetic AMLSim results remain synthetic component observations.

## 19. Final dataset-rights status

Rights are reported from the registry and appendix. Unresolved licences remain unresolved; local availability does not create redistribution permission.

## 20. Reproducibility status

Repository-only validation passes in the available local environments. Complete reproduction still requires private or external inputs and an offline-resolvable dependency set. The clean-environment audit records that limitation.

## 21. P194–P200 statuses

P194 `partial`; P195 `partial`; P196 `complete`; P197 `partial`; P198 `complete`; P199 `complete`; P200 `complete`.

## 22. P001–P200 final ledger

The machine-readable ledger remains authoritative. Only P194–P200 were changed in Phase 24; `docs/master_execution_plan.md` was regenerated from it. Exact status counts are `complete=117`, `partial=58`, uppercase `PARTIAL=4`, `planned=21`, total `200`.

## 23. Final claims

The surviving story is conditional: feature baselines and graph controls differ by dataset and temporal setting, while provenance and evidence boundaries determine what can be claimed. The deliverables do not generalize beyond their registered evidence.

## 24. Final limitations

Limitations include historical test exposure, mixed CPU/CUDA execution, CuBLAS nondeterminism, incomplete qrels, zero real reports, unknown feature semantics, blocked cross-chain science, synthetic-only AMLSim component effects, unresolved rights, and the clean-environment dependency limitation.

## 25. Repository/worktree status

The repository remains intentionally dirty with unstaged and uncommitted Phase 21–24 work. The base reference is `e56f40a`; it is not the final project state. No reset, clean, checkout, add, commit, or push was performed.
