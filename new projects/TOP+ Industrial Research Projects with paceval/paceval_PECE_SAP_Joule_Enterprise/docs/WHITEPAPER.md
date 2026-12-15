# paceval Epistemic Control Engine (PECE)

## Textual Mathematical Policies, Verifiable Decisions and Reproducible Audit Evidence for Enterprise Agentic AI

Research release candidate 1.2 | 13 December 2026 | Publication-review draft; authorship and rights to be confirmed.

<!-- PAGE -->
# Abstract and contribution

Enterprise AI needs more than a plausible answer or an action log: the mathematical business model behind a decision must be inspectable, changeable, and reproducible. PECE connects textually defined, versioned mathematical functions with external evidence, quantitative action constraints, signed decision records and independently replayable audits. SAP Joule and procurement workflow serve as reference integration targets, not dependencies or claimed deployed integrations.

The new enterprise extension uses the original native paceval SDK 4.25 [2]. Three approved-by-design synthetic JSON packs each contain 129 textual functions, evaluated on the same 16,384 proposals. All 6,340,608 margins match independent exact integer arithmetic. Policy revisions change 79 then 1,547 quantitative outcomes without application code modification. A graph-cache experiment creates 214 distinct handles instead of 516 (58.5% fewer creations), and rollback reproduces the original margins. Exact affine repair increases quantitative eligibility from 173 to 16,149 proposals under the strict third version; 235 have no feasible downward quantity. Across the expanded evaluation, cache and repair experiments, 19,017,954 native outputs agree exactly, including repeated evaluations. Ninety-seven signed numerical assessments replay offline. Twenty-six automated tests pass. A joint local review example rejects an obsolete approval, verifies a repaired action against the active text policy and records a signed human-review submission.

The earlier epistemic model and experimental evidence remain intact in sections 1–13. They operationalize predictive vulnerability from Trapp and Könning [1] and demonstrate selective risk reduction under an assumed prior shift, alongside known failure regimes. They are complementary to the text-policy extension; data quality is not guaranteed by exact arithmetic.

**Proposed contribution:** a common lifecycle for epistemic and quantitative control, approved textual mathematical models, version-to-version impact witnesses, exact counterfactual alternatives and independently reproducible decision evidence. The research is pre-peer-review and uses synthetic data. Existing policy and audit systems already implement related capabilities; novelty and real SAP value require a matched pilot. No general speed advantage, real SAP/LLM evaluation or patent clearance is claimed.

**SAP pilot extension (v1.2):** sections P1-P5 define a six-week read-only Joule procurement pilot with a matched SAP-native comparator, explicit tool/identity boundary, business-owner and audit KPIs. A fresh native local rerun and new independent dossier checker reproduce three decision records, 63 changed formula texts, 30 failed rules and the maximal downward repair (567 of 613); all 30 automated tests pass. No SAP or real LLM was invoked.

**Keywords:** textual mathematical policies, enterprise AI, SAP, predictive vulnerability, policy change impact, exact replay, counterfactual audit, decision certificates.

<!-- PAGE -->
# E1 | Enterprise value: business mathematics as an auditable asset

The primary proposition for SAP is not a faster replacement for a compiled arithmetic loop. It is an independently governed layer of textually expressed mathematical business models, accessible to agents but controlled by authorized process owners. Joule can generate a structured proposal and ask which quantitative rules it satisfies. PECE evaluates approved expressions, reports exact margins and alternatives, and records the model revision and inputs. The probabilistic generator is not the authority for arithmetic or permission.

| Enterprise capability | What the mathematical layer adds |
|---|---|
| Change a business model | Update approved expression text independently of the agent implementation; validate and release the new pack. |
| Explain a proposal | Show signed per-rule margins with units, inputs and model version, not generated rationale alone. |
| Compare policy versions | Replay identical snapshots under old and new formula packs and quantify affected cases before release. |
| Recommend alternatives | Derive feasible quantities or other explicitly modeled parameters rather than merely reject. |
| Audit historical decisions | Recompute the same mathematical assessment from the approved historical rule pack and archived evidence. |
| Enforce current policy | Invalidate stale assessments and recheck identity, source state and active rules at the trusted boundary. |

SAP Help describes Joule Studio agents using MCP tools via Agent Gateway and condition-based approval workflows in S/4HANA procurement [16,19]. PECE is a proposed complement to these existing controls, not a replacement for Flexible Workflow or authorization. Actual external MCP availability depends on the edition and tenant [20]. Other ERP platforms can use the same mathematical contract, with domain-specific evidence and execution rules.

**Research question:** Can explicit mathematical policies jointly support semantic-evidence control, quantitative verification, counterfactual repair and historical replay, while reducing the operational effort of approving and changing business logic? Measure this in an authorized SAP shadow pilot against an equivalent existing policy stack. Ordinary text-based policies, change logs and signed receipts already exist; the combined method must demonstrate added value.

<!-- PAGE -->
# E2 | Mathematical policies as executable text

Three JSON policy packs define 129 constraints: four families across 32 synthetic stress scenarios plus one minimum-demand rule. Each rule has an identifier, unit, description and expression. Variables have a fixed typed domain. The following three expressions for one scenario illustrate structural evolution:

```text
v1: budget-q*(price+875)-8100
v2: budget-q*(price+875)-8100-18200
v3: budget-q*(price+875+carbon*2)-8100-18200
```

The first version models landed cost; the second introduces a reserve; the third changes the expression structure to incorporate a carbon-dependent cost. These are synthetic coefficients, not SAP rules or actual regulatory costs. The other rule families represent stock capacity, exposure and carbon headroom. The quantity must also satisfy the modeled minimum need. Every margin must be nonnegative.

**Exact numerical semantics.** The demonstrator restricts the grammar to integer constants, approved variables and +, −, multiplication. Static interval bounds for every subexpression ensure magnitude ≤ 2^53−1 throughout the declared domains. Thus the intended integer operations have an exactly representable binary64 result; the native engine is still checked against an independent integer evaluator. This is not a claim about all paceval expressions or floating-point math. Variable units and business meaning require human review. The host rejects unsupported grammar and excessive ranges before native Create.

For policy P and snapshot x, evaluate the margin vector m(P,x,q). A change-impact witness compares the sign-based decision and the numerical vector across two versions on the same x. The policy hash identifies exact formula text, variables and metadata. The signed assessment binds this hash, snapshot, per-rule margins, failure identifiers and engine metadata. Offline replay uses the archived approved policy, not the current default. Valid historical replay does not grant current authority.

