# SAP Joule pilot kit — proposed, no SAP tenant connected

See `../../docs/SAP_JOULE_PILOT.md` for the six-week plan and KPI gates. Use `agent_intent.md` and `tool_contract.json` as discussion artifacts, not deployed configuration. CSV templates are empty by design; no measured SAP outcomes are asserted.

For the implemented local demonstration, from repository root:

```bash
PYTHONPATH=src python -m examples.sap_pilot_dossier results/sap_pilot/joint_review_bundle.json --demo --out /tmp/pece-dossier.json
```

The offline dossier replays three signed joint bundles using exact arithmetic, reports formula and margin differences and checks all 46 integer quantities above the repair up to the original proposal. It verifies the local human-review receipt, not a purchase receipt. `--demo` uses in-bundle trust and is explicitly not an independent enterprise trust anchor. Alternatively provide `--anchors` with a trusted JSON object containing `keys` (source/decision/receipt public keys), `registry` (approved packs indexed by hash) and `engine_sha`. Do not derive trusted values from an untrusted bundle. No LLM/native runtime or network is invoked by the dossier. The archived bundle was freshly produced by the native v1.2 rerun of the existing v1.1 example, not a real Joule agent.

Full local pilot re-run (authorized native library needed): `PACEVAL_LIB=/path/to/sdk.so ./run_sap_pilot.sh results/sap_pilot_reproduction`. It uses the archived synthetic input report and writes fresh signatures/IDs to a separate directory.
