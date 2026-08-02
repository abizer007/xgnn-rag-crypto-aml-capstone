# CETRA-AML Agent Contract

## Project purpose

Build a temporally robust, uncertainty-aware cryptocurrency AML research system
whose graph predictions can be explained, calibrated, connected to versioned AML
evidence, and evaluated reproducibly. Phase 1 defines contracts only.

## Source hierarchy

1. `docs/canonical_200_point_plan.md` is the immutable 200-task backlog.
2. Original PDFs in `research_sources/papers/` are primary academic evidence.
3. `research_sources/references_sheet.pdf` is secondary synthesis.
4. `research_sources/capstone_scope.pdf` is approved project framing.
5. `research_sources/research_context.docx` is research-planning context.

Never silently reconcile conflicting sources. Record conflicts in
`research_registry/source_audit.yaml`; use `UNKNOWN`, `UNAVAILABLE`, or
`PENDING_VERIFICATION` when evidence is absent.

## Coding conventions

- Python 3.11, src layout, type annotations, small cohesive modules.
- Ruff formatting/linting and strict mypy must pass.
- Public contracts require docstrings; production implementations belong in later phases.
- Structured records must validate against versioned JSON schemas.
- Use structured logging and deterministic seed utilities.
- Default tests must remain CPU-compatible and offline.

## Testing requirements

Add or update tests whenever a contract, registry, schema, generator, or validator
changes. Run format-check, lint, typecheck, the full test suite, all three registry
validators, and the CPU smoke test before declaring a phase complete.

## Non-negotiable research rules

- No fabricated datasets, metadata, experimental results, citations, or implementation claims.
- Unknown labels must never be mapped to benign automatically.
- Test or validation statistics must never influence training preprocessing.
- Fit normalization, imputation, feature selection, and semantic KNN views on allowed training data only.
- Generate synthetic samples only after splitting and only from permitted training anchors.
- Strict temporal pretraining cannot access future nodes, edges, features, or statistics.
- Split indices are immutable, versioned, and checksum-tracked.
- Accuracy cannot be the primary model-selection metric.

## Artifacts and experiments

Every run must validate against the experiment-result schema and record commit,
configuration checksum, dataset and split identifiers, seed, environment, hardware,
metrics, elapsed time, resource peaks, artifact paths, and failure state. A planning
task cannot be `complete` without artifact evidence. Do not commit raw/proprietary
data, model checkpoints, vector indexes, or other large binaries.

## Documentation updates

When changing a task, dataset, metric, schema, interface, safety rule, or source
interpretation, update the relevant machine-readable registry and generated or
human-readable contract in the same change. Regenerate
`docs/master_execution_plan.md` from the YAML ledger; never edit it manually.

## Completion report format

Report: repository tree; created/changed files; commands actually run; exact results;
P001-P200 coverage; registered datasets; unresolved source issues; next-phase blockers;
known limitations; and clean-clone reproduction commands. Explicitly distinguish
successful checks from checks not run and restate that Phase 1 implements no real
data integration, training, retrieval index, generated report, or dashboard.