The SDK creates reusable computation objects from the supplied expression text. The application orchestrates batch evaluation, approved model selection, exact checking and signing. Agents are not permitted to activate their own formulas. The general design may later support decimals, nonlinear models and approved uncertainty calculus; none of those extensions is silently enabled here.

<!-- PAGE -->
# E3 | Expanded workload and policy-change experiment

The expanded seeded experiment uses 16,384 distinct synthetic procurement snapshots, identical across three policy versions. Each version evaluates 129 expressions for every snapshot; all 6,340,608 margins equal an independent exact integer evaluator. An extra exhaustive repair scan evaluates 79,077 margins. A prior 4,096-snapshot pilot is archived separately.

| Version | Rule outputs | Original eligible | Changed from previous |
|---|---|---|---|
| v1 | 2,113,536 | 1,799 | — |
| v2 | 2,113,536 | 1,720 | 79 |
| v3 | 2,113,536 | 173 | 1,547 |

All changes in this constructed example are newly rejected cases. A stricter rule is not necessarily a better rule; this experiment tests audit impact, not policy quality or business ROI.

![Graph reuse across policy versions](assets/enterprise_cache.png)

**Create/Calculate lifecycle experiment.** In one SDK session, activate v1, v2, v3 and roll back to v1. Of 516 graph creations required by a full-recreation strategy, only 214 distinct handles are created; 302 are avoided (58.5%). At v2, 97 of 129 handles are reused; at v3, 76 are reused, including expressions available from older revisions. Rollback reuses all 129 and reproduces all original outputs. All 8,454,144 native margins agree exactly. This is an observed graph-lifecycle result, not a latency or energy improvement of the same percentage. A production cache needs isolation, approved activation, bounded resources and concurrent update controls.

The 97 archived signed numerical assessments replay offline without the SDK or LLM; a signed false margin, wrong version and unapproved policy are rejected in the specified controls. Signature integrity does not certify the underlying business model or data.

<!-- PAGE -->
# E4 | From blocking to mathematically justified alternatives

For the tested rule language, structural inspection proves each margin is affine in quantity q for fixed remaining variables: m_i(q)=a_i q+b_i. If a_i>0, the rule imposes q≥ceil(−b_i/a_i); if a_i<0, q≤floor(b_i/(−a_i)); if a_i=0, b_i must be nonnegative. Intersect the integer half-lines with [1, proposed quantity]. This yields the entire feasible downward interval, not a heuristic search. A non-affine expression is rejected by this optimization method and needs an alternative validated solver.

![Quantitative eligibility before and after repair](assets/enterprise_repair.png)

Under the strict v3 pack, 173 original proposals are quantitatively eligible; 15,976 more have a feasible downward repair. In total 16,149 of 16,384 (98.57%) have a quantity satisfying every modeled numeric constraint; 235 have no such quantity. All selected quantities and each adjacent larger quantity for repaired cases are evaluated with paceval and exact integer arithmetic: 4,144,125 outputs agree. Exhaustive enumeration checks 24 selected cases. A repair is not a purchase approval, nor proof that smaller quantity is commercially adequate; the minimum need is synthetic and only one parameter may change.

**Joint review demonstration.** One 613-unit proposal passes v1. A local SQLite review gateway atomically rejects its old certificate after v3 becomes current. A fresh evaluation of 613 under v3 fails. The maximum feasible downward alternative, 567, is reassessed with the original epistemic PMDC and the current text policy. The signed source snapshot, typed action and approved policy are bound together. The gateway submits the repaired proposal for human review and signs a receipt. A subsequent duplicate/stale attempt is rejected. All three joint bundles are replayed. No purchase, budget debit or SAP transaction is performed in this new example.

This gives SAP a concrete workflow: explain a failing rule, quantify the alternative, attach reproducible evidence, then let existing authorized business workflow approve or reject it. For production, the ERP-side enforcement point must recheck all current constraints and source state at actual commit.

<!-- PAGE -->
# E5 | Proposed SAP pilot and assessment criteria

Start with shadow-mode purchase requisitions, not autonomous financial writes. An authorized SAP integration team maps company code, purchasing organization, currency/UoM, approved supplier, cost, budget, committed spend, warehouse constraints and source provenance into the typed contract. SAP workflow remains authoritative; PECE provides quantitative evidence and an alternative proposal to reviewers. The demonstration uses synthetic snapshots and a local review gateway; no SAP tenant, live API or external LLM was used.

| Evaluation axis | Proposed pilot measure |
|---|---|
| Rule flexibility | Approved structural formula change; number of agent redeployments; owner effort and approval cycle time. |
| Auditability | Independent exact replay and policy-version retrieval; reviewer time and agreement; verify externally pinned keys. |
| Business usefulness | Matched-risk acceptance, false blocks and useful counterfactual alternatives confirmed by process owners. |
| Change assurance | Compare historical vs current decisions on approved regression cases; test stale source/policy and authorization boundaries. |
| Evidence quality | Calibrate epistemic input models on held-out data; detect missing, stale and correlated signals; test real LLMs. |
| Operational cost | End-to-end latency and maintenance cost as secondary constraints, compared to equivalent dynamic systems. |

**Performance is not the primary value claim.** The preserved fixed-kernel benchmark in section 9 shows that simple compiled C++ and NumPy can be faster. The expanded workload also does not establish a speed advantage over the exact NumPy batch evaluator. The demonstrated engineering mitigation is graph reuse across versions; further alternatives include keeping static hot kernels compiled where justified, batching scenarios, separating cold creation from warm evaluation and comparing total policy lifecycle cost with an equivalent dynamic-policy system. Never silently substitute a backend after a native error. TINC is not used by the integer extension; historical nonlinear TINC failures remain open.

The research contribution is the combination of explicit versioned mathematics, independent evidence/decision replay, policy impact, exact counterfactual witnesses and current-state gating. Existing SAP and external rule systems already support configuration and audit logs. Neither universal superiority, novelty, regulatory compliance, nor SAP endorsement is established. An independent comparison and approved pilot are the next decision gates. The SAP patent families remain documented prior art and are not implemented; IP and employee-invention review is required before publication.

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


<!-- PAGE -->
# 1 | Research background and prior art

Trapp and Könning [1, pp. 11–15] define predictive vulnerability as a structural susceptibility to confident but incorrect outputs when generative inference commits under underdetermined input. The manuscript distinguishes internal likelihood P(y|x) from external validity, relates premature commitment to predictive processing and active inference, and suggests uncertainty-sensitive response policies. It is explicitly theoretical and the analogy is computational rather than a mechanistic claim that LLMs minimize variational free energy. Friston [3] provides related conceptual background; our prototype does not implement a free-energy minimizer.

