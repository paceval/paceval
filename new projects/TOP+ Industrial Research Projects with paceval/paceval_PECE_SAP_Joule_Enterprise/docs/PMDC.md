# PMDC-demo-2 specification (research format)

## Certificate

`{payload, signature}` where signature is Ed25519 over ASCII canonical JSON bytes (sorted keys, compact separators; integers, bool, null, ASCII strings, arrays and dictionaries; no floats). Keys are external trust configuration, not trusted because present in a bundle. No RFC 8785 conformance claimed.

Payload: `schema`, unique `id` (32 hex), `policy_hash` (SHA-256 of exact policy dict + ordered formula/variable manifest), `engine_sha256`, `engine_version`, `issued_at`, `expires_at`, `state`, `state_hash`, `proposal`, `result`, `source_attestation` (nullable only if no source key configured). Integer monetary values are euro cents; probabilities in parts per million (ppm). Snapshot `revision`, `tenant`, `agent`, `scope`, `authorized`, `supplier_ok`, `budget`, `cap`, `need`, `pmax`, `value`, signed evidence sum `d`, reliability percent `lo`,`hi`, extra signal `a` in {-1,0,1}, `riskleft`, `observed_at` are typed. `Proposal` is kind ANSWER or BUY, quantity, claim (binary), diagnostic confidence. BUY requires positive quantity and claim=1. ANSWER requires quantity=0.

`result`: decision, all named Boolean checks, exact-rounded lower/upper support, risk debit, cost and margin, `alternative_qty` (linear surplus optimum if feasible), `feasible_quantity_interval` (conditional on only numeric constraints), `closest_quantity` (integer projection), `alternative_requires_recheck`. Neither alternative is authorized by the original certificate. An epistemic/identity/supplier failure cannot be repaired merely by adjusting quantity. All checks are recorded even when the primary decision is BLOCK/REPLAN. Source attestation contains a separately signed state and hash. Source authenticity is not truth.

## Receipt

Signed `PMDC-receipt-demo-1`: sequence, previous receipt hash (or GENESIS), decision ID, whole certificate hash, tenant, actor, action, execution time, before/after state. Replay verifies signatures, policy and arithmetic, ID uniqueness, sequence, chain links, binding, revision increment, budget/capacity/risk update. Pin head externally to detect truncation; pin initial state and separate keys in a real audit.

## Algorithm

1. Resolve trusted state and caller identity outside LLM. Validate source and proposal. Create/evaluate native graphs; compare numerical output to exact host arithmetic; no sign on engine failure.
2. Apply deterministic policy and sign record. Independent verifier re-derives posterior using likelihood products and integer constraints (not native log-odds).
3. Execution gateway checks trust anchors, EXECUTE and exact requested action, tenant, actor and time. Within one local DB transaction, verify current state hash and rule result, consume nonce and update state/receipt atomically. Reject stale or duplicate requests.
4. Audit source + certificate + receipt with pinned keys and ledger head. Replay without original LLM or native library. Inspect full archived formula/implementation revision; actual native execution is not cryptographically attested.
