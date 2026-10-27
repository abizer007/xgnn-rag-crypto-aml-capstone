# Final publication release report

Readiness: **TECHNICALLY_COMPILED_AUTHOR_REVIEW_REQUIRED**.
Scientific consistency: **PASS_WITH_MANDATORY_RETROSPECTIVE_QUALIFICATION**.

Title: **Architecture-dependent value of graph message passing in cryptocurrency AML: a topology-controlled temporal study**.

## Delivered artifacts

- Overleaf ZIP: paper/springer_final/CETRA_AML_Springer_Nature_Overleaf.zip
- Evidence archive: paper/springer_final/CETRA_AML_Publication_Evidence.zip
- Exact-ZIP preview: paper/springer_final/CETRA_AML_Research_Paper.pdf
- Complete single-file source: paper/springer_final/source/sn-article.tex
- Separate audit and reproducibility material: audits/, scripts/, schemas/, tables/, tests/ and REPRODUCE.md.

The article has 26 pages, 8 figures (seven main, one appendix), 6 tables and 26 individually verified, cited references. The lexical abstract count is 191; main prose count is 6325. Counting excludes numerical tokens, tables, figure/caption environments, math and references, and includes headings. The main scientific body with captions and table text is longer; no prose was added merely to meet a numerical target.

## Scientific results featured

HGB has the highest observed pooled assessment AP 0.536940. Real-edge GCN reaches 0.372351, trails literal no-edge GCN by 0.130358 matched mean AP, but exceeds the registered shuffle by 0.213953. GraphSAGE real-minus-no-edge changes from -0.074166 development AP to +0.014068 assessment AP, positive in all five assessment seeds. Its advantage is modest, remains below MLP pooled, and does not improve every review budget. Temporal rankings are reported with support and prevalence. Explanation sensitivity has positive deletion advantage in only 2 of 20 selected validation cases. All results concern the original Elliptic transaction-node task.

Registered inventory: 31 assessment runs, six five-seed neural families and one deterministic HGB; 8,841 labeled rows, 408 illicit positives. Independent same-checkpoint reconciliation recomputed 62 development/assessment vectors within 1e-12 without inference. The claim ledger covers 77 number-bearing manuscript lines with 80 checksum-bound source records. Automated scalar checks supplement, rather than replace, the independent meaning/sign/denominator and operator review.

The corrected GCN development generation is used throughout new matched comparisons. Historical manuscript, reports, checkpoint and assessment bytes remain intact. Earlier all-family raw-access language is narrowed to demonstrated computational tensor scope, with stronger raw-decoding guarantees reserved for corrected GCN. Source conflicts are registered explicitly.

## Build and package results

Official supplied Springer Nature Version 3.1 (December 2024), unchanged sn-jnl.cls and sn-mathphys-num.bst. Source build and exact fresh-extraction build each completed pdfLaTeX/BibTeX/pdfLaTeX/pdfLaTeX with exit 0. Final build: zero fatal errors, unresolved citations/references, overfull boxes or duplicate anchors. CRC, 13 member allowlist, relative assets and exact source-member identity pass. All 23 font identities are embedded. All 26 pages were rendered; full contact sheet and enlarged scientific/figure/table/reference pages were inspected, with final convergence page 18 rechecked after its minor caption correction.

Nonfatal class diagnostics: 52 underfull notices, 4 warning lines (disabled unused EPS shell conversion and three bookmark-level jumps). See latex_build_verification.md and raw logs. No live Overleaf import was performed.

ZIP SHA-256: `ac1fa5cb31453089ee104aa55b8d25af4b702591949767fc190d41ad16ca540d`.
PDF SHA-256: `4adfa91204f5999525ce58458e61e3d6f83b6ad31b893961900f8b7997ea85ea`.
Source SHA-256: `46eb43ac95eb7649c68837a8c0781d416bd16446f42aecd3f0a7ca0c956fc6a1`.

## Commands actually run and exact verification results

| Command actually run | Exit | Exact result / final output |
|---|---:|---|
| `.venv/Scripts/python.exe -m ruff format --check .` | 0 | 785 files already formatted |
| `.venv/Scripts/python.exe -m ruff check .` | 0 | All checks passed! |
| `.venv/Scripts/python.exe -m mypy src` | 0 | Success: no issues found in 200 source files |
| `.venv/Scripts/python.exe scripts/validate_dataset_registry.py` | 0 | Dataset registry valid: all 11 sources, access/licence states, dedicated adapters and cards are explicit; no acquisition is claimed. |
| `.venv/Scripts/python.exe scripts/validate_dataset_cards.py` | 0 | Dataset cards valid: 11/11 contain provenance, lifecycle, semantics, leakage, validation, checksums and responsible-use fields. |
| `.venv/Scripts/python.exe scripts/validate_evidence_matrix.py` | 0 | Evidence matrix valid: P1-P26 and S1 present; third-party PDF exclusion policy verified; local source and duplicate hashes verified where files are lawfully present. |
| `.venv/Scripts/python.exe scripts/validate_master_plan.py` | 0 | Master plan valid: P001-P200 exactly once; 24 phases; references and artifacts resolve. |
| `.venv/Scripts/python.exe scripts/render_master_plan.py --check` | 0 | Generated master documentation matches the YAML ledger. |
| `.venv/Scripts/python.exe -m pytest tests/test_smoke_graph.py -q` | 0 | 3 passed in 0.20s |
| `.venv/Scripts/python.exe scripts/verify_phase25h_post_assessment.py --no-write` | 0 | PASS; 31 completed runs; zero unverified; no inference rerun |
| `.venv/Scripts/python.exe -m pytest -q tests paper/springer_final/tests` | 0 | 810 passed, 5 skipped, 3 warnings in 129.02s (0:02:09) |

