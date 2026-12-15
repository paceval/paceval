# Sixteen-stage traceability and acceptance matrix

Release candidate 1.0 is a **documentation milestone**, not a claim that external research/engineering has finished. `LOCAL` means the scoped local criterion was exercised; `PARTIAL` means an executable subset or harness exists, not the full planned milestone. `DOC` denotes a documented design/review only. No SAP endorsement or publication permission. Results and limitations are kept even when targets are missed.

| Stage | Implemented artifact and local evidence | Acceptance criterion and outcome | Remaining gate |
|---|---|---|---|
| v0.1 Baseline | `legacy/demo.py`, `results/legacy_rerun/` | LOCAL: one seed, 80k cases, native results reproduced; nonlinear TINC diagnostic failed | Reproduce all historical seeds in independent environment; investigate TINC |
| v0.2 Unified model | `pece/core.py`, `oracle.py`; whitepaper equations | LOCAL: exact posterior across 3,675 combinations; both ANSWER and BUY use common evidence gate | General semantic claims, multiclass and correlated evidence |
| v0.3 Prior art | Whitepaper related work, IP note | DOC: scoped search; known competing approaches identified; no absolute novelty claim | Systematic review, claim chart and legal FTO |
| v0.4 Action verification | `core.py`, C++ demo | LOCAL: business margins, permission, scope, freshness, risk; 4 C++ cases passed | General policy DSL, verified policy compiler, real ERP state |
| v0.5 Audit replay | `audit.py`, `oracle.py`, `verify_bundle.py` | LOCAL: 6 certificates replayed, no SDK required by verifier; exact oracle agrees | Independent third-party implementation and cross-language canonicalization |
| v0.6 Certificate protocol | Ed25519 source/decision/receipt keys, mock gateway | LOCAL: tamper, stale, identity, replay, policy, source and concurrent commit tests pass | External trust anchors, HSM, revocation, secure clock, standardized encoding |
| v0.7 Counterfactual optimization | feasible interval, closest and surplus-optimal qty; `optimize()` | LOCAL: 1,000 -> 956 repair; native exhaustive search matches analytic optimum in example | Multiple suppliers, nonlinear/multiobjective constraints; authorized patch interface |
| v0.8 Active epistemic inference | `query_value`, `active_experiment.py`, ablation | LOCAL: equal-query tests; simple coverage ranking no gain; heterogeneous utility improved | Real source costs and calibration; multi-query planning |
| v0.9 Sequential verification | risk ledger, two signed transactions, chain simulation | PARTIAL: invariant and duplicate/stale rejection pass; chain completion falls to zero at selected risk cap | History-conditional probability calibration; multi-step ERP workflows |
| v0.10 Real LLM evaluation | `score_llm.py`, paired hand-written fixture | PARTIAL: scoring fixture runs; **zero actual external LLM/AbstentionBench calls** | Execute registered benchmark with held-out evidence and real models |
| v0.11 Procurement demonstrator | `run_demo.py`, `experiment.py`, mock SQLite ERP | LOCAL: source-signed snapshots, 6 certificates, 2 committed receipts, 54k draws | Real contract terms, currency, tax, inventory and purchasing controls |
| v0.12 SAP/BTP/MCP | `adapters/proposal_adapter.py`, `adapter_demo.py`, JSON tool schema | PARTIAL: local mock boundary passes 5 cases, no writes; not an MCP server | Authorized BTP tenant, real MCP registration, destination and transaction API |
| v0.13 Cross-enterprise | `cross_domain.py` finance/inventory/thermal | PARTIAL: 7 synthetic cases, native outputs verified | Full domain-specific signed policies, independent data and integration |
| v0.14 Security/IP/compliance | 20 unit/integration tests, threat model, patent boundary | PARTIAL: local red-team cases; no production penetration test, no FTO | Independent security review, privacy impact and legal review |
| v0.15 Performance/hardware | native/NumPy and native/fixed-C++ benchmarks | PARTIAL: p95 reported; paceval slower on fixed kernels; no energy/FPGA measurements | matched larger dynamic workload, real board, power instrumentation |
| v1.0 research release | PDF, markdown, code, tests, raw results, handover, checksum manifest | LOCAL document milestone: reproducible review package; no peer review or public release | External gates above, license/employee-invention clearance and scientific review |

## Proposed next decision gates

1. First independently rerun the package; freeze source hashes and publish only after IP review. Validate source reliability on disjoint data, measure selective risk with matched evidence and answer coverage. No universal error bound without model adequacy.
2. Evaluate two or more real LLMs on AbstentionBench and a preregistered enterprise task suite; compare direct answer, retrieval alone, semantic entropy, conformal abstention, deterministic policy, and full PECE. Same evidence, model/token/tool budget, labels and splits. Reject efficacy claim if paired improvement disappears at comparable coverage. Measure incorrect answers and unanswerable false accepts separately.
3. Pilot a read-only Joule/BTP adapter; then shadow mode against an approved purchase requisition dataset. Establish authoritative state version and transaction semantics, approvals, audit retention, identity and independent replay. Only later enable narrowly scoped sandbox writes with revalidation, idempotency and human approval.
4. Extend policy grammar, exact decimal currency semantics and source attestations; evaluate full process risk conditional on history. Compare OPA plus signed receipts plus equivalent numeric evaluator, not merely unguarded LLMs. Measure audit time with blinded auditors.
5. Benchmark native C++, NumPy, dynamic expression engines with matched semantics, formula updates and graph reuse. Include p95 end-to-end, CPU, memory, watts/joules per validated decision; no hardware claim without measurement.

## v1.1 enterprise follow-up (measured local extension)

- v0.4/v0.5/v0.6: runtime-loaded exact integer formula packs, signed 97 assessments, independent replay and rejection tests; still no production policy governance or security assessment.
- v0.7/v0.11: exact affine interval repair of 15,976 additional synthetic proposals; joint PMDC/text-policy local human-review submission (not SAP purchase).
- v0.12: public SAP Joule/Flexible Workflow mapping and read-only pilot design, no SAP tenant used.
- v0.15: cache experiment demonstrates 214 vs 516 graph creations and exact rollback; no latency superiority. Original fixed-kernel comparison retained.
- v1.1: 21-page enterprise-focused paper, new programs, raw arrays and replay bundles, 26 tests. Real SAP/LLM studies, patent review, full semantic/units policy language and external validation remain open. See ENTERPRISE_TEXT_POLICY.md.

## v1.2 SAP Joule pilot planning and local evidence

- v1.2: detailed six-week pilot plan P1–P5; procurement shadow evaluation with explicit baseline, SAP-native comparator, no-write boundary, role owners and preregistered targets. Proposed contract and measurement templates under `pilot/`.
- Existing native joint case rerun; 30 tests pass, exact offline dossier checks three joint records and 46 larger quantities. No external tenant, reviewer or LLM study performed. v0.10/v0.12/v0.14/v0.15 external gates remain open. See `SAP_JOULE_PILOT.md` for go/no-go and `results/sap_pilot/` for logs.
