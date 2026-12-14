# CryptoShield | Independent Mathematical Security Watchdog with paceval

![Conceptual cryptographic custody decision engine, blocked route and recovery route](figures/00_cryptoshield_hero.png)

*Concept illustration created for this research project. It is not a photograph of implemented hardware and is not an output of the paceval engine.*

**Scientific security research v0.4 | 14 December 2026 | Real original paceval 4.25 SDK | Synthetic, non-production.**

**[Read the English scientific whitepaper (PDF)](paceval_CryptoShield_Runtime_Assurance_Whitepaper_EN.pdf)** · **[C++17 mathematical evaluator](src/cryptoshield.cpp)** · **[Actual generated graph formulas](results/watchdog_required/expressions.txt)** · **[Native execution evidence](results/watchdog_required/execution_summary.json)** · **[Independent audit](validation/independent_audit.py)**

## 1. The specific custody-security use case

A crypto custody design can contain several spendable paths: ordinary authorization, delayed recovery, emergency escape or key fallback. A local watchdog that issues `HOLD` is powerless when **another valid on-chain branch** can spend without the watchdog-dependent authorization. Crypto agility is also incomplete if recovery becomes impossible or misses a necessary deadline. CryptoShield investigates versioned, mathematically evaluated policy and recovery guards, using Bitcoin custody as a motivating application while keeping a narrow and falsifiable research scope.

