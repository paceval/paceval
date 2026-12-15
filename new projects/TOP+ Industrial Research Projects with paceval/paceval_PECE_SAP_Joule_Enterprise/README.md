# paceval PECE | Auditable Mathematical Policy Decisions for SAP Joule Research

![Conceptual SAP-oriented procurement, versioned mathematical policies and a human review desk](figures/cover_sap_policy_v13.png)

*Original SAP-inspired **concept illustration**, not a screenshot of a deployed SAP application, SAP's official UI, an actual procurement approval or an endorsement by SAP.*

**Research release V1.3 | 14 December 2026 | Full PECE V1.2 codebase preserved | English | Original paceval Mathematical Engine**

**Research-only.** PECE is not connected to an SAP tenant, not a released Joule tool, not an authorized SAP purchase mechanism, not a compliance certification, and not an autonomous procurement controller. No real supplier or personal data, live ERP transaction, production license or external SAP endorsement is present. Public release requires ownership, SAP-related IP/employee-invention and licensing review; the proprietary paceval developer library is not redistributed.

**[English research whitepaper (PDF)](paceval_PECE_SAP_Joule_Enterprise_Whitepaper_EN.pdf)** · **[Full existing PECE engine](src/pece/)** · **[New supplier shadow study](src/examples/supplier_shadow_v13.py)** · **[Original 129-rule packs](data/policies/)** · **[Executed evidence](results/sap_shadow_v13/report.json)** · **[Automated tests](validation/)**

## 1. Concrete SAP business question

A procurement agent can retrieve a buyer's request, identify supplier disruption concerns and recommend an action in natural language. The critical question is what happens when **the quantitative corporate policy changes**, evidence is missing, or an alternate quantity or supplier appears attractive. A trusted business owner, not the agent, must control rule versions, input provenance, quantitative units and approvals. The proposed PECE boundary evaluates the explicit policy and returns a traceable **human-review dossier** rather than issuing an order.

The local research design connects four independently testable functions:

1. **Epistemic sufficiency:** A PECE commitment gate distinguishes an LLM's assertion from an independently supported fact and can abstain. Its mathematical evidence model is conditional on source assumptions and is not a universal hallucination detector.
2. **Versioned mathematical rules:** A set of **129 text expressions per policy revision** computes cost, stock, exposure, emissions and minimum quantity margins from a strictly typed integer snapshot, using persistent original paceval graphs.
3. **Counterfactual repair:** All integers in the eligible quantity range are checked, and the maximum acceptable quantity is reconstructed independently. A feasible *mathematical* quantity is not a business authorization.
4. **Auditable review:** A signed source, policy assessment and decision record can be replayed against trusted, externally pinned versions and keys. The local demo packages public keys with certificates for convenience; **this alone is not independent enterprise trust**.

The following supplied v1.2 assets have been preserved: epistemic core, PMDC signing and replay, atomic local SQLite transaction and review demonstrations, 129-rule policy versions, graph cache, affine repair, previous numeric evidence, 16-stage roadmap and original English whitepaper. The new V1.3 work adds a further **six-supplier synthetic shadow study**, strict input contract, full-range exact/native checking and targeted fail-closed regression tests.

![Research architecture diagram of the proposed read-only SAP/Joule integration](figures/architecture_v13.png)

*The diagram is a planned integration boundary, not evidence that an SAP gateway, Joule agent or ERP workflow has been deployed.*

## 2. Current SAP landscape and defensible distinction

SAP currently documents supplier performance and supplier disruption Joule Studio agents, including approved alternative recommendation based on S/4HANA data. A real integration may require a compatible Joule edition, SAP BTP destination, Agent Gateway or approved middleware; availability and permissions are tenant-specific. SAP's own **BRFplus** already includes formula expressions and simulation, and **SAP Build Process Automation** has task and decision integration. Therefore "textual rules in SAP" is **not** an exclusive paceval innovation.

The testable difference is whether **a combined, version-bound and independently replayable *mathematical decision dossier*** improves correctness, governance, review effort or alternative usefulness compared with SAP-native or equally equipped baselines using the same evidence and human approvals. Public source research and implementation assumptions are in [SAP source review](docs/SAP_RESEARCH_20261214.md). No comparison of actual SAP solutions has yet been executed.

