# CryptoShield v0.3 changes (14 December 2026)

- Retain the complete original v0.2 user-supplied source/results as `data/original_v02.zip`; rerun the original package with the supplied genuine paceval SDK, no mocks.
- New separate C++17 abstract-policy compiler/evaluator with two frozen policies: the historical `CHW / HL` and the mandatory-watchdog research hypothesis `CHW / HLW`.
- Seven new true, persistent paceval graphs per policy; native SDK TINC-enabled multigraph evaluation, automatic expression exports and separate exhaustive independent oracle checks.
- Fail closed on any declared policy path that omits W (not equivalent to an on-chain protection proof).
- Expanded negative tests, cut-set enumeration, exact rational sweep across 605 bounded integer input pairs; raw interval discrepancies retained and scoped guard proof tested independently.
- Laboratory-only HMAC authority with atomic durable nonce log and 16 unit tests; not a Bitcoin signer or hostile-kernel boundary.
- Explicit regtest availability probe. Bitcoin Core absent; no claim of executed transactions.
- Completely new English GitHub README and scientific whitepaper with new concept art, independent scientific figures, primary source links and precise limitations; no runtime comparison tables.
