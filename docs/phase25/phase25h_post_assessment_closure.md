# Phase 25H post-assessment verification and publication closure

## Outcome

The committed Phase 25H assessment independently verifies from preserved predictions without loading checkpoints or rerunning inference. All 31 run identities, prediction archives, records, completion receipts, frozen thresholds, aggregate outputs, schema bindings, and scientific calculations pass. No calculation is `UNVERIFIED`.

Publication decision: `READY_WITH_MANDATORY_RETROSPECTIVE_QUALIFICATION`.

Permanent classification: `FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE`.

The historical `scripts/validate_phase25h.py` remains byte-preserved as a non-assessment validator. Its rejection of a present owner-authorization receipt is expected after lifecycle transition and is not used as a post-assessment gate.

## Focused repository tree

```text
D:\Capstone
├── artifacts/phase25h/assessment/                 # frozen evidence; unchanged
│   ├── final/                                     # manifest, summary, temporal, paired
│   └── runs/                                      # 31 committed prediction packages
├── docs/phase25/
│   ├── phase25h_post_assessment_verification.md
│   └── phase25h_post_assessment_closure.md
├── evaluation_registry/phase25h_post_assessment/
│   ├── verification.json
│   ├── publication_manifest.json
│   └── manuscript_review.json
├── paper/
│   ├── manuscript.md
│   └── archive/manuscript_pre_phase25h_assessment.md
├── publication/phase25h/
│   ├── figures/                                   # three source-bound SVGs
│   ├── tables/                                    # family, seed, temporal, budget, paired
│   ├── scientific_results.md
│   ├── temporal_analysis.md
│   ├── paired_topology_analysis.md
│   ├── publication_readiness.md
│   └── independent_scientific_review.md
├── scripts/
│   ├── verify_phase25h_post_assessment.py
│   ├── build_phase25h_post_assessment_publication.py
│   └── review_phase25h_manuscript.py
├── src/cetra_aml/evaluation/phase25h_post_assessment.py
├── src/cetra_aml/schemas/phase25h_*post_assessment*.schema.json
└── tests/test_phase25h_post_assessment.py
```

## Created and changed files

Created:

- `src/cetra_aml/evaluation/phase25h_post_assessment.py`
- `src/cetra_aml/schemas/phase25h_post_assessment_verification.schema.json`
- `src/cetra_aml/schemas/phase25h_post_assessment_publication.schema.json`
- `src/cetra_aml/schemas/phase25h_manuscript_review.schema.json`
- `scripts/verify_phase25h_post_assessment.py`
- `scripts/build_phase25h_post_assessment_publication.py`
- `scripts/review_phase25h_manuscript.py`
- `tests/test_phase25h_post_assessment.py`
- `evaluation_registry/phase25h_post_assessment/verification.json`
- `evaluation_registry/phase25h_post_assessment/publication_manifest.json`
- `evaluation_registry/phase25h_post_assessment/manuscript_review.json`
- `docs/phase25/phase25h_post_assessment_verification.md`
- this closure report
- `paper/archive/manuscript_pre_phase25h_assessment.md`
- all files under `publication/phase25h/`

Changed:

- `paper/manuscript.md`
- `tests/test_phase25h.py`
- `tests/test_phase25e.py`
- `tests/test_phase25e_publication.py`
- `tests/test_phase25f.py`
- `tests/test_phase25g.py`
- `tests/test_registries_and_hygiene.py`

The Phase 25E, 25F, 25G, and 25H historical validators were restored/preserved. Their tests now treat old live-manuscript lifecycle assertions as historical and verify the archived pre-assessment manuscript instead of inserting false pending-status text into the current paper.

## Verified numerical findings

- HGB pooled assessment AP: `0.5369395943644613`.
- Feature MLP: `0.5128577602474995`.
- GCN no edge: `0.5027087558630886`.
- GCN real edge: `0.3723512006842767`.
- GCN shuffled edge: `0.15839866674961206`.
- GraphSAGE no edge: `0.4899395047320018`.
- GraphSAGE real edge: `0.5040073546816310`.
- GCN real minus no edge: `-0.13035755517881195`, negative in 5/5 seeds.
- GCN real minus shuffled: `+0.21395253393466462`, positive in 5/5 seeds.
- GraphSAGE real minus no edge: `+0.01406784994962922`, positive in 5/5 seeds and direction-reversed from development.
- GraphSAGE real minus feature MLP: `-0.008850405565868413`, negative in 5/5 seeds.
- Assessment population: 8,841 rows, 408 positives, 4.614863% prevalence.
- Native steps 42–49 all align to the immutable split; per-step positives are 239, 24, 24, 5, 2, 22, 36, and 56.

## Commands actually run and exact final outcomes

