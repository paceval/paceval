# V1.3 synthetic supplier-disruption shadow study: technical protocol and provenance

**EXECUTED:** Original paceval developer library 4.25 Linux x86-64, SHA-256 `acf63a87df0ee822b467edbca887393d31ec0ea03562e1abf802d2512a5bfb12`. Exact independent Python integer oracle for all examined values, as well as native batch graph evaluation. Full native test suite 35/35 pass. A separate SAP tenant integration, real LLM agent, true SAP supplier master record or real reviewer study was **not** executed.

- Source: originally signed local V1.2 `results/enterprise/joint_review_bundle.json`, independent source/dossier replay preserved. The new synthetic scenario variants are explicitly introduced as extra research assumptions.
- Rules: 3 unchanged policy JSON packs, 129 per pack, 63 modified text expressions V1 to V3. Strict integer `+,-,*` grammar; all evaluated integers fit representable double range in the existing domain. `CachedNative` stores immutable persistent graph handles across pack activations.
- Baseline case: requested 613; under V3 carbon rule `239683 - 613*(329+93) = -19003`. Under V3 at quantity 567, margin `+409` and at 568, margin `-13`. The original v1.2 signed review receipt stays **human review only**.
- New cases: the *hypothetical* incumbent, lower-carbon, balanced, low-price/high-carbon and low-stock variants are obtained by changing only fixed `price`, `carbon` and `stock` fields. Missing evidence is *not* passed to the mathematical policy and produces BLOCK.
- Each 1..613 candidate quantity is evaluated by all 129 approved V3 expressions using original paceval batch calls. `tp.batch_exact` independently replays the full vector, and equality is required. Every candidate has either a mathematically eligible contiguous interval or no eligible quantity; no interpolation is used to invent one.
- The 5 non-blocked supplier dossiers are signed with a freshly generated local Ed25519 demo key. `replay_shadow` requires a verifier-supplied approved policy and pinned SDK SHA and recomputes all examined margins. An example public key recorded in the same bundle is **not an external anchor**; this offers no production proof of independently trusted evidence.

## Exact audited outcomes

| Scenario | Max eligible quantity | Local classifier | Evidence class |
|---|---:|---|---|
| INCUMBENT | 567 | HUMAN_REVIEW_ONLY | Synthetic fixture |
| LOWER_CARBON | 600 | HUMAN_REVIEW_ONLY | Synthetic fixture |
| BALANCED | 610 | HUMAN_REVIEW_ONLY | Synthetic fixture |
| LOW_PRICE_HIGH_CARBON | 486 | HUMAN_REVIEW_ONLY | Synthetic fixture |
| LOW_STOCK | No feasible quantity | NO_FEASIBLE_QUANTITY | Synthetic fixture |
| MISSING_SOURCE | Not evaluated | BLOCK | Missing synthetic fixture qualification |

The quantitative outcomes are **not** supplier approval, an ERP purchase, business recommendation, or probabilistic risk estimate. Sourcing and CO2e data need external records and validation to become business evidence.

## Security and reproducibility

- `src/examples/supplier_shadow_v13.py`: strict `context_ref` and `quantity_items` contract; untrusted agent input may not set policy, source, price, evidence or supplier records. This is only a local function and not an exposed service.
- `validation/test_supplier_shadow_v13.py`: negative tests for unknown context, extra untrusted fields, boolean or invalid quantity, tampered signed data, forged but inconsistent margins, wrong approved policy and wrong engine SHA, plus live SDK test.
- `results/sap_shadow_v13/`: new JSON report, CSV table, signed **demo-only** dossiers and actual native test/replay logs. Historical V1.2 results remain unchanged under `results/enterprise` and `results/sap_pilot`.
- `scripts/run_shadow_study.sh`: reproduces the new run using an authorized externally provided original SDK. Fails if the SDK is absent. No silent Python replacement for native evidence.

## Next validation gates

Before any real SAP pilot: authorized SAP tenant/edition and read-only interface; owner-approved rule catalog and unit dictionary; a durable independently pinned policy registry and signing keys; trustworthy supplier master and sourcing eligibility; ERP time/version semantics, segregation of duties, data retention and privacy; source data quality and external review labels. Compare BRFplus / SAP Build Process Automation plus a matched audit layer against PECE with identical facts, rules, evidence and reviewer roles. Do not equate exact mathematical replay with independent verification of factual claims.
