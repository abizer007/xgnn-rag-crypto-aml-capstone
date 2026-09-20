# Phase 16 human annotation guidelines

Protocol: `phase16-human-protocol-v1`. Read the frozen protocol and dataset card before
starting. Two distinct humans independently complete EVERY item. Do not split the pool.
Do not use an LLM, search engine, embedding score, reranker, another person's judgments,
or predictive outcome labels to decide relevance. Do not inspect evaluator mappings,
retrieval manifests, or method outputs. The CLI displays the blinded package only.

Judge: **Would this evidence be useful for investigating the AML concern expressed in
the query, including regulation, official guidance, typologies, indicators or red flags?**
Judge the evidence text and its scope, not whether the model is correct or the case is
actually laundering. A source title alone does not establish relevance.

| Input | Meaning |
|---|---|
| 0 | NOT_RELEVANT: does not materially address the request |
| 1 | RELATED_CONTEXT: topical background with weak investigative support |
| 2 | RELEVANT: directly useful authoritative information for the request |
| 3 | HIGHLY_RELEVANT: direct, specific, particularly useful supporting information |
| X | CANNOT_JUDGE: genuine rendering, corruption or missing-context failure |

Use 0–3 for uncertainty about relevance; X is not an uncertainty label. For X, record
what content or context failed. Do not repair text yourself. Grade >=2 is binary relevant;
nDCG gains are 0/1/3/7. These choices were fixed before annotation.

An allegation is not a conviction. Enforcement procedural status and jurisdiction matter.
Historical guidance is not automatically irrelevant, and a recent date does not prove
applicability. Unknown dates remain unknown. PDF pages are physical locations; section
headings are heuristic. Judge usefulness within the stated request and source scope.

Ethereum explanation queries contain only a count of model features and an attribution
caveat: no behavioral feature meanings are established. SHAP is model attribution, not
criminal causality. AMLSim cases are synthetic structural diagnostics. Judge guidance
relevance to the described structure, never the truth of a laundering allegation.

Before canonical work, read `phase16_synthetic_practice.md`. Those invented examples
teach the rubric only and never enter qrels. Do not train on actual pool candidates.

From `D:\Capstone`, a human runs one of:

```powershell
.\.venv\Scripts\python.exe scripts/annotate_phase16.py --annotator ANN_A
.\.venv\Scripts\python.exe scripts/annotate_phase16.py --annotator ANN_B
```

Use separate human sessions. Enter the independent-human attestation and a private,
unique pseudonymous person code. No real name is required. Keep that code consistent.
The tool prints one candidate at a time and accepts 0/1/2/3/X, an optional note, or Q.
Each response is flushed to disk. Q exits safely. Run the same command to resume.
Use `--status` for completed/total/remaining and last saved time.

Outputs stay ignored under `data/knowledge/phase16_annotations/`:
`annotator_a.jsonl`, `annotator_b.jsonl`, their `.session.json` files, and later
`adjudication.jsonl`. Do not edit, copy over, reorder, or synchronize the raw files.
The lock prevents concurrent writers. A stale lock after a crash requires an evaluator
to verify that no writer is running before removing that exact lock. A partial or damaged
JSONL row fails closed and requires a documented repair, preserving the original file.

When both humans finish:

```powershell
.\.venv\Scripts\python.exe scripts/run_phase16_evaluation.py --validate-annotations
.\.venv\Scripts\python.exe scripts/run_phase16_evaluation.py --compute-agreement
.\.venv\Scripts\python.exe scripts/annotate_phase16.py --adjudicate
.\.venv\Scripts\python.exe scripts/run_phase16_evaluation.py --freeze-qrels
.\.venv\Scripts\python.exe scripts/run_phase16_evaluation.py --evaluate
```

All disagreements and every X require a human adjudicator. Agreement freezes first.
The adjudicator sees evidence again without methods or ranks. Final labels are separate;
original judgments remain unchanged. Unresolved X blocks qrels. A depth-audit failure
requires additional top-10 pooling and human judgments before final scientific completion.
No command automatically declares Phase 16 complete or opens Phase 17.

Blinding is a package boundary, not filesystem access control. An evaluator sharing the
whole repository must instruct assessors not to inspect unblinded files; for stronger
separation, give each assessor a separate local machine/account with only the package,
CLI dependencies and required protocol/schema files. Do not send private corpus text to
cloud services. Software attestation cannot independently prove human identity.
