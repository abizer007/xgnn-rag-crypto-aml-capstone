# Scientific consistency audit

Outcome: PASS_WITH_MANDATORY_RETROSPECTIVE_QUALIFICATION.

The same-checkpoint reconciliation independently recomputed 62 preserved AP vectors
for 31 exact checkpoint identities, with tolerance 1e-12. Source/checkpoint hashes,
feature and split identities, seed populations, generations and signed period deltas
are recorded in reconciliation.json and its versioned schema. No model inference,
training, threshold selection or checkpoint replacement occurred.

## Corrections made in the new publication

- GCN development AP uses corrected Phase25H values: no-edge 0.908586, real 0.695887,
  shuffled 0.564978. Historical Phase25B figures remain preserved in earlier records.
- The corrected smallest AP decline is 0.323535, not the old assertion of at least
  0.331 for every family. Every primary table is generated from the reconciliation.
- All seven assessment family means and four paired comparisons match preserved
  predictions. GraphSAGE's mean +0.014068 assessment contrast is positive in five
  seeds and reverses the development -0.074166 contrast.
- HGB remains the single deterministic fit with no fabricated SD. Neural summaries
  are means of per-seed pooled AP, not score ensembles or mean per-step AP.
- The training/validation/assessment counts and prevalence denominators are explicit;
  temporal results retain actual positive support, including two/five-positive steps.
- The HGB P@100=1.0 is paired with R@100=0.2451. The GraphSAGE AP benefit does not
  imply a budget improvement: its P@500=0.3852 is below no-edge 0.3900.
- Exact directed GCN normalization, appended self-loop multiplicity, GraphSAGE root
  transform and literal no-edge semantics follow source code, not generic equations.
- Raw-decoding access is distinguished from computational tensor scope. Earlier
  materialization histories are not retroactively described as corrected GCN fits.
- The 20-case explanation diagnostic is secondary validation sensitivity evidence,
  concentrated in two cases, not a causal or assessment-wide explanation result.

The numerical claim ledger covers each nonstructural number-bearing manuscript line
and records displayed-value checks, source hashes, computation and limitations.
Decimal matching is an automated guard against transcription/rounding errors, not
semantic entailment by itself. The separate independent scientific review inspected
meanings, signs, denominators, paired populations and table rows against source code
and records. Source interpretation conflicts were appended to the existing
research_registry/source_audit.yaml; no historical experiment was rewritten.

## Preserved limitations

Permanent historical test exposure; one graph and interval; five optimization seeds;
non-equivalent architecture capacity/search spaces; imperfect shuffled topology;
anonymous feature semantics; variable prevalence and sparse temporal positives;
limited explanation fidelity; no causal attribution or operational validation.

Publication readiness does not complete the broader capstone. No canonical P001-P200
entry changed, and incomplete RARE, retrieval-adjudication and generated-report
validation cannot be promoted by this manuscript. Historical Phase1 remains contracts
only: it implements no real data integration, training, retrieval index, generated
report or dashboard.
