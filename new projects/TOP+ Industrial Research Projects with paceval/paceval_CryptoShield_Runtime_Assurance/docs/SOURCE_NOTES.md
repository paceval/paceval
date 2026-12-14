# Source trail and release scope

Research status: **14 December 2026**. External primary sources linked below were consulted during this release. Their future revisions can change status and semantics.

- Bitcoin Core official releases: https://bitcoincore.org/en/releases/ (32.1 appears at consultation time, not run in this release).
- Bitcoin Core descriptors and Miniscript: https://github.com/bitcoin/bitcoin/blob/master/doc/descriptors.md
- BIP 379 Miniscript: https://github.com/bitcoin/bips/blob/master/bip-0379.mediawiki
- BIP 345 OP_VAULT (proposal): https://github.com/bitcoin/bips/blob/master/bip-0345.mediawiki
- BIP 360 Pay-to-Merkle-Root, status Draft: https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki
- BIP 361 migration, status Draft: https://github.com/bitcoin/bips/blob/master/bip-0361.mediawiki
- Fireblocks PQB research: https://github.com/fireblocks-labs/pqb
- Revault practical research: https://github.com/revault/practical-revault
- Revault quantified custody risk: https://arxiv.org/abs/2102.09392
- Presidio public migration research: https://github.com/presidiobtc/bitcoin-quantum
- NIST FIPS 204: https://csrc.nist.gov/pubs/fips/204/final
- NIST FIPS 205: https://csrc.nist.gov/pubs/fips/205/final
- NIST crypto agility guidance: https://csrc.nist.gov/pubs/cswp/39/upd1/considerations-for-achieving-crypto-agility/final
- NASA formal runtime assurance: https://ntrs.nasa.gov/citations/20230017350
- paceval SDK documentation: https://paceval.com/api/

Source/execution distinction:
- Source-derived v0.2 results are independently reproduced with the supplied real library and archived as the original ZIP.
- Newly **EXECUTED** v0.3 and v0.4: two policy scenarios, 7 persistent graphs per scenario, 4,614 state/flag rows per scenario, independent 3,015-case bounded rational certificate sweeps, cut sets, numeric boundary and negative authority tests.
- **MODEL ONLY**: mandatory W in both declared abstract paths. Mapping to real Bitcoin scripts and signers not implemented.
- **NOT EXECUTED**: Bitcoin Core regtest; production signer; UTXO migration; physical independent MCU/secure element; P2MR/PQ signatures enforced on Bitcoin mainnet.
- **ILLUSTRATION**: generated conceptual hero, not hardware. The plot figures are derived from experiment files, except the architecture drawing which is conceptual.