At fixed input x, the manuscript's proposed objective log P(y|x) − λU(x) cannot change the argmax over y, because the penalty is constant across candidates. A candidate-specific term U(x,y), or a separate decision between commit, query and abstain, is needed. A second issue is that entropy over world states and entropy over arbitrary token sequences need not be comparable. In a finite semantic label space we can define a diagnostic V = max(0, H(p_E) − H(p_M)); it is not sufficient. For Bernoulli distributions p_E = .01 and p_M = .99 the entropies are equal despite strong disagreement. We therefore use direct candidate support instead of the entropy gap as the gate.

Several established research directions already address parts of this problem. Table 1 locates the proposed contribution relative to them; this is a targeted prior-art review, not an exhaustive novelty or patentability determination.

| Prior art | Existing contribution | PECE question |
|---|---|---|
| Semantic entropy [4]; conformal abstention [5] | Selective response and uncertainty scoring | Can external evidence and action feasibility be coupled to replayable decisions? |
| AbstentionBench [6]; evaluation incentives [7] | Unanswerability evaluation and abstention incentives | Does the finite gate transfer to real LLMs with comparable information? |
| Shield synthesis [8] | Runtime enforcement of defined properties | Can epistemic uncertainty and economic repair be recorded alongside constraints? |
| Risk allocation [9] | Joint chance-constraint risk budgeting | Can a state-bound ledger record the debits of supported actions? |
| Proof-carrying authorization [10]; OPA [11] | Authorization proofs, policy decisions and replay | Can independently recalculated quantitative evidence and repair witnesses improve audit? |
| IETF attestation receipts draft [12] | Signed inference/action authorization records | How much does exact mathematical replay add beyond a signed enforcement record? |
| SAP patents [13,14] | ML output adaptation; data consistency | Can an authorized future integration evaluate those signals without conflating them with truth? |

Novelty must be tested against an equivalent existing policy/receipt stack, not just an unguarded LLM. A deployable PECE-specific implementation advantage is separate from the scientific value of the mathematical method.

<!-- PAGE -->
# 2 | Unified epistemic commitment model

Let S be a hidden semantic state, E the observed evidence, h the available decision history, and c a typed claim or action. The general design separates a support bound, hard feasibility and the decision utility. Define B(c,E,h) as the infimum of Pθ(valid(c,S)|E,h) over an explicitly admissible model set Θ. The general action feasibility condition is g_i(c,s,θ) ≤ 0 for every required i and all admissible state/parameter pairs. PECE does not compute general such infima or suprema; the implementation solves a finite special case with closed-form bounds.

## 2.1 Binary evidence model actually implemented

S ∈ {0,1}, prior P(S=1)=1/2. Conditionally independent binary observations share a common reliability r ∈ [l,u], where 0.51 ≤ l ≤ u ≤ 0.99. Only the signed observation sum d = n_positive − n_negative is retained (−12 ≤ d ≤ 12). An optional independent extra observation a ∈ {−1,0,+1} has assumed reliability 0.95, with a=0 denoting absence. The likelihood ratio is (r/(1−r))^d × 19^a. Thus:

> p(r;d,a) = P(S=1|d,a,r) = σ(d log(r/(1−r)) + a log 19).

> B(1)=min{p(l),p(u)};  B(0)=1−max{p(l),p(u)}.

**Proposition 1 (endpoint reduction).** For fixed d,a, the derivative of the log odds in r is d/[r(1−r)]. The logistic function is increasing; consequently p is monotone in r (constant when d=0) and its extrema lie at the interval endpoints. This is an analytical model-uncertainty bound, not TINC or a bound on data truthfulness. If the true evidence mechanism lies outside Θ, the result need not bound actual risk.

The native runtime evaluates log-odds expressions. Boundary comparisons use exact rational numbers: for r=k/100, O=(k/(100−k))^d ×19^a, p=O/(1+O). An independent replay computes integer likelihood products for both hidden states and normalizes their sum. Tests compare all 25×49×3 = 3,675 endpoint combinations. Both algorithms are mathematically equivalent under the finite assumptions, but use different arithmetic paths.

## 2.2 Conservative gate and limitations

Define b = floor(10^6 B), risk debit ρ = 10^6−b, in parts per million (ppm). The reference threshold is b ≥ 950,000 and debit ρ ≤ remaining budget. This is conservative rounding of the lower model-based probability. It does not establish a population error rate for a model-selected claim conditioned on additional unmodeled cues or selection variables. A risk guarantee needs the relevant conditional state distribution, including decision history and selection information. Confidence reported by the generator is diagnostic only and never grants authorization. If no claim can be justified, the available outcomes are investigate or abstain; the system never infers truth from absence of evidence.

<!-- PAGE -->
# 3 | Hard action constraints and repair witnesses

The primary use case is a synthetic procurement proposal. A trusted snapshot has integer cents budget M, worst-case unit price p_max, capacity K, minimum need m and modeled unit value v, together with supplier approval, authorization, scope, revision, observation time, evidence and risk budget. The untrusted proposal gives only a typed claim, quantity and diagnostic confidence. For BUY, claim=1 means the modeled need is valid; ANSWER uses the same evidence gate with quantity zero. A real purchase order needs more conditions than this toy model.

The hard quantity constraints are q ≥ m, q ≤ K, q ≤ 10,000, q p_max ≤ M. Amounts and quantities are nonnegative integers within a validated domain. The worst-case price must be an independently justified bound; it is not inferred by the program. Other hard checks are freshness (60 s), scope, authenticated authorization and supplier approval (for BUY). A high expected benefit cannot override a failing hard check. Action release also requires the epistemic threshold and remaining risk budget.

## 3.1 Counterfactual auditability

> F = {q ∈ Z : m ≤ q ≤ L}, where L = min(K, floor(M/p_max), 10,000).

**Proposition 2 (finite repair and optimality).** If L < m, there is no feasible quantity. Otherwise the projection q_near = min(max(q,m),L) minimizes absolute change |q′−q| over F. For linear surplus J(q′)=q′(v−p_max), the maximum is at L when v>p_max and at m when v≤p_max (the latter includes a deterministic tie convention). The proof follows from interval projection and monotonicity of the affine objective. This witnesses the nearest numerical repair and one economically optimal numerical alternative, under the stated constraints only. Neither implies approval of the replacement; a new certificate must be issued. Replanning cannot repair failed authorization or false evidence.

