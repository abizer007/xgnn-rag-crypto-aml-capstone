# Detection of illicit accounts over the Ethereum blockchain — Dataset Card

- Local status: **BLOCKED_VALIDATION**; the full account CSV is local and checksummed, but five duplicate addresses include one contradictory illicit/licit label.
- Aliases: Ethereum illicit account dataset; Ethereum fraud dataset.
- Source/citation/release: **VERIFIED FACT** — University of Groningen DOI `10.34894/GKAQYN`, made available 2021; Farrugia, Ellul and Azzopardi (2020).
- Access/licence: manual university/Kaggle acquisition; dataset reuse terms **PENDING VERIFICATION**.
- Raw files/checksums: account feature CSV expected; **LOCAL OBSERVATION** — absent/no checksum.
- Graph unit/task: Ethereum account row and illicit-account classification, not UTXO transaction-node classification.
- Labels/unknown policy: community-flagged illicit versus selected normal accounts; label provenance is mandatory and unknown is never benign.
- Temporal/nodes/edges/assets: aggregate transaction-history features on accounts; no native directed transaction edge file in the selected release; Ether/ERC20 aggregates preserved where supplied.
- Features/scale: 42 account features. **SOURCE-DERIVED EXPECTATION** — 2,179 illicit and 2,502 normal accounts in the university metadata; local distribution unavailable.
- Intended/permitted: Ethereum account-oriented domain stress test after later splits.
- Prohibited: cross-chain claims, transaction-level labels, inferred edges, or proof-of-crime language.
- Limitations/ethics: selected/undersampled population, community labels, account privacy/provenance, licence pending.
- Commands: `python -m cetra_aml.data prepare ethereum_fraud`; `python -m cetra_aml.data validate ethereum_fraud`.
- Artifacts/validation: account-faithful fixture only; **REAL DATA NOT VALIDATED**.
