# Elliptic Data Set — Dataset Card

- Local status: **PARTIAL**; all three real CSVs are discovered and SHA-256 registered, but licence terms and scalable full-feature preparation remain pending.
- Name and aliases: Elliptic Data Set; Elliptic; Elliptic Bitcoin Dataset.
- Source and citation: **VERIFIED FACT** — Kaggle `ellipticco/elliptic-data-set`; Weber et al. (2019), arXiv:1908.02591.
- Release/version: **VERIFIED FACT** — 2019 publication release; local archive version **PENDING VERIFICATION**.
- Access and licence: manual Kaggle acquisition; dataset-specific permitted-use terms **PENDING VERIFICATION**.
- Raw files: `elliptic_txs_features.csv`, `elliptic_txs_edgelist.csv`, `elliptic_txs_classes.csv`.
- Checksums and scale: **LOCAL OBSERVATION** — all raw files are checksummed and the local schema matches the three-table release. Source-reported scale remains separate until full preparation.
- Graph unit/task: Bitcoin transaction node; directed-flow illicit/licit classification.
- Labels/unknown policy: licit, illicit, and unknown remain distinct; unknown is never benign.
- Temporal/node/edge semantics: 49 discrete time steps; transaction nodes; directed payment-flow edges.
- Features: 94 local values (including time step) plus 72 aggregated values. The **166-versus-167** ambiguity is explicit: 166 feature values plus the transaction identifier yield 167 raw columns; secondary sources sometimes count the time/index differently.
- Intended role/permitted experiments: primary chronological, label-scarcity, and explanation benchmark after Phase 3 splits.
- Prohibited interpretations: labels are not proof of criminality; no real-data readiness or cross-chain claim.
- Limitations/ethical concerns: unknown denominator, source labelling, related-transaction leakage, and licence constraints.
- Commands for preparation/validation: `python -m cetra_aml.data prepare elliptic`; `python -m cetra_aml.data validate elliptic`.
- Generated artifacts: fixture only at user-selected processed root; tracked marker `tests/fixtures/datasets/elliptic.json`.
- Real-data validation: **REAL DATA NOT VALIDATED**. Blocker: raw files, accepted terms, and checksums are absent.