The native batch optimizer evaluates the candidates explicitly, while the independent exact verifier can check the closed form without enumerating. This is an example of computational and counterfactual audit: an auditor can see both a failing margin and the minimal numerical change that would satisfy it. It is not a general nonlinear solver or proof of global optimality over arbitrary workflows.

| Worked case (synthetic) | Value |
|---|---|
| Requested quantity / worst-case price | 1,000 / EUR 104.50 |
| Budget / required minimum / capacity | EUR 100,000 / 300 / 1,500 |
| Worst-case total / budget margin | EUR 104,500 / −EUR 4,500 |
| Evidence d=4, r in [.75,.90], a=0 | lower bound 987,804 ppm; risk debit 12,196 ppm |
| Closest and surplus-optimal quantity (v=EUR 130) | 956 units; EUR 99,902; margin EUR 98 |
| Original decision | REPLAN; no action executed by this certificate |

The exact result stores the feasible interval [300,956], the closest quantity, the objective-optimal alternative and an explicit recheck requirement. The C++17 example reproduces four native scenarios; the full signed mock ERP demonstration is in Python.

<!-- PAGE -->
# 4 | Active inquiry and process-risk accounting

A useful control layer must distinguish an impossible action from one that lacks sufficient evidence. When an extra independent signal can change the decision, the system may request it. This is related to value-of-information and active epistemic sampling [3]; the actual objective is simple expected payoff, not expected free energy.

Let p be the current posterior, α=.95 the extra source accuracy, B_u the positive payoff, L_u the false-action loss, C the cost of the query, and g_+,g_- ∈ {0,1} indicate whether each hypothetical observation passes the robust gate. Before observing the signal, the expected payoff after inquiry is:

> G(p)=g_+[α p B_u−(1−α)(1−p)L_u] + g_-[(1−α)pB_u−α(1−p)L_u]−C.

Subtract the value of the current permitted action (zero if abstaining). With gate indicators fixed by the same admissible interval, G and the no-query payoff are affine in p, so the worst-case incremental payoff is the minimum over the two posterior endpoints. This endpoint argument is valid only for this one-query, two-outcome, fixed-payoff model. The native implementation also computes the posterior-after-query form and checks against direct joint probabilities; both agree numerically. A priority policy ranks eligible unresolved cases by expected unlock probability or expected net utility before the realized signal is observed. A fixed number of queries is allocated, compared with random and uncertainty-based choices.

## 4.1 Risk ledger for sequential decisions

Let A_i be the event of an erroneous committed action at step i. For a finite horizon and correct conditional error bounds e_i that cover all information used by the policy, a conservative budget can bound the probability of at least one error. If P(A_i|H_i) ≤ e_i(H_i), including zero on non-executed steps, and the sum of those debits is at most ε on each trajectory, then:

> P(∪ A_i) ≤ Σ E[P(A_i|H_i)] ≤ E[Σ e_i(H_i)] ≤ ε.

This follows from the union bound and the tower property; independence of errors is unnecessary. The conditional premise is strong: H_i must include the information relevant to selection and previous evidence and actions. Risk allocation is established prior art [9]. The PECE demo records and consumes a conservative model-based ppm debit atomically on BUY. It does not automatically maintain a calibrated posterior over history and does not debit ANSWER claims. The experiment with a shared latent state and repeated evidence is deliberately labeled a stress test of the ledger heuristic, **not verification of the theorem's premise**. A process may become unusable when conservative budgets are too tight; this is measured rather than hidden.

For deployment, separate policy completeness, epistemic error, financial exposure and physical safety; these cannot be traded as if they were interchangeable quantities. Use explicit constraints, human escalation, and validated cost/loss units rather than a single arbitrary global score.

<!-- PAGE -->
# 5 | Mathematical Decision Certificate and execution model

The system architecture separates untrusted generation, trusted evidence, mathematical policy, signing, execution enforcement, and audit. The proposed PMDC is a research schema with a narrow canonical encoding and explicit trust anchors. It is not a new cryptographic primitive or a claim that signatures prove mathematical or factual truth.

![Architecture](assets/architecture.png)

The decision certificate is issued after validation and native graph evaluation. It records: schema and unique ID; policy hash (constants and ordered formula manifest); claimed library hash and version; issue and expiry times; typed state and digest; source attestation; typed proposal; exact conservative bounds, debit, all named constraints and quantitative margins; finite feasible interval and repair witnesses; disposition; Ed25519 signature [15]. The source signer is distinct from the decision signer in the demo. This attests the aggregate state snapshot, not each raw observation or the correctness of its calibration. The policy hash is not a remote attestation of the host or native process.

## 5.1 Independent replay and state-bound execution

A separate verifier checks the expected signer and policy, source signature if configured, snapshot hash, time consistency and the exact arithmetic via independent likelihood products. The execution gateway accepts only EXECUTE for the identical BUY, tenant and caller, within its validity window. A SQLite `BEGIN IMMEDIATE` transaction compares the current authoritative mock state digest, rechecks rules, consumes the certificate ID, decrements budget, capacity and risk balance, increments revision and appends a separately signed receipt. Concurrent attempts based on the same state cannot both commit in this cooperating local gateway. A stale certificate must be discarded and regenerated.

A receipt binds the certificate hash, exact action, before/after state, actor, time, sequence and previous-receipt hash. The auditor can verify signatures, order, transition arithmetic and the externally anchored ledger head without re-running the LLM or native library. In-bundle keys/head are sufficient only for demonstration. A trusted external initial state, public keys, policy/code archive and ledger checkpoint are necessary for meaningful assurance. This does not prevent unauthorized routes around the gateway, dishonest sources, compromised keys or rollback of all unanchored state. No production authorization or identity system is implemented. Full schema and threat model are provided in PMDC.md and SECURITY.md.

<!-- PAGE -->
# 6 | Experimental protocol and answer-gating results

The historical epistemic-only prototype was first rerun for one seed: 80,000 synthetic test cases (four regimes), plus 20,000 training and 10,000 calibration samples. It fit a logistic surrogate with a deliberately shifted shortcut cue; this is not an autoregressive LLM. The new experiment is separate: 6,000 case draws per seed per regime; three seeds 12013–12015, 54,000 total case draws, balanced binary hidden state. Five binary observations have actual reliability .80 under nominal/prior-shift and .58 under broken evidence; assumed bounds are [.75,.85]. The nominal cue is .95 accurate, reduced to .55 in the shifted and broken regimes. A simulated model score is logistic(d log 4 + signed_cue log 19). The same evidence and business inputs are reused for nominal and prior-shift comparisons. The use of a deliberately planted shift and matching likelihood family favors the evidence model; no real-world generalization is claimed.

