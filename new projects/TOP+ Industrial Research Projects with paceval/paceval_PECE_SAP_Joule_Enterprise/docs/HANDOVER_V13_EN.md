# PECE V1.3 handover for the next research iteration

**Primary source:** This GitHub folder contains the full uploaded V1.2 PECE source relocated under `src/`, the complete archived native and experimental results under `results/`, the original scientific PDF and Markdown under `docs/`, and the 3 actual 129-rule JSON pack versions under `data/policies/`. The private original paceval SDK is **not** included.

## What was rerun on 14 December 2026

- Original PECE native regression suite: all 30 tests passed with authorized paceval 4.25 developer x86-64 library SHA-256 `acf63a87df0ee822b467edbca887393d31ec0ea03562e1abf802d2512a5bfb12`.
- Original entire `run_enterprise.sh` experiment rerun in a separate workspace: 16,384 snapshots per version, 6,340,608 policy graph values, 79,077 repair scan outputs, 8,454,144 cache/rollback outputs and 4,144,125 exact repair boundary outputs. Grand total 19,017,954 values including repeated evaluations. All match the independent exact reference; archived CSVs still preserved.
- Original `run_sap_pilot.sh` succeeded with 613 -> 567 human-review dossier, 63 changed formula texts, 30 failed V3 rules at original quantity, and all 46 larger quantities checked.
- New V1.3 synthetic supplier scenario runner `src/examples/supplier_shadow_v13.py`: 395,772 native outputs, 214 unique persistent graphs across three V1.2 packs; five signed demo-only and independently replayed scenarios and one blocked scenario. Complete suite 35/35 tests. Results under `results/sap_shadow_v13/`.

**Research limitations:** No actual SAP tenant, Joule agent execution, approved external source, supplier qualification, policy approval role, real reviewer observation, enterprise trust anchor or financial authorization is demonstrated. Data and supplier variants are entirely synthetic. Real buyers and SAP workflow remain authoritative.

## Next steps

1. Obtain written authorization for a read-only SAP BTP/Joule Studio environment or anonymized export and confirm current Agent Gateway capabilities for the tenant edition. Do not invent an MCP bridge.
2. Obtain owner-approved source semantics, unit definitions, active policy governance, security/segregation-of-duties requirements and SAP IP/licensing review.
3. Compare equivalent SAP-native rules plus matching signed audit and counterfactual features against PECE with identical snapshots, evidence, and adjudicated reviewer labels.
4. Extend the restricted policy grammar only with independently verified exact decimal currency semantics and units; preserve bounded exact host oracle and native mathematical graphs.
5. Improve independent epistemic evidence assumptions and candidate completeness with actual LLM outputs and held-out labels; no generalized hallucination guarantee.
6. Produce new research artifacts, update all links and disclose blocked tests and negative results. Keep outputs below 30 MB each and use English for GitHub/public docs.

To reproduce: `PACEVAL_LIB=/absolute/path/sdk.so bash scripts/run_shadow_study.sh results/new`. For the complete original larger study, `PACEVAL_LIB=/absolute/path/sdk.so bash scripts/run_enterprise.sh results/enterprise_rerun` using a fresh output directory.
