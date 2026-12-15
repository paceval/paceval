# Security and deployment boundaries

## Trust model

Untrusted: LLM output, tool input, self-reported confidence, any arbitrary JSON, external user. Trusted in this toy model: host transport identity and time, authorized ERP state provider, source signer, decision signer, receipt signer, policy version, verifier, SQLite DB, installed paceval library and code. External trust anchors must be obtained out-of-band. The caller must not choose these values. The demo generates ephemeral keys and signs synthetic state; public keys inside the bundle alone establish no trust. The source attestation proves only who signed an aggregate snapshot, not that observations are true or independent. The certificate is not remote hardware attestation or a proof of native execution; hash identifies the claimed binary. The exact verifier tests arithmetic regardless of the runtime that issued it.

## Implemented controls

- Strict typed finite input domain, no arbitrary formulas supplied by LLM, fixed graph/variable contract, reject unexpected/duplicate proposal keys, bounded JSON size.
- Source signature when configured, decision signature, policy and binary hash, snapshot digest, binding to action/tenant/actor, issue/expiry time, independent rational replay. Configured gateway requires its trusted source signature; legacy unit tests exercise optional unsigned-source configuration explicitly.
- `BEGIN IMMEDIATE` serializes compare-and-commit with state digest and nonce uniqueness; debit budget, capacity and risk ledger in same transaction as signed receipt append. Both signatures and chain links checked; pinned ledger head detects suffix truncation. No actual SAP API transaction.
- Fails closed on native numeric disagreement, invalid source/decision signature, changed policy, expired certificate, changed snapshot, action mismatch, duplicate ID or replay, insufficient constraints. Native errors propagate; no silent fallback. Pinned policy hash captures policy constants and expression manifest, not arbitrary host implementation binary; retain the exact code archive and manifest.

## Explicit non-goals and remaining risks

- No protected production key store, PKI, timestamp authority, revocation, rotation, HSM, hardware attestation, distributed consensus or signed policy approval workflow. A compromised trusted signer or mutable ERP state can authorize false facts. Missing raw observation provenance (only aggregate d and source snapshot attested), unknown correlation, and invalid reliability assumptions are not solved. Actual identity/permissions need ERP authorization. No network endpoints exposed.
- SQLite mock protects only cooperating local writers; direct DB writes, rollback to old DB, stolen keys, bypass routes, distributed transactions and external side effects require production architecture. A chain alone cannot detect deletion of an unanchored suffix or false initial state. Receipts do not prove external fulfillment. Use authenticated, independently witnessed head/checkpoint and external initial-state anchor; validate time source.
- Certificates contain full synthetic state; real data require minimization, encryption, field-level disclosure, tenant isolation, consent and retention/deletion policies. Avoid logging prompt text or private chain-of-thought; use typed proposal, evidence pointers and rule outputs. Do not expose keys or raw ERP records to an LLM.
- Canonical encoding is a limited ASCII Python JSON profile, not RFC 8785, JWS or interoperability standard. Reject duplicate keys at transport boundaries, cap all incoming payload sizes, enforce strict schema and numeric ranges for production. The offline bundle reader is a research utility, not a hardened parser.
- The risk ledger debits only executed BUY actions. ANSWER records are not consumed as process risk; external steps and past actions are not automatically modeled. Statistical error limits are conditional on correct assumptions and selection history. Business feasibility is not business correctness; policy completeness and data authenticity are necessary.
- No EU AI Act conformity, SOC2, ISO 27001, IEC safety, financial or medical certification. A formal review and a domain-specific fail-safe design are required. No real purchase orders, payments, machine actuations or medical decisions should use this demo.

## v1.1 additional boundaries

Text pack approval and external trust are prerequisites; a hash does not establish semantic correctness. The restricted AST evaluator is not a general security sandbox. Model approval, units, tenant isolation, cache limits, trusted clock, parser fuzzing, revocation and production atomicity remain open. The local joint review gateway checks active policy/source state atomically and records a human-review submission, not financial execution. The original mock purchase gateway does not enforce the new text policy. Never use the demo as an actual authorization service.