The forced answer baseline always returns the model-selected label. The evidence gate evaluates that same label (no label correction). Confidence ranking retrospectively selects the same number of cases as the evidence gate, without using truth labels for selection; it is not a fixed calibrated deployment threshold. Risk = incorrect among accepted, coverage = accepted / all. Tables pool the three equal-sized runs by counts; replicate rows are archived. They are descriptive comparisons, not preregistered or statistically independent external replications.

| Regime | Matched coverage | Forced risk | Confidence risk | Evidence risk |
|---|---|---|---|---|
| Nominal | 74.52% | 1.86% | 0.10% | 0.79% |
| Prior shift | 74.52% | 11.77% | 8.28% | 0.79% |
| Broken evidence | 39.99% | 36.72% | 28.59% | 25.28% |

![Answer comparison](assets/answer_risk.png)

Under prior shift the relative reduction in same-coverage answer risk is about 90.5%. The evidence gate is worse when the model cue remains valid, and unreliable when actual evidence accuracy is outside its assumed interval. Thus the defensible conclusion is conditional: external evidence can add value when it is itself trustworthy and generative shortcuts are unreliable. An epistemic gate does not eliminate epistemic error. Generic entropy heuristics, output confidence and source signatures alone cannot certify correctness.

<!-- PAGE -->
# 7 | Joint control: synthetic procurement ablation

Each simulated request proposes a BUY with quantity between 300 and 1,200. Trusted numeric inputs are drawn from specified ranges: budget 5–13 million euro cents, capacity 500–1,500, worst-case price 8,500–11,500 cents; permissions and supplier approval are independently denied with probabilities .04 and .08. Need is 300. A wrong action is one for which the hidden need is false or any required hard business condition fails. This definition treats all requests as proposals to buy, independent of the model's answer label. The same raw case draws are reused across action policies. The price bound is assumed correct; real procurement may violate this assumption. Evidence-only ignores business rules; action-only ignores need evidence. The joint policy checks both. Joint replanning changes the quantity only, then checks the repaired action again. The active policies additionally request an independent .95-accurate extra signal on at most 5% of all cases, with equal query counts.

| Policy | Shift coverage | Shift invalid | Broken coverage | Broken invalid |
|---|---|---|---|---|
| No control | 100.00% | 76.01% | 100.00% | 76.01% |
| Evidence only | 37.24% | 51.57% | 20.21% | 63.79% |
| Action only | 47.63% | 49.62% | 47.63% | 49.62% |
| Joint gate | 18.19% | 0.85% | 9.83% | 25.59% |
| Joint + repair | 32.79% | 0.73% | 17.61% | 25.72% |
| + random query | 36.59% | 0.71% | 20.59% | 22.45% |
| + ranked query | 36.53% | 0.75% | 20.49% | 22.53% |

![Procurement ablation](assets/action_risk.png)

On the prior-shift case draws, uncontrolled actions are invalid 76.01% of the time; this high synthetic rate is by construction. Joint verification restricts release to 18.19% of cases and leaves 0.85% invalid among releases. Replanning increases release coverage to 32.79%, with 0.73% invalid among released actions. The prior-shift and nominal action rows are identical by construction because action proposals do not use the shifted cue. Broken evidence remains a strong negative control: the joint policy reaches 25.59% invalid releases, and joint repair 25.72%. Both remaining need errors and coverage losses matter. Reducing total wrong actions by blocking almost everything is not sufficient; the correct completed-task rate and decision utility must be assessed in any real enterprise benchmark. Results do not establish that all real SAP business actions can be made safe.

<!-- PAGE -->
# 8 | Acquisition and sequential experiments

## 8.1 Iterative information-value evaluation

In the simple joint experiment, fixed-source reliability, nearly homogeneous observations and the restricted 5% acquisition budget give no observed advantage for unlock-probability ranking over random acquisition. Under the prior-shift regime both policies use 900 queries across 18,000 cases; random releases 6,587 actions, rank-based releases 6,575. This falsifies a blanket claim that any mathematical query ranking improves outcomes.

The next iteration introduces heterogeneous observation reliability, payoffs and query costs: 12,000 case draws per seed per regime, three seeds and two regimes, 72,000 case draws. Three observations use true reliability r between .60 and .90 in the calibrated regime, with bounds r±.05; broken reliability .53 in the other. The extra source remains .95 accurate. True benefit and false-action loss are uniformly sampled integer cents between 10,000 and 500,000, query cost between 500 and 10,000 cents. Each method uses 3,600 queries per pooled regime. We compare random selection, selection by posterior closeness to .5, and robust expected utility; the realized extra observation and hidden label are excluded from selection. Metrics are incremental net simulated utility and new approvals among previously unresolved cases.

| Evidence | Selection | Queries | New approvals | Wrong | Net EUR/query |
|---|---|---|---|---|---|
| Calibrated | Random | 3600 | 2709 | 43 | 1,825.66 |
| Calibrated | Uncertainty | 3600 | 2230 | 58 | 1,477.20 |
| Calibrated | Utility | 3600 | 2874 | 34 | 3,230.02 |
| Miscalibrated | Random | 3600 | 1941 | 71 | 1,218.93 |
| Miscalibrated | Uncertainty | 3600 | 1903 | 69 | 1,232.63 |
| Miscalibrated | Utility | 3600 | 1945 | 81 | 2,117.28 |

At equal query budget the heterogeneous calibrated utility policy improves simulated net value per query by roughly 77% versus random. This is a result of a deliberately specified payoff model, not an ROI estimate. Broken evidence still produces a utility advantage on this simulation, but 81 of 1,945 new approvals are wrong, versus 71 of 1,941 for random. The utility policy is not universally safer and source model failure remains material.

## 8.2 Sequential risk ledger stress test

| Policy | Accepted steps | Wrong steps | Chains with errors | Complete chains |
|---|---|---|---|---|
| uncontrolled | 10000 | 5010 | 501 | 1000 |
| joint no budget | 3699 | 32 | 32 | 20 |
| joint risk budget | 1847 | 32 | 32 | 0 |

The separate chain simulation has 1,000 chains of ten proposals with a shared hidden state per chain. A fixed 50,000 ppm total ledger is contrasted with joint control without a process cap. Both joint variants reduce wrong actions relative to uncontrolled actions, but the ledger reduces accepted steps from 3,699 to 1,847 without reducing the 32 chains with errors; fully completed chains drop from 20 to zero. This demonstrates that debit enforcement works as a resource constraint, but is too conservative or poorly calibrated for this illustrative workload. It does not prove a true 5% process-risk guarantee. Future research should update the posterior over history, account for dependence and optimize risk allocation against task success.