- [SAP Joule Studio Supplier Performance Assistant tutorial](https://developers.sap.com/tutorials/build-a-supplier-performance-assistant-agent/)
- [SAP Supplier Disruption Response Agent tutorial](https://developers.sap.com/tutorials/build-a-supplier-disruption-response-agent-on-sap/)
- [SAP Joule Studio Agents: system and gateway prerequisites](https://help.sap.com/docs/joule-studio/joule-studio/agents?version=CLOUD)
- [SAP MCP gateway and SAP architecture guidance](https://architecture.learning.sap.com/docs/ref-arch/137800)
- [SAP BRFplus: formula expressions](https://help.sap.com/docs/SAP_S4HANA_CLOUD/60a09f68f2444ceca31dcac2e7017945/1ec8c456e9824d89aac2707d65759ddd.html)
- [SAP Build Process Automation APIs](https://help.sap.com/docs/build-process-automation/sap-build-process-automation/using-sap-build-process-automation-apis)

## 3. Mathematical models and division of work

Define a validated snapshot with integer quantity `q` (items), unit price `price` (EUR cents/item), budget `budget` (EUR cents), on-hand `stock`, site capacity `capacity`, current exposure `exposure`, exposure ceiling `riskcap`, illustrative emissions `carbon` (g CO2e/item) and cap `carboncap` (g CO2e), and minimum `need` (items). One illustrative rule in policy version 3 is:

```math
m_{\mathrm{carbon},v3}(q)
=\mathrm{carboncap}-q(\mathrm{carbon}+93)\;\mathrm{gCO_{2}e}.
```

The coefficients are *synthetic scenario adjustments*, not extracted SAP business rules or physical measurements. The policy's binary criterion for rule `i` is `m_i(q) >= 0`. Its aggregate quantitative eligibility is:

```math
\mathrm{Eligible}(q)=\bigwedge_{i=1}^{129}\left[m_i(q)\geq 0\right].
```

For the fully enumerated integer range `1 <= q <= q_requested`, the proposed **largest feasible quantity** is:

```math
q^*=\max\{q\in\mathbb Z:1\leq q\leq q_{\mathrm{requested}},\;m_i(q)\geq0\ \forall i\}.
```

If no integer satisfies the full policy, the answer is **no feasible quantity**, not zero items or an invented workaround. The independent Python integer reference checks all supported expressions (bounded `+`, `-`, `*`, no division) and every examined quantity; the actual original paceval batch results must agree exactly with this oracle. **No floating-point comparison is used to establish a cryptocurrency, accounting or cryptographic authorization.** The host remains responsible for source verification, unit validation, signing authority and ERP access. The original PECE source also contains an epistemic support model, typed PMDC, signed receipts and a separate atomic SQLite demonstration.

**Specific historical v1.2 example:** For the same synthetic snapshot `carboncap=239683`, `carbon=329` and `q=613`, policy v1 uses `(carbon+62)` and yields margin `0`. Policy v3 uses `(carbon+93)` and yields `-19003` g CO2e. Under v3, `q=567` yields `+409`; `q=568` yields `-13`. The prior signed local review bundle was independently replayed. Although the old internal PMDC can contain `EXECUTE`, the joint outcome is **`SUBMITTED_FOR_HUMAN_REVIEW_NOT_PURCHASE`**, not a transaction.

![Carbon constraint changes its maximum eligible quantity](figures/carbon_formula_boundary_v13.png)

## 4. Reproduced v1.2 baseline and new v1.3 native experiment

**Full v1.2 source was uploaded and retained**, rather than replacing it with a smaller, separately rewritten numerical example. The local V1.3 run used the same user-supplied original Linux x86-64 paceval library with SHA-256 `acf63a87df0ee822b467edbca887393d31ec0ea03562e1abf802d2512a5bfb12` and version string **4.25 Developer**. The first 30 native-dependent and independent tests were rerun successfully. V1.3 extends them to **35 of 35** passing tests.

| Verification item | Actual local status |
|---|---:|
| Original V1.2 automated tests with original SDK | **30/30 PASS** |
| Full relocated V1.3 test suite with original SDK | **35/35 PASS, no skips** |
| Mathematical rules in each unchanged V1.2 policy pack | **129** |
| Rule texts modified between policy V1 and V3 | **63** |
| Unique persistent paceval graph objects created in new local study | **214** |
| Graph results actually evaluated by original SDK in new study | **395,772** |
| Results equal to independent integer references | **395,772/395,772** |
| Signed *demo-only* supplier dossiers independently replayed | **5/5** |
| Actual SAP tenant, production Joule calls or real customer suppliers | **None** |

The **original complete V1.2 enterprise experiment was also independently rerun** from the relocated source: 6,419,685 policy and finite repair-scan outputs, 8,454,144 graph-cache/rollback outputs and 4,144,125 exact boundary-repair outputs, totaling **19,017,954** graph results including repeated evaluations. All independent arithmetic and rollback checks passed. This full rerun is documented in [`results/native_reproduction_20261214/rerun_summary.json`](results/native_reproduction_20261214/rerun_summary.json) and execution logs. The 395,772 results of the **new** supplier-study are separate and must not be added without labeling. These results prove no performance advantage.

### New supplier stress study (all scenarios synthetic)

The newly executed V1.3 study considers five hypothetical supplier attribute variants plus one deliberately incomplete record under **exactly the same V3 policy**. Input differences such as price, emissions or inventory are fixed in the *trusted host fixture*, never supplied as untrusted agent instructions.

![Maximum eligible quantity by synthetic supplier scenario](figures/supplier_options_v13.png)

| Model candidate | Maximum quantitative quantity | Result |
|---|---:|---|
| Incumbent | 567 items | Eligible for **human review** |
| Lower-carbon alternative | 600 items | Eligible for **human review** |
| Balanced cost/carbon alternative | 610 items | Eligible for **human review** |
| Lower-price, higher-carbon alternative | 486 items | Eligible for **human review** |
| Low-inventory alternative | None | No feasible quantity in examined range |
| Missing verified supplier attributes | Not evaluated | BLOCK: source evidence absent |

*These are mathematical scenario comparisons only.* They do not prove an alternative is approved in SAP supplier master data, available to ship, contractually eligible, qualitatively acceptable, or appropriate for a specific requisition. Some reductions would fall short of demand. A buyer must resolve remaining needs, source status, total business impact and authorization.

![Impact of policy revision on the identical 613-item proposal](figures/policy_revision_impact_v13.png)

## 5. Compact GitHub layout

```text
paceval_PECE_SAP_Joule_Enterprise/
├── README.md
├── paceval_PECE_SAP_Joule_Enterprise_Whitepaper_EN.pdf
├── data/           # V1.2 policy JSON, original pilot contract and historical models
├── docs/           # Full V1.2 research sources, SAP references and V1.3 analysis
├── figures/        # SAP-style cover and figures from actually computed V1.3 data
├── results/        # All original V1.2 results plus new V1.3 raw evidence
├── scripts/        # Build, analysis, test, re-run and document commands
├── src/            # Full original PECE source + the supplier shadow extension
└── validation/     # Complete V1.2 regression suite plus V1.3 tests
```

The original Python packages `pece`, `examples`, `adapters` and C++ examples are in `src/`. The math policies are in `data/policies/`; scripts have been updated to load them without creating or changing rules at publication time. The historical research PDF and editable source remain in `docs/`.

## 6. Reproduction on Linux x86-64

No proprietary paceval library or SAP credentials are in the package. Obtain a licensed original SDK separately; the tested 4.25 developer edition is a **non-commercial** library and is not automatic permission for an SAP enterprise pilot. Install Python dependencies from `src/requirements.txt` and export an explicit library path.

```bash
cd paceval_PECE_SAP_Joule_Enterprise
python3 -m pip install -r src/requirements.txt
export PACEVAL_LIB=/absolute/path/libpaceval_linux_sharedLIB.so

# Full relocated native regression suite and the new published study.
bash scripts/run_shadow_study.sh results/sap_shadow_rerun

# Optional: replay the archived signed V1.2 dossier (demo trust only).
PYTHONPATH=src python3 -m examples.sap_pilot_dossier \
  results/sap_pilot/joint_review_bundle.json --demo \
  --out results/sap_shadow_rerun/original_review_replay.json

# Optional, larger original 129-rule enterprise study, separate output folder.
# Makes new arrays and JSON records; never silently overwrites archived evidence.
bash scripts/run_enterprise.sh results/enterprise_rerun
```

GitHub CI runs the exact/reference tests without the proprietary `.so`; SDK-dependent tests explicitly skip in that environment. The **35/35 native test count** refers only to the actual local run with the licensed `.so`, not CI. See [`results/sap_shadow_v13/native_tests.log`](results/sap_shadow_v13/native_tests.log), [`results/sap_shadow_v13/shadow_study.log`](results/sap_shadow_v13/shadow_study.log) and [`results/sap_shadow_v13/signed_shadow_bundle_DEMO_ONLY.json`](results/sap_shadow_v13/signed_shadow_bundle_DEMO_ONLY.json). The latter includes a demonstration public key and is **not** an independently trusted audit anchor.

## 7. Recommended six-week evaluation with SAP stakeholders (proposal only)

A credible next study would use an approved **read-only** extraction or sandbox integration for a single-line purchasing context, then compare three equivalent workflows: an existing SAP rules/workflow baseline, an SAP-native or equivalent dynamic rules plus signed replay implementation, and PECE supplied the same data and human approvals. Pre-register source freshness, policy changes, output error taxonomy, reviewer correctness, useful repair, trust-anchor handling and p95 end-to-end turnaround. Include intentionally stale, cross-tenant, unsigned, missing, contradictory and false source cases. No order creation or autonomous rule activation is part of the pilot.

The full v1.2 six-week protocol and trust boundaries are preserved in [`docs/SAP_JOULE_PILOT.md`](docs/SAP_JOULE_PILOT.md), [`docs/IP_AND_SAP.md`](docs/IP_AND_SAP.md) and [`docs/SECURITY.md`](docs/SECURITY.md). Additional actionable steps appear in [`docs/SAP_SHADOW_V13_TECHNICAL.md`](docs/SAP_SHADOW_V13_TECHNICAL.md).

**Scientific stop condition:** If the same SAP-native controls and identical evidence, audit and repair functionality achieve equal or better reviewer correctness and lifecycle cost with less complexity, then the hypothesized additional PECE value in that environment has not been established. The local synthetic demonstration proves defined calculation and integrity properties, **not** broader factual correctness, legal compliance, SAP integration, security certification or commercial superiority.