Post-review publication regression suite: `15 passed in 14.68s`; final Ruff format/lint both exit 0; git diff --check exit 0 (pre-existing Windows line-ending notices remain). All 11 repository gates passed. Full suite had 810 passed, 5 skipped, 3 warnings in 129.02s. Five skips: two historical pre-commit receipt checks and three dashboard checks requiring absent Plotly. Three warnings are existing PyTorch nested-tensor messages. The final focused suite additionally validates the new record-schema test and the last caption/package revision.

Earlier nonfinal outcomes are retained, not counted as passes: initial bibliography URL compilation failed until fixed; initial claim check failed on unexpanded absolute contrast magnitudes and temporal percentage calculations until those explicit computations were added; one first table-generation lookup used the wrong nested budget key and was corrected. A plotting installation briefly upgraded NumPy; restoration and final stable-runtime checks are recorded in figure_runtime.md. No research result was altered. An unavailable pdffonts command was replaced by recursive pypdf resource inspection. No actual Overleaf, Python 3.11, institutional similarity or human-approval check is claimed.

## Focused repository tree and changed files

```text
D:/Capstone/
  paper/springer_final/
    CETRA_AML_Springer_Nature_Overleaf.zip
    CETRA_AML_Research_Paper.pdf
    CETRA_AML_Springer_Nature_Overleaf.zip.sha256
    source/                     single main TeX, official class/BST, bib,8PDF figures
    audits/                     reconciliation,claims,bibliography,3reviews,build logs,renders
    scripts/                    reconciliation,bibliography,figures,tables,audits,release,gates
    schemas/                    versioned output contracts
    tables/                     derived public numeric source tables
    tests/test_figures.py
    AUTHOR_REVIEW_REQUIRED.md
    REPRODUCE.md
    FINAL_PUBLICATION_RELEASE_REPORT.md
  publication_registry/springer_final.json
  research_registry/source_audit.yaml             appended explicit source conflicts
  tests/test_springer_reconciliation.py           new
  tests/test_springer_references.py               new
  tests/test_springer_publication.py              new
  tests/test_registries_and_hygiene.py            exact-hash CSV allowlist extension
  artifacts/publication_runtime/                 ignored local tools/dependencies/extractions
```

Created all publication files under the new springer_final directory and the publication registry/test files above. Updated the existing source audit by append-only observations and the existing hygiene test by individually hashing registered public CSVs. Existing manuscript/archive and frozen scientific inputs were preserved. Pre-existing unrelated working-tree changes were not reverted, committed or published.

## P001-P200 coverage and registered datasets

The canonical 200 tasks and generated master plan are unchanged. Validation confirms P001-P200 exactly once across 24 phases. Exact current status values: `{'complete': 117, 'PARTIAL': 4, 'planned': 21, 'partial': 58}`. This publication does not promote partial/planned work to complete.

Registered datasets remain11: elliptic, elliptic_plus_plus, amlsim, ibm_aml_synthetic, elliptic2, ethereum_fraud, amlworld, ieee_cis, paysim, yelpchi, amazon_fraud_graph. No new acquisition or data redistribution occurred; only Elliptic transaction ranking enters this paper's main benchmark.

## Unresolved source issues, blockers and limitations

Original registry PDFs under research_sources/papers are UNAVAILABLE locally; linked primary publisher/proceedings/arXiv sources were inspected for the retained bibliography. Lin2026 has unresolved stratified/chronological protocol wording; no scores are pooled. Dwivedi's PDF masthead conflicts with final publisher catalog metadata; the final catalog identity is cited and the discrepancy recorded. Registry licensing/access uncertainties remain unchanged.

Historical exposure, one graph/interval, five optimization seeds, imperfect shuffle, unequal architecture capacity/search, anonymous features, unstable low-support time steps and limited explanation fidelity remain scientific limits. No causality, validated calibration, operational AML deployment, complete RAG investigator system or cross-dataset superiority is claimed. Wider RARE/retrieval/generated-report human-evaluation gaps remain outside this paper.

Remaining human requirements: author identities/order/contact/affiliations/contributions; funding/interests/ethics/acknowledgements; data/code terms and actual release snapshot; AI disclosure approval; scientific/supervisor approval; venue selection/adaptation; any authorized institutional similarity screen. Similarity status is **SIMILARITY_PERCENTAGE_NOT_INDEPENDENTLY_MEASURED**. Actual Overleaf import is NOT_RUN. These prevent submission-ready status despite technical compilation.

## Clean-clone reproduction

See REPRODUCE.md for exact commands and evidence prerequisites. A clean ZIP typesets using pdfLaTeX, BibTeX and two further pdfLaTeX passes without any research data. A clean Git clone needs lawfully restored matching frozen evidence for metric recomputation; absent artifacts remain UNAVAILABLE. The actual local compiler and Python 3.12.14 environment are recorded separately from proposed Python 3.11 clean-clone instructions.

Historical Phase 1 remains contracts only: **Phase 1 implements no real data integration, training, retrieval index, generated report or dashboard**. This publication verifies and presents existing later-phase results; it starts no new training, inference, retrieval, generated-investigation-report or dashboard experiment.