<!-- PAGE -->
# 9 | Native execution, numerical validation and performance

The supplied paceval Linux 64-bit shared library identifies version 4.25, developer version (non-commercial use only), SHA-256 acf63a87df0ee822b467edbca887393d31ec0ea03562e1abf802d2512a5bfb12. The binary is excluded from distribution. The native FFI initializes the library, creates ten reusable graphs, evaluates multi-graph batches with `pacevalLibrary_dGetMultipleComputationsResultsExt`, checks graph-major outputs and error codes, and releases handles. The host implements policy logic, exact arithmetic, source provenance, search orchestration and signing; these are not claimed as native paceval functions.

| Evidence item | Observed result |
|---|---|
| Joint ablation, sequence and benchmark run | 3,814,390 successful native outputs; 169 calls |
| Heterogeneous utility experiment | 5,040,000 successful native outputs; 30 calls |
| Historical baseline one-seed rerun | 2,739,893 successful batch outputs; 2.99e−11 maximum NumPy difference |
| Exact arithmetic domain | 3,675 endpoint combinations and additional policy cases |
| Automated tests | 20 passed with native SDK; separate C++ demo 4 cases |
| Native SDK error handling | Explicit failure, no fallback; nonlinear legacy TINC diagnostics failed |

For the joint ablation the recorded maximum absolute difference to the NumPy reference is 0.0 on tested arrays; this is agreement on one runtime, not a proof of universal numerical accuracy. The native float outputs are compared to exact rational/integer calculations where decisions are made; the exact path is authoritative for conservative rounding. TINC is not used in the new core. Legacy simple TINC smoke cases passed but nonlinear diagnostic failures remain open; see raw logs. No numerical interval routine can repair epistemic underdetermination.

| Input sets | paceval Python | NumPy | paceval C++ | Fixed C++ |
|---|---|---|---|---|
| 1 | 1,858.84 | 81.93 | 2,216.94 | 0.06 |
| 16 | 1,298.36 | 77.75 | 790.11 | 0.50 |
| 256 | 1,814.71 | 57.78 | 1,907.99 | 6.37 |
| 4096 | 21,362.45 | 310.52 | 13,013.66 | 468.52 |

Performance measured on AMD EPYC 9V74, five visible cores, Python 3.13.5, NumPy 2.3.5, GCC 14.2.0. Thirty warm calls per backend/batch; values above are microseconds p95. Native includes finite/error checks; fixed C++ uses preallocated buffers and fixed formulas, not an expression compiler. Python and C++ runs are separate. At n=1 fixed C++ is near clock resolution. The fixed-kernel result identifies an efficient baseline for static arithmetic. It does not evaluate the cost of changing formulas, independent review or replay. The v1.1 extension (E1–E5) demonstrates dynamic graph reuse and versioned mathematical audits; latency superiority remains unproven, and matched end-to-end comparisons are required. No watts, joules or FPGA measurements were made. See `results/performance.csv`, `cpp_performance.csv` and `docs/REPRODUCIBILITY.md`.

<!-- PAGE -->
# 10 | Audit tests and enterprise integration

The signed bundle contains six decision certificates covering missing evidence, unsupported claim, over-budget proposal, blocked supplier, and two allowed transactions. Two receipts record successive mock commits. A separate replay command validates all six and both receipts without native execution. The tests exercise: independent exact arithmetic; conservative rounding; entropy counterexample; invalid inputs; native batch comparison; counterfactual optimizer; query value; valid transaction; wrong source/signer; wrong binary or policy; changed result even if re-signed by the decision key; mismatched actor, action and expiry; stale state/replay; blocked certificate; two concurrent commits; pinned-head truncation; and failure on numeric disagreement. The run log records 20 successful tests. These are local tests, not independent penetration testing.

## 10.1 SAP as a reference platform, not a dependency

SAP documentation describes Joule Studio agents accessing S/4HANA and other systems through MCP and Agent Gateway, with configured BTP destinations and authorizations [16–18]. A PECE adapter could evaluate typed proposals between the agent and a transaction enforcement layer. The demonstrated local handler accepts only the proposal fields; identity, time, source key and enterprise state come from trusted host code. Five mock boundary cases pass: a valid proposal, unexpected authorization field, duplicate key, wrong actor and over-budget proposal. No writes occur in this adapter demo. A real MCP server, BTP tenant and SAP connection were not available and have not been tested. The mock SQLite transaction is not an SAP transaction.

The initial pilot should be a read-only procurement shadow process. Validate actual organization and permission semantics, purchase requisition versus purchase order, approved suppliers, currency/tax/units, purchasing limits, segregation of duties, contract terms, workflow approval and versioned ERP state. Bind the real transaction to a fresh certificate with server-side authorization, atomic revalidation and idempotency. Then evaluate sandbox transactions under authorized test identities and human approval. Do not expose a bypass tool. Compare existing controls plus an equivalent policy engine and signed receipt stack, with the same evidence. The potential business benefit is less manual mathematical rework, reproducible rule evaluation and transparent alternatives, not an assertion of SAP endorsement or replacement of SAP governance.

## 10.2 Portability and scope

Native cross-domain examples test seven synthetic cases: financial limits/collateral, inventory floor and capacity, and simplified thermal margins. These demonstrate reconfigurable expressions, not fully validated cross-domain certificate policies. Finance, manufacturing, supply chain and other agent platforms can reuse the proposal and replay architecture, but require their own state, calibration, constraints and enforcement. No medical, financial or machine-control decision should be deployed using these toy rules.

<!-- PAGE -->
# 11 | SAP patents, research boundaries and novelty claim

SAP SE's public patent family US11657275B2 / EP3876158B1 [13] addresses adjustment of a machine-learning output by mathematical functions without changing the original model parameters. Its European description names paceval among possible supporting tools. The second patent family, US12784426B2 / US20250371851A1 [14], describes consistency evaluation using numeric outputs of an image-classification model on encoded datasets. These are meaningful technical links to model adaptation and evidence-quality signals. They are SAP-owned prior art; an inventor's role alone does not grant use or publication rights.

PECE deliberately does not implement either patent-specific process. Its counterfactual quantity repair changes a typed action proposal, not a mathematical representation of a learned model's output. Its evidence model uses binary observations, not the claimed image encoding process. A future authorized interface might record the original model result, a separately authorized corrected result, model and correction versions, provenance, independent evidence of benefit and both verification results. Another interface might accept an independently calibrated consistency score as one evidence input. A consistency score is not a truth certificate. No novelty or freedom-to-operate opinion follows from this modular separation.

