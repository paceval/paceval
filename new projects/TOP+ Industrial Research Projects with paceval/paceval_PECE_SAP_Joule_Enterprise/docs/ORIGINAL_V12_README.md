# paceval Epistemic Control Engine (PECE)

**Research release candidate 1.2 — SAP Joule Pilot — 13 December 2026**  
**Textual mathematics. Verified actions. Auditable decisions.**

PECE is a research demonstrator, not a released product, certified safety system, legal compliance solution or live SAP integration. This repository is a publication-review package, not permission to publish: confirm ownership, licensing, SAP employee-invention obligations and patent clearance first.

![PECE research cover](docs/assets/cover.png)

PECE treats factual claims and proposed enterprise actions as typed commitments. An independent evidence model supplies conservative support bounds. A deterministic mathematical kernel checks quantitative rules and evaluates alternatives. Signed, state-bound Mathematical Decision Certificates (PMDC) and execution receipts allow exact offline replay without re-running the LLM. A local SQLite gateway demonstrates atomic enforcement. The native paceval SDK is actually exercised; a separate exact rational arithmetic path is authoritative at numerical boundaries. No fallback is represented as native execution.

## What is new in v1.2: concrete SAP Joule pilot

- [Six-week pilot proposal (PDF)](docs/SAP_JOULE_PILOT.pdf) and [editable specification](docs/SAP_JOULE_PILOT.md). The full paper now includes P1–P5, a matched SAP-native comparator (BRFplus or equivalent), precise scope, roles, data/identity boundaries, KPI targets and go/no-go gates.
- [Pilot kit](pilot/README.md): proposed agent intent and transport-neutral read-only tool contract, empty measurement templates. No SAP API or registered MCP server; tenant access and IP/licensing are open.
- Native local joint review example rerun; new offline `examples/sap_pilot_dossier.py` checks 3 signed bundles, identifies 63 changed formula texts and 30 failed rules, verifies the 567-unit alternative and all 46 larger quantities up to 613. The S31-carbon margin is 409 gCO2e at 567 and -13 at 568. Receipt is for human review, never a purchase. 30 unit/integration tests pass, including four new dossier tests. See `results/sap_pilot/`.
- Reproduce the local pilot with `PACEVAL_LIB=/path/to/authorized/paceval.so ./run_sap_pilot.sh results/sap_pilot_reproduction`. Review `pilot/README.md` for offline replay. Original v1.0/v1.1 results and limitations preserved; no new large-scale or live SAP/LLM experiment performed.

## What is new in v1.1: SAP-oriented textual mathematics

The primary value proposition is independently governed, textually defined mathematical policies: **change the business mathematics without changing the agent code; evaluate, explain, optimize and replay the result under the exact approved policy version.** This is an extension of the earlier epistemic/PMDC core, not a substitute for trusted evidence and existing ERP authorizations.

- Three policy packs (129 mathematical expressions each), 16,384 shared synthetic snapshots. 6,340,608 exact native/reference matches plus a 79,077-output finite repair scan. The same host evaluates each structural revision; 79 then 1,547 decisions change.
- Graph cache: 214 distinct creations instead of 516 across v1→v2→v3→v1; 58.5% fewer creations, not a speed claim. Full rollback reproduces every margin. 97 signed numerical assessments independently replayed offline.
- Exact affine quantity repair: 173 originally eligible, 15,976 additionally repairable, 235 not repairable within the modeled domain; 16,149 eligible after repair. Quantitative eligibility is not purchase permission.
- Combined PMDC and text-policy gateway rejects stale approvals and submits a newly checked 613→567 quantity alternative for **human review only**; no SAP purchase or live transaction. 26 tests passed, including original tests. 19,017,954 new native results agree exactly across the expanded, cache and repair runs (includes repetitions, excludes pilot).

Read [the enterprise extension and SAP pilot](docs/ENTERPRISE_TEXT_POLICY.md) and [the whitepaper](docs/PECE_Whitepaper.pdf), especially E1–E5. Run:

```bash
export PACEVAL_LIB=/absolute/path/to/authorized/paceval.so
./run_enterprise.sh
```

The original v1.0 results are retained. The fixed-kernel performance comparison is an engineering baseline, not a product positioning claim. New graph reuse results do not prove a speed advantage, and evidence-model limitations remain unchanged. No real SAP tenant, external LLM, measured business ROI, patent clearance or FPGA/energy benchmark is provided.

## Start here

- [Full whitepaper (PDF)](docs/PECE_Whitepaper.pdf) and [editable source](docs/WHITEPAPER.md)
- [16-stage development and acceptance matrix](docs/ROADMAP.md)
- [Reproduction and results](docs/REPRODUCIBILITY.md)
- [Threat model and trust boundaries](docs/SECURITY.md)
- [SAP integration and IP boundaries](docs/IP_AND_SAP.md)
- [Handover for another ChatGPT client](HANDOVER_PROMPT.md)
- [PMDC field specification](docs/PMDC.md)

