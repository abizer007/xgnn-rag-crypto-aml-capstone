# Elliptic++ — Dataset Card

- Local status: **PARTIAL**; nine substantive CSV tables are local and checksummed; full scalable preparation and licence verification remain pending.
- Name/aliases: Elliptic++; Elliptic Plus Plus.
- Source/citation: **VERIFIED FACT** — `git-disl/EllipticPlusPlus`; Bellei et al. (2023), arXiv:2306.06108.
- Release/version: repository release; exact snapshot **PENDING VERIFICATION**.
- Access/licence: public repository/manual placement; dataset terms **PENDING VERIFICATION**.
- Raw files: transaction features/classes/edges plus wallet features/classes and address-address edges listed in the registry.
- Checksums/scale: **LOCAL OBSERVATION** — none/no rows. **SOURCE-DERIVED EXPECTATION** — over 822K addresses and 1.27M interactions.
- Graph unit/task: Bitcoin transactions, addresses, and user entities; transaction/address illicit classification.
- Labels/unknown: source semantics preserved; unresolved domains remain **PENDING VERIFICATION**; unknown never becomes benign.
- Temporal/node/edge/features: block/time fields; transaction/address/entity nodes; multiple directed relations; named transaction and behavioural address features.
- Compatibility: extends the Elliptic research setting but changes node universe and schemas. The adapter emits a comparison report; automatic concatenation is prohibited.
- Intended/permitted: independent behavioural/temporal validation after lawful acquisition and later splits.
- Prohibited: treating it as Elliptic v2, assuming feature alignment, or claiming merged evidence.
- Limitations/ethics: snapshot, licence, label coverage, feature definitions, and linkage remain unresolved.
- Commands: `python -m cetra_aml.data prepare elliptic_plus_plus`; `python -m cetra_aml.data validate elliptic_plus_plus`.
- Artifacts/real validation: tracked contract marker only; **REAL DATA NOT VALIDATED**. Blocker: no local release/checksums.