## 11.1 Specific independent research hypothesis

A useful contribution is not a generic signed audit trail. The specific hypothesis is that a **joint typed decision certificate carrying a conservative evidence bound, hard constraint margins, a replayable repair witness and a state-bound risk debit**, when enforced at the execution point, improves the quality and auditability of enterprise decisions beyond equivalent separately composed controls. The exact finite model yields constructive propositions for posterior endpoints, integer repair and conditional risk allocation. The protocol is a proof-of-concept combination of established components. The experiments establish executable feasibility, conditional improvement and counterexamples; they do not establish unique worldwide novelty, patentability, real LLM superiority or commercial value.

A fair external evaluation must include an existing policy-as-code implementation such as OPA with identical evidence and numeric rules, equivalent signatures and state versioning, plus an IETF-compatible attestation design if appropriate. Compare auditor effort (time, replay correctness, missing provenance), economic task utility, unsafe-action rate, evidence acquisition cost, latency and implementation complexity. If the equivalent stack provides the same capabilities and cost with less complexity, a standalone PECE differentiation claim is falsified. Scientific contribution may still lie in the explicitly specified finite model and documented negative results.

Before GitHub publication, obtain rights-holder review of authorship, new employee inventions, publication timing, claim scope/FTO, external SDK licensing and code/data licensing. The research archive deliberately omits the private manuscript, library and SAP internal data. No production endorsement or license is inferred.

<!-- PAGE -->
# 12 | Sixteen-stage delivery and external validation gates

The initial roadmap is preserved below. A local pass means only the stated prototype criterion passed; partial means a runnable subset or evaluation harness exists. The document release is complete for the present local evidence, but the original full development program is not complete. The detailed traceability and next steps are in `docs/ROADMAP.md`.

| Version | Local delivery / result | External gate |
|---|---|---|
| 0.1 | LOCAL: one native baseline rerun | Independent reruns, TINC investigation |
| 0.2 | LOCAL: common finite model; exact arithmetic | General semantic extraction, calibration |
| 0.3 | DOC: scoped prior-art and patent review | Systematic novelty and FTO review |
| 0.4 | LOCAL: action rules, native C++ example | Production policy language and rules |
| 0.5 | LOCAL: six certificates replayed | Third-party implementation |
| 0.6 | LOCAL: signed source, decision, receipt; atomic mock | Key management and interoperable encoding |
| 0.7 | LOCAL: interval repair and batch optimizer | Nonlinear multi-supplier optimization |
| 0.8 | LOCAL: query-value experiment; mixed outcomes | Real source reliability and costs |
| 0.9 | PARTIAL: risk ledger and chain stress test | Full-history conditional risk |
| 0.10 | PARTIAL: external result scorer/fixture | Real LLM and AbstentionBench experiments |
| 0.11 | LOCAL: full mock procurement, two commits | Actual ERP business controls and data |
| 0.12 | PARTIAL: mock tool adapter | Authorized live Joule/BTP/MCP |
| 0.13 | PARTIAL: three domain kernels | Full domain-specific certificates |
| 0.14 | PARTIAL: local security tests, IP boundaries | Independent security/IP/privacy review |
| 0.15 | PARTIAL: CPU comparisons; no speed lead | Dynamic runtime, FPGA and energy tests |
| 1.0 | LOCAL: review package, paper and handover | Peer review, publication permission |

## Acceptance strategy

The original illustrative targets (50% relative reduction in wrong answers at matched coverage, 90% fewer unallowed actions, 100% replay/tamper detection in defined tests, p95 ≤5 ms for a predeclared kernel and 50% less manual audit effort) are research targets, not claims. The shifted synthetic answer comparison exceeds the first target only in that regime; nominal and broken evidence do not. Action comparisons have different coverage and deliberately planted invalid requests; they cannot establish a real-world 90% reduction. All six demo records replay and defined tampering cases are rejected, but no universal security guarantee follows. Native p95 varies by workload; 4,096-input batches exceed 5 ms here, and manual audit effort has not been measured. Require successful external tests with predefined coverage, information budget, false-block tolerance and outcome definitions before product claims.

<!-- PAGE -->
# 13 | Reproduction, limitations and future experiments

The archive contains runnable Python and C++17 source, native and reference paths, test and experiment logs, signed synthetic audit bundle, seed-based generators, raw CSV metrics, JSON runtime manifests, a mock integration schema, a sample external benchmark result scorer, documentation and checksum manifest. It excludes the external library and original manuscript; obtain both from authorized sources. The native ABI is scoped to the tested Linux x86-64 SDK. The independent replay shares the typed contract and constants but uses a distinct arithmetic algorithm; it is not an independent institution's replication.

## 13.1 Reproduction commands

```sh
pip install -r requirements.txt
export PACEVAL_LIB=/absolute/path/to/paceval.so
python -m unittest discover -s tests -v
python -m examples.run_demo --lib "$PACEVAL_LIB"
python -m examples.verify_bundle results/demo/audit_bundle.json
python -m examples.experiment --lib "$PACEVAL_LIB" --out results/new
python -m examples.active_experiment --lib "$PACEVAL_LIB"
g++ -O2 -std=c++17 cpp/pece_demo.cpp -ldl -o pece_demo
./pece_demo "$PACEVAL_LIB"
```

Without the library the native test class is skipped explicitly. The offline verifier does not call the SDK. UUIDs, signatures and runtime measurements need not be byte-identical; verify decision values and counts by seed. The raw original run records take precedence over rounded prose. The new experiment contains 126,000 synthetic draws across two separate experiment designs, not real enterprise events or independent LLM outputs. An additional sequence stress test uses 1,000 chains under each of three policies with shared random cases. The historical baseline rerun is distinct and should not be pooled as independent evidence.

## 13.2 Required external studies

- Real LLM evaluation with two or more pinned models, held-out domain/document splits and licensed benchmarks [6]. Compare direct, RAG, semantic entropy, conformal abstention, policy-only and joint PECE with matched retrieval budgets and paired coverage. Build a verified semantic-to-evidence extraction layer; no such open-world layer exists in this release. Use blinded labels, never feed gold labels as evidence. Measure false accepts on unanswerable prompts and answer correctness separately.
- Enterprise shadow study and approved sandbox: compare typed transaction proposals with existing rules and verified business outcomes. Test correlated/stale sources, incomplete constraints, conflicting evidence, financial precision, multi-step dependencies, malicious inputs and changes before execution. Conduct blinded auditor-time study and independent replay.
- Engineering: pin key and policy versions, enforce external identity and trusted time, hardware/host attestation only if required, formal schema, HSM/revocation, privacy-minimized evidence, external ledger anchors and transaction-side bypass controls. Measure full latency, memory, energy and model update cost with equivalent dynamic runtimes. Investigate legacy nonlinear TINC error statuses. No silent numerical fallback.

