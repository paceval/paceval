# SAP Joule pilot proposal | Auditable Mathematical Business Logic

**PECE v1.2 — 13 December 2026. Proposed joint evaluation, not an approved SAP initiative.**

<!-- PAGE -->
# P1 | The pilot: an auditable procurement review agent

**Decision requested from SAP:** sponsor a six-week, read-only shadow evaluation of a mathematical decision layer for a Joule procurement agent, subject to access, IP and SDK clearance. Select one purchasing organization, one material family and single-line EUR requisition recommendations. The primary goal is a better policy lifecycle and more useful, reproducible business decisions, not a faster arithmetic kernel.

SAP's published supplier-disruption and supplier-performance agent tutorials offer credible starting points [18, 21]. Extend a comparable read-only agent with PECE's governed mathematical assessment, rather than inventing a new purchasing workflow. The buyer remains responsible for the commercial decision; SAP's existing workflow remains responsible for approval and ERP authorization.

| Pilot question | Proposed deliverable |
|---|---|
| Can the buyer trust the calculated recommendation? | Exact per-rule margins, source references, assumptions and explicit missing evidence. |
| Can a business owner change mathematical logic safely? | Versioned formula pack, regression suite, approval record and policy-impact diff; no agent code change if the interface is unchanged. |
| Can an auditor reconstruct the historical result? | Signed evidence snapshot, policy hash, exact replay and receipt reference without rerunning the LLM. |
| Can the agent offer a useful alternative? | Feasible quantity interval, binding constraint, shortfall and a recommendation for human review. |

**Initial scope:** requisition recommendations only, no purchase-order creation or autonomous writes; integer quantities and exact cents with one currency and UoM; approved suppliers only. Budget and committed spend must use the organization's authoritative definitions. Emissions are included only if a validated source and owner exist. Exclude multi-line shared allocations, exchange rates, tax edge cases and supplier switching until their semantics are validated.

**SAP-specific differentiation to test:** SAP already has expression-based rules, BRFplus function simulation, and SAP Build Process Automation decisions [22, 23]. Do not claim that formula text or versioning is unique. Test whether a reusable mathematical graph layer, a coupled evidence gate, counterfactual repair and independently replayable signed numerical witnesses add value beyond those existing capabilities. Keep all existing controls intact in every experimental arm.

<!-- PAGE -->
# P2 | Architecture and trusted integration boundary

| Layer | Responsibility in the proposed pilot |
|---|---|
| Joule Studio agent | Understand buyer intent, retrieve authorized context, submit typed candidate quantity and explain structured results. Never approve its own rules or writes. |
| SAP Agent Gateway / BTP | Tenant-specific connectivity and authenticated access to approved read APIs; transport PECE tool only if supported and approved. |
| Trusted PECE host | Resolve tenant, principal, policy hash, timestamps and authoritative data; validate units, scope and evidence. |
| paceval mathematical runtime | Create approved formula graphs, evaluate batches, reuse identical graphs, compute rule margins and candidate alternatives. |
| Independent replay | Verify signatures using pinned keys, retrieve approved formula version and recompute supported arithmetic. |
| SAP workflow / reviewer | Review recommendation; existing SAP access, approval and segregation-of-duties controls remain authoritative. |
| Audit archive | Retain approved policy and required snapshot/receipt evidence under access and retention rules. Correlate with BTP/SAP audit events where permitted. |

**Integration alternatives:** SAP documents S/4HANA access via MCP, Agent Gateway and BTP destination [16, 17]. External MCP support varies by Joule edition; public classic-edition instructions and known-issues guidance differ [20, 24]. Confirm tenant, release, entitlements, authentication and supported extension route before writing a connector. If external tools are unavailable, use an approved separate BTP review service or offline shadow export. Do not circumvent platform restrictions. SAP Audit Log service [25] is a possible correlation destination, not a substitute for the numerical dossier or an assertion of its retention.

**Proposed tool:** assess_purchase_proposal(context_ref, quantity_items). Return review eligibility, failed rule IDs, policy/snapshot hashes, evidence bounds, expiry, an optional alternative and a protected dossier reference. Agent-supplied prices, authorization, risk thresholds or policy text are not trusted inputs. The supplied tool contract is transport-neutral, not a deployed SAP API. No transaction endpoint is exposed in the pilot.

**Failure behavior:** invalid/missing/expired source, unauthorized context, unavailable policy, failed signature, numerical mismatch or unexpected runtime result produces INVESTIGATE, BLOCK or ERROR, never implied approval. For any future write-enabled experiment, revalidate current state and authorization at the actual ERP transaction boundary with idempotency, concurrency protection and the existing approval workflow; a shadow assessment alone cannot authorize a purchase.

<!-- PAGE -->
# P3 | Mathematical policy lifecycle and actual local witness

The proposed policy repository stores formula text, typed variable dictionary, units, validity, revision, owner approval and regression cases. A change request is authored and reviewed by authorized process owners; the agent cannot activate it. A new approved hash is tested against archived snapshots and promoted atomically. Historical replay retains the original hash; current reevaluation uses the currently approved hash.

The local native example uses three synthetic rule packs of 129 formulas. For a single proposal, the following exact carbon constraint is an explanatory witness (grams of CO2 equivalent). The uplifts 62 and 93 are illustrative scenario parameters, not SAP policies.

```text
v1: carboncap-q*(carbon+62)
v3: carboncap-q*(carbon+93)
carboncap = 239683; carbon = 329
```