The **two research hypotheses** are: (i) compiling all *declared* abstract spending paths into real paceval graphs helps expose inconsistent protection rules and common-cause failures; and (ii) the same mathematical layer can support independently checked recovery scheduling. Neither claim entails post-quantum Bitcoin consensus rules, a secure wallet, or an external signer with actual veto power. External work already includes Revault watchtowers, Miniscript, vault proposals, cryptographic agility and [Fireblocks PQB](https://github.com/fireblocks-labs/pqb). The latter is a distinct 2026 research construction, not integrated here.

Bitcoin Core's [descriptor reference](https://github.com/bitcoin/bitcoin/blob/master/doc/descriptors.md) and [Miniscript](https://github.com/bitcoin/bips/blob/master/bip-0379.mediawiki) demonstrate why complete actual path mapping is a substantial future task. [BIP 360](https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki) and [BIP 361](https://github.com/bitcoin/bips/blob/master/bip-0361.mediawiki) remain **Draft** at the cited 2026-12-14 review; this project implements neither.

![Explicit modeled chain of evidence, math, exact decision and laboratory authorization](figures/01_architecture.png)

## 2. Two modeled policies and the central security lesson

The frozen policy format is intentionally **not Bitcoin Script**; each line has a role (`normal` or `recovery`), unlock tick 0-2 and an AND of credential letters `C` (curve), `H` (hash-based), `L` (lattice), `W` (watchdog). A separate Boolean `S` represents correlated compromise of C and L.

| Policy | Normal path | Recovery at tick >=2 | Static W condition | Demonstrated v0.4 outcome |
|---|---|---|---|---|
| Historical baseline | `CHW` | `HL` | **Not satisfied** | Reject every test grant (`HOLD`) |
| Mandatory-W model | `CHW` | `HLW` | All declared paths require W | Finite simulated `APPROVE` and `RECOVER_REQUEST` cases exist |

![Measured actions in the two finite policy scenarios](figures/02_policy_comparison.png)

The second policy adds a required credential **within the abstract model**. It does *not* prove actual consensus enforcement. The cut-set analysis also shows a tradeoff: on tick 2, `W` becomes a single-point owner-outage set when every path requires W. A hypothetical ECC-based W may not offer cryptographic independence under a systemic ECC break. The exact source results are in [cut-set CSV](results/minimal_cutsets_v03.csv) and [JSON summary](results/cutset_summary_v03.json).

![Independently enumerated cut sets in both synthetic policies](figures/03_minimal_cutsets.png)

## 3. Mathematical execution genuinely performed by paceval

Seven persistent paceval expression graphs are created for **each** policy, with TINC enabled, and evaluated with the authentic original C ABI in multi-graph batches:

| Graph | Purpose and mathematical definition |
|---|---|
| `unsafe_now` | OR of fully compromised declared paths unlocked at current tick |
| `unsafe_horizon` | OR of fully compromised paths unlocked within the two-tick horizon |
| `normal_available` | OR of currently unlocked normal paths whose owner credentials are all available |
| `recovery_available` | Analogous recovery-path availability, based on currently unlocked paths |
| `recovery_slack` | `deadline - 5` model ticks; not a Bitcoin confirmation-time prediction |
| `runtime_gate` | Product of authorization flags, future-horizon safety, positive slack and static all-W condition |
| `priority_density` | `value/weight` for bounded integer priority inputs, not Bitcoin transaction weight |

Shared cause: `C_eff = C OR S`, `L_eff = L OR S`. All Boolean operators are encoded through explicit paceval-compatible polynomial expressions and parentheses. The graph register is [graph_manifest.csv](results/watchdog_required/graph_manifest.csv); the [literal expressions](results/watchdog_required/expressions.txt) are exported and human-readable. C++ orchestrates input, state enumeration, output, exact checking and policy selection rather than replacing graph calculations with a C++ mock.

**Native policy experiment (v0.4):** each scenario evaluates **4,608** synthetic states plus six independent negative gate-flag cases, producing **32,298 authentic graph outputs per scenario**. The baseline outputs 4,614 HOLD. Mandatory-W produces 4,264 HOLD, 300 APPROVE, 50 RECOVER_REQUEST. The results are properties of **the modeled state grid**, not observed real-world security rates or empirical probabilities. Full independent exact checks are in `validation/independent_audit.py` and the CSV files.

**Original v0.2 replication (separate experiment):** the authentic historical code generated **25,440** paceval outputs on 4,608 state rows and 60 portfolios. Exact scheduling objective totals were 13,171 (greedy density), 12,159 (robust heuristic) and 11,637 (full enumeration) over 60 synthetic portfolios. **These numbers are not merged** with v0.3 counts. See [reexecution record](docs/v02_reexecution.txt); the original full sources/results are preserved untouched in [data/original_v02.zip](data/original_v02.zip).

## 4. Verified numerical enclosures and exact-domain assurance

The real paceval SDK constructs persistent TINC-enabled expressions and evaluates all seven graphs in multigraph batches. Each security-relevant Boolean or integer output must match an independently evaluated exact reference **and** its reported interval must enclose that exact value. Any nonfinite value, SDK error, unsupported input domain, failed reference comparison or unverifiable certificate stops evaluation.

For the bounded synthetic priority score `value/weight`, C++ constructs an additional **exact-domain binary64 enclosure** directly from the integer numerator and denominator. No authorization outcome relies on an unverified floating-point ratio interval. The certified endpoints are selected by comparisons that are exact under the checked extended-precision ABI premise; Python `fractions.Fraction` then verifies them independently.

- **605** nonnegative integer pairs (`0 ≤ value ≤ 120`, `1 ≤ weight ≤ 5`) were checked.
- **2,410** signed pairs (`−120 ≤ value ≤ 120`, `1 ≤ |weight| ≤ 5`) were checked.
- All **3,015/3,015** certified enclosures passed independent exact rational checks, including tests for tight adjacent binary64 bounds.
- All **9,228** synthetic policy/flag rows passed the independent Boolean/integer reference and interval checks for the six decision graphs. Ten additional negative/boundary tests cover unsupported domains and invalid numeric results.

![Exact-domain rational certificates verified from native paceval evaluation data](figures/04_tinc_ratio_domain.png)

The guarantee applies **only to the declared discrete model and bounded integer quotient domain** on the validated ABI. It is not a generic numerical interval guarantee for arbitrary mathematical expressions or a claim that TINC proves cryptographic security. The historical experiment and original measurements remain available unchanged in `data/original_v02.zip`; the newly produced native input/output evidence and audits are in `results/` and `validation/`.

## 5. Separate laboratory authorization (not production security)

[`src/lab_authority.py`](src/lab_authority.py) is **lab-only**: it verifies HMAC-SHA256 evidence, binds the declared action, session, policy SHA-256, intent digest and nonce, checks freshness, and atomically persists the highest nonce before returning a synthetic grant. It refuses malformed requests, wrong keys, stale/future time, replay, unavailable owner path or nonpositive slack. Sixteen automated unit tests include negatives and process-restoration replay checks. However **the authority still trusts the evidence issuer's safety assertions**; it is not independently reading a Bitcoin node, verifying real transaction sighashes or controlling a necessary signer. Malicious-OS rollback, concurrent writers, missing state, and physical key isolation are **not** solved.

## 6. Reproduce

Linux x86-64, GCC or Clang C++17, Python 3, and the **original licensed paceval Linux 4.25 shared library**. The library used in the run had SHA-256 `acf63a87df0ee822b467edbca887393d31ec0ea03562e1abf802d2512a5bfb12`. It is **not distributed**. Run from the repository root:

```bash
export PACEVAL_LIB=/absolute/path/libpaceval_linux_sharedLIB.so
bash scripts/run_all.sh
```

This compiles the new C++ evaluator and executes the original SDK for two policies, the 3,015-point unsigned/signed rational certification sweep, independent exact oracle, cut-set enumeration and negative authorization tests. Regtest is separately reported as **BLOCKED** when `bitcoind` is unavailable; a skip is not success. The original v0.2 source and logs can be inspected by extracting `data/original_v02.zip`; no unnecessary second copy is kept in the source tree. Consult [Reproduction and limitations](docs/SECURITY_AND_LIMITATIONS.md) before any attempted deployment.

```text
paceval_CryptoShield_Runtime_Assurance/
  README.md
  paceval_CryptoShield_Runtime_Assurance_Whitepaper_EN.pdf
  data/            # Two explicit policies; archived original v0.2 source/results
  docs/            # Security limitations, source references, change history
  figures/         # Concept cover and independently generated research figures
  results/         # Original paceval and exact-oracle results, readable graph inventory
  scripts/         # Native SDK build/run and optional regtest dependency probe
  src/             # New C++17 graph runtime and lab-only authority
  validation/      # Formal-independent finite audits and adversarial unit tests
```

## 7. What remains unproved

This is not a protected signer, a Bitcoin Core regtest demonstration, a descriptor-to-policy proof, a quantum-safe mainnet wallet or physical watchdog hardware. Bitcoin Core binaries were not available during this run. The historic Cortex-M4 object is a cross-compiled artifact only. True Bitcoin enforcement requires validated complete path enumeration, transaction-aware required authorization, a protected signer, independent trusted time and intent, anti-rollback trusted storage, and controlled recovery.

The 2026 [Fireblocks PQB research](https://github.com/fireblocks-labs/pqb) reports a mainnet research demonstration under existing rules; that is third-party work **not executed in CryptoShield**. A fair next comparison would study both security and owner availability under equal policy assumptions against Revault vaulting, transaction-script enforced designs and other PQ research. No speed/energy advantage is claimed here.

**Research-only. No real funds, secrets, production deployment, external endorsement, guarantee of novel technology, or redistribution of the paceval runtime.** Publication and original-source license decisions remain with the owner. See [sources](docs/SOURCE_NOTES.md), [latest changes](docs/V04_CHANGELOG.md) and the [complete scientific paper](paceval_CryptoShield_Runtime_Assurance_Whitepaper_EN.pdf).