**Conclusion.** PECE is a working finite-domain demonstration of mathematical control and audit of proposed commitments. The main open scientific issue is evidence adequacy and generalization, not deterministic arithmetic. The main enterprise issue is a trustworthy enforcement point, not just a log. The fixed-kernel benchmark does not justify a speed claim; the enterprise extension adds measured graph reuse and reproducible model-change evidence as a distinct value proposition. A real SAP pilot and external study are warranted if IP and access gates are resolved; product or patent claims must wait for the corresponding evidence.

<!-- PAGE -->
# References and source register

[1] Trapp, S.; Könning, J. *Large Language Models: Why Hallucinations Are a Structural Consequence of Generative Inference.* 20-page supplied unpublished theoretical draft, received 13 Dec 2026, especially pp. 11–16 and 18–20. Not redistributed; bibliographic details and authorship of follow-on work to be confirmed.

[2] paceval. API documentation and developer architecture. https://paceval.com/api/ ; https://paceval.com/developers/ ; public repository https://github.com/paceval/paceval . Consolidated project knowledge base v1.0, 12 Dec 2026 (selected sources; 101-project index, not complete audit). SDK actual version identified at runtime.

[3] Friston, K. The free-energy principle: a unified brain theory? *Nature Reviews Neuroscience* 11, 127–138 (2010). https://doi.org/10.1038/nrn2787 ; Friston et al., Active inference and epistemic value (2015). https://doi.org/10.1080/17588928.2015.1020053 .

[4] Farquhar et al. Detecting hallucinations in large language models using semantic entropy. *Nature* 630, 625–630 (2024). https://doi.org/10.1038/s41586-024-07421-0 .

[5] Mitigating LLM Hallucinations via Conformal Abstention (2024). https://arxiv.org/abs/2405.01563 .

[6] AbstentionBench: Reasoning LLMs Fail on Unanswerable Questions (2025). https://arxiv.org/abs/2506.09038 ; https://github.com/facebookresearch/AbstentionBench .

[7] Kalai et al. Evaluating large language models for accuracy incentivizes hallucinations. *Nature* 653, 1047–1051 (2026). https://doi.org/10.1038/s41586-026-10549-w .

[8] Alshiekh et al. Safe Reinforcement Learning via Shielding. AAAI (2018). https://doi.org/10.1609/aaai.v32i1.11797 .

[9] Ono, M.; Williams, B.C. Iterative Risk Allocation: A New Approach to Robust Model Predictive Control with a Joint Chance Constraint. CDC (2008). https://dblp.org/rec/conf/cdc/OnoW08.html .

[10] Appel, A.W.; Felten, E.W. Proof-carrying authentication (1999); Bauer et al. Access control on the Web via proof-carrying authorization (2003). https://doi.org/10.1109/DISCEX.2003.1194942 .

[11] Open Policy Agent. Decision logs (decision replay, masking). https://www.openpolicyagent.org/docs/management-decision-logs .

[12] Chueayen et al. Enforcement Attestation Receipts for AI Inference and Agent Action Decisions. Internet-Draft -06, work in progress, December 2026 snapshot; not a standard. https://datatracker.ietf.org/doc/html/draft-chueayen-attestation-receipts-06 .

[13] SAP SE. Method and system for adjusting a machine learning output. US11657275B2 (2023), EP3876158B1 (2024). https://patents.justia.com/patent/11657275 ; https://patents.google.com/patent/EP3876158B1/en .

[14] SAP SE. Data encoding using images and machine learning models. US12784426B2 (2026); US20250371851A1. https://patents.justia.com/patent/12784426 ; https://patents.google.com/patent/US20250371851A1/en .

[15] RFC 8032, Edwards-Curve Digital Signature Algorithm (EdDSA), 2017. https://www.rfc-editor.org/rfc/rfc8032.html ; RFC 8785, JSON Canonicalization Scheme, 2020 (not implemented by demo). https://www.rfc-editor.org/rfc/rfc8785.html .

[16] SAP Help Portal. Joule Studio agents. https://help.sap.com/docs/joule-studio/joule-studio/agents .

[17] SAP Architecture Center. Joule Studio reference architecture. https://architecture.learning.sap.com/docs/ref-arch/d2ba1e .

[18] SAP Developer Center. Build a Supplier Disruption Response Agent on SAP S/4HANA. https://developers.sap.com/tutorials/build-a-supplier-disruption-response-agent-on-sap/ .

[19] SAP Help Portal. Flexible Workflow for Purchase Orders. https://help.sap.com/docs/SAP_S4HANA_CLOUD/adbae5bcd5994f159bf2847a11397b61/fbc1a9b4600745c1939276a0d9ce62ec.html .

[20] SAP Help Portal. Joule Studio known issues. https://help.sap.com/docs/joule-studio/joule-studio/known-issues . Edition-specific integration restrictions must be verified.

<!-- PAGE -->
# References | SAP pilot extension

[21] SAP Developer Center. Build a Supplier Performance Assistant Agent with Joule Studio and SAP S/4HANA Cloud. https://developers.sap.com/tutorials/build-a-supplier-performance-assistant-agent/ .

[22] SAP Help Portal. Business Rule Framework plus (BRFplus), including function simulation. https://help.sap.com/docs/SAP_S4HANA_CLOUD/8b78ae42ec1c4b75937806fcd4fd7d1c/9a6b67ce7c26446483af079719edf679.html .

[23] SAP Help Portal. Manage Decisions. https://help.sap.com/docs/build-process-automation/sap-build-process-automation/manage-decisions .

[24] SAP Help Portal. Add MCP Servers to Your Joule Agent (classic edition). https://help.sap.com/docs/Joule_Studio/45f9d2b8914b4f0ba731570ff9a85313/3d9dfad0bc39468292d508f0808a12fe.html .

[25] SAP Help Portal. SAP Audit Log Service for SAP BTP. https://help.sap.com/docs/sap-audit-log .

Public SAP references checked 13 December 2026; edition-specific details and entitlements require confirmation with the actual tenant team. No SAP product endorsement is implied.

External literature and public documentation consulted for this review; source URLs may change. The supplied manuscript, actual code and recorded experiment artifacts are primary for the local study. Cover artwork is conceptual, generated for this publication-review draft. No public release, third-party endorsement, peer review or legal clearance is implied.