| Same synthetic snapshot | Rule version | Quantity | S31-carbon margin (gCO2e) |
|---|---|---:|---:|
| Historical assessment | 1 | 613 | 0 |
| Current reevaluation | 3 | 613 | -19,003 |
| Proposed repair | 3 | 567 | 409 |
| Next higher quantity | 3 | 568 | -13 |

**Actual v1.2 rerun:** the original 613-unit proposal passes the historical rules. On the same numeric inputs, 63 formula texts differ between versions 1 and 3, and 30 rules fail under version 3. The old certificate is rejected on activation of the new policy. The 567-unit alternative passes all 129 modeled constraints. The signed local receipt is for HUMAN REVIEW, not a purchase or debit. The independent dossier checker replays three joint bundles and exactly enumerates all 46 integer quantities from 568 through 613, proving none is feasible in this bounded downward search. The core's internal EXECUTE value is not a joint or SAP authorization.

A reviewer must see the business consequences: 46 fewer items than proposed, the remaining need and stock assumptions, and the constraint responsible for the change. The quantity is a maximum feasible downward repair in the defined domain, not a proof of optimal sourcing or real emissions. The business owner determines whether the resulting quantity is commercially useful.

<!-- PAGE -->
# P4 | Six-week pilot plan and responsibilities

Planning assumption: a small joint SAP/paceval evaluation team, authorized test tenant or approved export, licensed runtime, a process owner and an independent reviewer. The clock starts only after access and IP gates. No commitment by SAP is implied.

| Stage | Work and acceptance |
|---|---|
| Week 1: scope and baseline | Confirm tenant/edition, SAP purchasing workflow, data owners, identity, security and IP. Agree baseline and frozen data dictionary; no access without written approval. |
| Week 2: mathematical models | Map 10-20 owner-approved rules for cost, budget, stock and risk. Define units, assumptions, missing-data behavior, at least three structural rule changes and boundary test cases. |
| Week 3: local-to-shadow bridge | Implement approved read-only adapter or offline export, trusted context resolution, policy registry and audit dossier. Run positive and adversarial tests; verify no write path. |
| Week 4: matched evaluation | Evaluate 300-1,000 proposed or historical single-line cases, stratified by policy and exception category. Use the same input snapshots and information budget in all arms. |
| Week 5: policy change and audit | Apply the same approved rule changes to baseline and PECE. Compare replay, approval effort, redeployments, reviewer time and useful alternatives. Blind reviewers to method when possible. |
| Week 6: decision and handover | Publish internal scoped results and discrepancies; decide whether to extend read-only use or seek authorization for a separate sandbox transaction study. |

**Suggested roles:** SAP procurement owner (rule semantics, outcome adjudication); Joule/BTP engineer (approved integration, identity, telemetry); SAP GRC/security and data owner (scope, retention, test controls); paceval engineer (formula packs, native evaluation, independent replay); independent reviewer (audit accuracy and time); IP/legal (publication, licensing and employee inventions). Name actual owners during Week 1. No personal or customer data in public artifacts.

**Dependencies and stop conditions:** no external access without permission; no policy activation by agents; stop on cross-tenant exposure, unexpected writes, silent arithmetic substitution, or evidence mismatch. Resolve all high-severity issues before expansion. The existing native developer library is non-commercial; obtain appropriate pilot licensing rather than assuming it covers SAP business use.

<!-- PAGE -->
# P5 | Evaluation protocol, gates and research value

Compare A: existing SAP workflow/rules with the current agent; B: a matched SAP-native or equivalent dynamic rule solution (e.g., BRFplus/decisions with signed records and same evidence); C: PECE with the same data and agent. Where feasible, ablate C's evidence gate, repair and decision certificates separately in non-executing shadow analysis. Use owner-adjudicated labels, not only historical approval as truth. Include missing, stale, contradictory, malformed, unauthorized and boundary cases. Freeze policies, inputs and metrics before held-out testing.

| Metric | Proposed acceptance target (not measured) |
|---|---|
| Numerical agreement | 100% of in-scope test margins against exact approved oracle; fail closed on disagreement. |
| Offline audit | 100% of complete supported dossiers replay; all seeded tamper, stale and wrong-scope cases rejected. |
| Policy lifecycle | Three structural changes, no PECE agent code redeployment for unchanged contract; measure person-minutes including approvals and regression tests in both systems. |
| Review efficiency | At least 30% lower paired median reviewer time versus matched baseline, with noninferior correctness; use a blinded/counterbalanced study. |
| Decision quality | No severe false approval in the finite held-out control suite; report false approvals and blocks with denominators and confidence intervals, plus coverage. |
| Useful repair | Measure owner acceptance among feasible alternatives offered, demand shortfall and quality constraints; target >= 70% acceptance subject to owner agreement. |
| Operational viability | Meet a pre-agreed p95 end-to-end response budget and privacy requirements; speed is secondary, compare total lifecycle cost. |

A zero-event test is not a guarantee of zero risk. For independent cases, 0 failures in 300 yields an approximate one-sided 95% upper rate of 1% (rule of three); clustered supplier/time cases need cluster-aware uncertainty. Report paired differences and uncertainty, stratify by failure class, preserve all negative results and document missing records. The review time target is provisional; the pilot must establish baseline variance and sample requirements.

**Go/no-go:** continue only if arithmetic, trust and no-write gates pass, and the matched study shows measurable value in at least one primary dimension (change effort, audit effort or useful repair) without materially worse decision correctness. No claim of superiority or enterprise ROI from the current synthetic data. Next research: typed nonlinear formulas and validated solvers, independent evidence calibration, multi-line shared-budget verification, stronger key/registry governance, and only then authorized sandbox execution.

