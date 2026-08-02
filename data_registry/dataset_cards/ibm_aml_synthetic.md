# IBM Transactions for Anti Money Laundering (AML) — Dataset Card

- Local status: **PARTIAL**; six transaction variants, six account tables and six source pattern files are local and checksummed. Full scalable preparation is not yet complete.
- Names: IBM Transactions for AML; IBM AML; IBM AML-Data.
- Source/citation: **VERIFIED FACT** — `IBM/AML-Data` and its improved Kaggle release; Altman et al. (2023).
- Release: improved Kaggle variants; selected archive snapshot **PENDING VERIFICATION**.
- Access/licence: Kaggle authentication/manual acceptance; **VERIFIED FACT** — data is CDLA-Sharing-1.0, repository code is Apache-2.0.
- Raw files/checksums: selected HI-Small transaction CSV expected; **LOCAL OBSERVATION** — absent, no checksum.
- Graph unit/task: synthetic bank-account directed multigraph; laundering transaction classification.
- Labels: preserve `Is Laundering`; preserve bank/account, timestamp, amounts, currencies, and payment format. Typologies are exposed only when source-supplied.
- Unknown policy: unknown/absent labels are never benign. Temporal semantics preserve source timestamps. Features preserve bank/account identifiers, amounts, currencies, and payment formats.
- Pattern semantics: fan-in/out, gather/scatter, cycle, bipartite, stack, and random structures are **PENDING VERIFICATION** for the selected release; Phase 2 adds no heuristic motif labels.
- Scale/class distribution: **NOT AVAILABLE LOCALLY**.
- Intended/permitted: synthetic laundering-pattern and motif evaluation after acquisition.
- Prohibited: conflation with AMLSim or characterization as real transactions.
- Limitations/ethics: synthetic virtual world and release-dependent fields.
- Commands: `python -m cetra_aml.data acquire ibm_aml_synthetic`; `python -m cetra_aml.data validate ibm_aml_synthetic`.
- Artifacts/validation: tracked fixture marker only; **REAL DATA NOT VALIDATED** due credentials/raw absence.
