# Grounded Investigation Reporting Contract

Version: 1.0.0

The generator may use only the frozen prediction, calibrated confidence, graph
explanation, motif result and retrieved evidence supplied in a validated
investigation context. It must not introduce external facts or alter detector output.

Every report must:

- cite evidence at page, section or passage level;
- separate model output from documentary evidence and both from analyst conclusions;
- permit an `INSUFFICIENT_EVIDENCE` result;
- prevent unsupported legal conclusions;
- never state that a risk score proves money laundering;
- flag missing, stale or contradictory evidence;
- record corpus version, query/retrieval/reranking configuration and generator version;
- regenerate deterministically when the evidence set changes; and
- record unsupported claims and citation failures as structured artifacts.

Future evaluation includes citation precision, citation coverage, unsupported-claim
rate, contradiction rate, evidence-sufficiency accuracy, report completeness and
blinded report assessment. A fluent report with incorrect or unverifiable citations
is a failed report.
