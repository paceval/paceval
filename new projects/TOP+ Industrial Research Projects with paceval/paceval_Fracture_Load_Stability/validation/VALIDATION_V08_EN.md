# V0.8 native SDK and mechanical validation record

**Date:** 14 December 2026. **Status:** original paceval SDK numerical validation completed for the experiments listed below. No clinical validation and no new destructive-failure reference measurements. **No performance or timing claims. Archived elapsed-time fields were omitted from release JSON without changing mechanical values.**

## Provenance

- Original separately supplied binary: `libpaceval_linux_sharedLIB.so`, Linux x86-64.
- SHA-256: `acf63a87df0ee822b467edbca887393d31ec0ea03562e1abf802d2512a5bfb12`.
- Self-reported SDK version: paceval 4.25, 64-bit, Developer (non-commercial use only).
- The binary was **used in these experiments** but is **NOT distributed in the GitHub archive**.
- Repository research source still includes an unresolved material coefficient/units issue and only idealized fracture geometries.

## Direct execution evidence

| Test | Result | Independent source |
|---|---|---|
| `python validation/verify_archive.py` | Original 221 graph hashes verified | Stored manifest file hashes |
| `python scripts/multiaxial_audit_v07.py --require-paceval` | 20 authentic paceval evaluations and 20/20 TINC reference inclusions | Independent six-axis ratio and energy arithmetic |
| `python scripts/tinc_validation_v08.py` | 16/16 references included by original whole-expression TINC and 16/16 by the eight-piece native TINC decomposition | Independent summation of 4,200 quadratic energy terms |
| Same TINC suite, four additional archived energy blocks | 4 × 8/8 references included | Independent summations at the same fixed input vectors |
| Same suite, invalid-domain errors | SDK rejected negative `sqrt`, division by zero; wrapper rejected NaN | Real native SDK error reports and input validation |
| `python scripts/fe_native_bridge_v08.py` | NEW 1,728-element synthetic FE solve and two original-SDK energy graphs; 8/8 fixed input references per graph enclosed | Independent SciPy matrix mechanics and linear-algebra energy identity |
| `python3 -m unittest discover -s validation -v` | 14/14 passed | Independent invariants and intentionally injected SDK failures |
| `python scripts/smoke_test.py` | Archived long expression TINC 8/8 reference inclusion | Independent native long-graph smoke check |

## Additional mechanical cross-term experiment

For the newly solved small synthetic FE state (not the archived equal-VTR model pair), using the mixed generalized force/moment vector `(120,-60,80,900,-600,500)`, units `N` for forces and `Nmm` for moments:

- From the full compliance `C`, `0.5*F^T*C*F = 13.0510051761 Nmm`.
- From the reduced stiffness, `0.5*q^T*Kred*q = 13.0510051761 Nmm`, where `q=C*F`.
- Discarding all off-diagonal compliance terms would give `13.4359936481 Nmm` for this synthetic case.
- Two corresponding original-SDK paceval graphs each enclosed eight independent mechanical reference points in TINC mode.

This confirms the mathematical need for the full compliance cross terms in mixed loading. It is not a physiological load, mechanical yield criterion or safe-load demonstration.

## Arithmetic error handling

`src/engine.py` verifies native SDK error flags, computation error information, the per-element batch error array, schema and input validity, outputs, and TINC bound inclusion. `scripts/tinc_safe.py` attempts a recovery only where the original formula is provably a sum of complete top-level addends, by re-executing the pieces in native TINC mode and adding the intervals with outward IEEE-754 rounding. Untrusted atomic intervals and invalid-domain operations remain hard failures. This policy cannot eliminate all unknown SDK defects or substitute for FE/biological uncertainty.

## Boundaries

The complete original historical V0.6 FE pipeline with all meshes/calibration iterations was **not rerun** in V0.8; only the separately labeled small synthetic FE case was freshly solved. The earlier physical reference groups remain aggregate published data, not a held-out per-specimen model test. No real patient CT, failure-load calibration, clinical recommendation, institutional collaboration or contact with any person is represented by this package.