## Quick start (Linux x86-64)

Use the SDK version authorized for your research; the tested developer library reports 4.25, 64 bit, non-commercial use only. The binary is deliberately **not redistributed**. Obtain it from an authorized source or use the original supplied file. Python 3.13.5, GCC 14.2.0, NumPy 2.3.5, cryptography 46.0.4, scikit-learn 1.8.0 were used. No network is needed for execution after dependencies and the native library are installed.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export PACEVAL_LIB='/absolute/path/to/libpaceval_linux_sharedLIB.so'
python -m unittest discover -s tests -v
python -m examples.run_demo --lib "$PACEVAL_LIB" --out results/demo_new
python -m examples.verify_bundle results/demo_new/audit_bundle.json
python -m examples.experiment --lib "$PACEVAL_LIB" --out results/new
python -m examples.active_experiment --lib "$PACEVAL_LIB" --out results/new/active_utility.csv
python -m examples.cross_domain --lib "$PACEVAL_LIB" --out results/new/cross_domain.json
python -m examples.adapter_demo --lib "$PACEVAL_LIB" --out results/new/adapter.json
python -m examples.score_llm examples/llm_fixture.jsonl --out results/new/llm_fixture_metrics.json
mkdir -p build
g++ -O2 -std=c++17 cpp/pece_demo.cpp -ldl -o build/pece_demo
build/pece_demo "$PACEVAL_LIB"
g++ -O3 -std=c++17 cpp/benchmark.cpp -ldl -o build/benchmark
build/benchmark "$PACEVAL_LIB"
```

Without `PACEVAL_LIB`, the exact arithmetic unit tests run; native integration tests are visibly skipped. The external SDK is not silently replaced by NumPy. The demo verification uses in-bundle public keys/head for convenience; genuine audit must obtain expected public keys, policy/code version, engine hash, and ledger head from a separate trusted channel (see `--help`).

## Evidence snapshot

- 20 automated tests passed with native SDK; 3,675 endpoint combinations checked by distinct exact likelihood formulas; 6 demo certificates and 2 chained receipts replayed. A simulated concurrent double-commit admits only one action.
- 54,000 synthetic case draws in the joint ablation (three seeds, three conditions; nominal/prior-shift are paired on common random inputs). 72,000 additional synthetic draws in the heterogeneous query-value experiment; 3,814,390 and 5,040,000 successful native graph outputs respectively, including reference checks and performance calls as documented.
- The archived previous epistemic-only baseline was rerun on 80,000 synthetic test cases (one seed); its prior three-seed results are preserved separately in `legacy/`. The same nonlinear TINC diagnostic failure class was observed; no TINC claim is made for PECE.
- Under prior shift, same-coverage answer risk decreased from 8.28% (confidence rank) to 0.79% (external evidence gate). Under nominal conditions confidence ranking was better (0.10% vs 0.79%); outside the assumed evidence model the gate risk was 25.28%.
- On the procurement toy model, joint control and replanning improved the number of admissible actions, but the toy model favors the assumed evidence model; it does not demonstrate real LLM reliability or an enterprise ROI.
- Historical v1.0 fixed-kernel timings remain available. v1.1 focuses on tested runtime-configurable mathematical models, graph reuse and reproducible policy change evidence; no measured speed superiority.

## Layout

`pece/`: typed state, graph evaluator, exact independent arithmetic and signed certificates; `examples/`: demo, ablation, utility, mock integration, cross-domain kernels and external evaluation fixture; `cpp/`: independent minimal native examples and fixed-formula benchmark; `tests/`: exact/native/security checks; `results/`: raw experiment summaries and logs; `legacy/`: archived historical baseline; `docs/`: whitepaper, specifications and publication gates.

## Scope and permissions

This research package does not implement the SAP patent claims in US11657275B2 / EP3876158B1 or US12784426B2. They are cited as prior art and optional integration interfaces, subject to permission. No SAP credentials, data, proprietary binaries or private manuscript are bundled. No license grant is inferred for the newly written code or the external SDK. This package is intended for review by the rights holders; select a license only after clearance. Do not deploy the example gateway for production decisions.

For a single-command reproduction after dependency installation: `PACEVAL_LIB=/absolute/path/to/paceval.so ./run_all.sh results/reproduction`. It writes a new output directory rather than replacing the archived evidence. Native timings vary. The paper can be rebuilt with `python tools/build_figures.py && python tools/build_pdf.py` (matplotlib, ReportLab, DejaVu Sans fonts installed separately). The Markdown is the human-editable source; tables reflect the archived CSVs, not an automatically refreshed live report. The generated conceptual cover artwork is bundled.

## German management one-pager

- [Mathematically auditable decisions for SAP Joule Agents (German PDF)](docs/SAP_JOULE_ONEPAGER_DE.pdf). Companion document for initial SAP discussions; no change to the v1.2 research results or code.
