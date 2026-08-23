# Elliptic Data Set — Dataset Card

- **Internal ID / version:** `elliptic`; 2019 publication release, exact local archive snapshot `PENDING_VERIFICATION`.
- **Purpose in CETRA-AML:** primary real-world Bitcoin transaction-node benchmark for later chronological, label-scarcity, and explanation experiments.
- **Source / original reference:** local `Source.txt` records the Elliptic Kaggle release; Weber et al. (2019), arXiv:1908.02591.
- **Licence:** dataset-specific permitted-use terms `PENDING_VERIFICATION`; local presence does not establish reuse permission.
- **Acquisition / verification status:** three required CSVs are locally present and SHA-256 verified. MDA-A aligned, prepared, split, and smoke-validated the real transaction-node view.
- **Local storage policy:** raw CSVs remain under ignored `data/Elliptic/`; checksums live in `data_registry/checksums/raw/`.
- **Raw schema / unit of analysis:** headerless feature rows, directed edge list, and class table; one node is a Bitcoin transaction.
- **Graph semantics:** directed transaction-flow edges; original transaction IDs and orphan references must be preserved and checked.
- **Feature semantics:** 94 local values including time step plus 72 aggregated values. The explicit 166-versus-167 ambiguity is that the source describes 166 feature values while the identifier makes 167 raw columns.
- **Label / timestamp semantics:** source values `1=illicit`, `2=licit`, and `unknown`; unknown is never benign. Time is one of 49 discrete steps.
- **Class imbalance:** locally validated counts are 4,545 illicit, 42,019 licit, and 157,205 unknown nodes; unknown is excluded from supervision.
- **Known limitations / leakage risks:** source labelling, precomputed neighbourhood aggregates, related transactions, duplicate entities, and temporal leakage.
- **Adapter / validation:** `EllipticAdapter` plus the MDA-A scalable preparer; 203,769 nodes and 234,355 edges align with zero missing endpoints, duplicate IDs, duplicate edges, self-loops, or non-finite source features. Random and contiguous temporal splits, train-only preprocessing, leakage audits, and a validation-only loader smoke pass.
- **Checksum status:** `SHA256_VERIFIED` for all three required raw tables plus the provenance file.
- **Expected later use:** technically model-ready for the next portability sprint; publication/redistribution claims remain blocked on dataset-terms verification.
- **Ethical / responsible use:** labels prioritize investigation and are not proof of criminal conduct.

Commands: `python -m cetra_aml.data readiness --dataset elliptic`; `python -m cetra_aml.data validate --dataset elliptic`.