| Command | Final outcome |
|---|---|
| `.venv\Scripts\python.exe scripts\verify_phase25h_post_assessment.py` | PASS; 31 completed runs; 0 unverified; no inference rerun. |
| `.venv\Scripts\python.exe scripts\build_phase25h_post_assessment_publication.py` | PASS; 14 checksum-bound outputs; no inference rerun. |
| `.venv\Scripts\python.exe scripts\review_phase25h_manuscript.py` | PASS; `READY_WITH_MANDATORY_RETROSPECTIVE_QUALIFICATION`. |
| `.venv\Scripts\python.exe -m pytest -q tests/test_phase25h_post_assessment.py` | 4 passed. |
| Focused Phase 25E–25G lifecycle and hygiene tests | 16 passed. |
| `.venv\Scripts\python.exe -m ruff format --check .` | 763 files already formatted. |
| `.venv\Scripts\python.exe -m ruff check .` | All checks passed. |
| `.venv\Scripts\python.exe -m mypy src` | Success: no issues found in 200 source files. |
| `.venv\Scripts\python.exe scripts\validate_dataset_registry.py` | PASS; all 11 sources explicit; no acquisition claimed. |
| `.venv\Scripts\python.exe scripts\validate_dataset_cards.py` | PASS; 11/11 cards valid. |
| `.venv\Scripts\python.exe scripts\validate_evidence_matrix.py` | PASS; P1–P26 and S1 present; source/hash policy verified. |
| `.venv\Scripts\python.exe scripts\validate_master_plan.py` | PASS; P001–P200 exactly once across 24 phases. |
| `.venv\Scripts\python.exe scripts\render_master_plan.py --check` | PASS; generated master documentation matches the YAML ledger. |
| `.venv\Scripts\python.exe -m pytest tests\test_smoke_graph.py -q` | 3 passed in 0.68 s. |
| `.venv\Scripts\python.exe -m pytest -q` | 796 passed, 5 skipped, 3 warnings in 99.48 s. |
| `git diff --check` | Exit 0; no whitespace errors; line-ending warnings only on pre-existing/edited Windows files. |

Non-final attempts are disclosed:

- `.venv\Scripts\pytest.exe -q` stopped at collection because the Windows launcher omitted the repository root and three tests could not import `scripts`; canonical `python -m pytest` was used thereafter.
- A final direct `ruff` attempt and a system-Python 3.13 attempt stopped before useful work because that shell did not expose the project tooling or package import path. The same gates were immediately rerun with the explicit project interpreter, `.venv\Scripts\python.exe`, and passed.
- The first canonical full-suite run produced 791 passed, 5 failed, 5 skipped. Four failures were obsolete live-manuscript lifecycle assertions; one was the hygiene allow-list lacking the new checksum-bound publication CSVs. Historical validators were restored and lifecycle tests/hygiene contracts were corrected. The final full suite passed as reported above.
- The first strict-mypy run found one `float | None` narrowing error in the new verifier; an explicit undefined-value guard fixed it, and the final strict run passed.

## P001–P200 coverage

No canonical backlog task or YAML ledger entry changed. `validate_master_plan.py` confirms P001–P200 exactly once across 24 phases, and `render_master_plan.py --check` confirms `docs/master_execution_plan.md` remains generated and current.

## Registered datasets

The dataset registry remains at 11 sources: Elliptic, Elliptic++, AMLSim, IBM AML synthetic, Elliptic2, Ethereum fraud, AMLworld, IEEE-CIS, PaySim, YelpChi, and Amazon Fraud Graph. No source was newly acquired, redistributed, or fabricated.

## Unresolved source issues

- Existing registry license/access states marked `PENDING_VERIFICATION`, `UNAVAILABLE`, or other non-final states remain unchanged.
- Historical test exposure is permanent.
- The assessment covers one graph and one contiguous retrospective interval.
- The frozen shuffled-GCN control can include artificial self-edges.

## Next-publication blockers and limitations

There is no internal verification blocker to the focused technical-paper package. External submission still requires venue adaptation, ordinary author/supervisor approval, and retention of the mandatory retrospective qualification. Stronger scientific claims require independent graphs, prospectively untouched periods, and more than five initialization seeds. Step-level claims with two or five positives remain especially weak. No causal, operational-deployment, or universal-GNN claim is supported.

## Clean-clone reproduction

The post-assessment verifier requires the preserved authorized assessment bundle. Raw/proprietary data, large checkpoints, and other excluded binaries must not be committed merely to make a clean clone self-contained. After restoring the lawfully held checksum-matching frozen inputs and `artifacts/phase25h/assessment/` package:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev,ml,graph]"
.\.venv\Scripts\python.exe scripts\verify_phase25h_post_assessment.py
.\.venv\Scripts\python.exe scripts\build_phase25h_post_assessment_publication.py
.\.venv\Scripts\python.exe scripts\review_phase25h_manuscript.py
.\.venv\Scripts\python.exe -m pytest -q tests\test_phase25h_post_assessment.py
```

Without the preserved authorized assessment artifact bundle, the correct clean-clone result is `UNAVAILABLE`, not invented metrics or a synthetic substitute.

## Historical Phase 1 statement

This Phase 25H closure does not alter the historical Phase 1 contract: Phase 1 implements no real data integration, training, retrieval index, generated report, or dashboard. This closure verifies previously committed later-phase assessment evidence; it launches no new training, retrieval, report generation, or dashboard work.
