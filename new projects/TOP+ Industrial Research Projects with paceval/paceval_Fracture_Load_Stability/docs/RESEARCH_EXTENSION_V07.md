# Research extension V0.7: Beyond torsion, toward auditable multi-axis mechanical evidence

**Status (2026-12-14): RESEARCH ONLY. No patient-specific data and no validated strength or load-clearance prediction.**

## 1. What changed compared with V0.6

V0.6's original finite-element simulations, results, material assignment, long formulas, and historical outputs remain unchanged. V0.7 adds a transparent replay analysis using the **actual archived V0.6 two-model, equal-torsion experiment**, 20 new explicitly saved mathematical graph formulas, an optional native paceval evaluation with a strict independent numerical cross-check, unit tests, updated references, and a larger, redesigned paper and README. It is not a new FEM solver and not a clinical trial.

This addition is motivated by current research: published work supports CT-driven virtual torsional rigidity (VTR) as a useful biomarker. Independent axial, bending and shear measurements may add information, especially with alignment uncertainties, but *incremental clinical benefit is a hypothesis*, not an established result from this repository.

## 2. Original V0.6 physical setup, preserved

- Idealized annular tibia (inside radius 4 mm, outside radius 12 mm, 60 mm length); synthetically assigned gap/callus morphologies, isotropic linear elastic material and `nu=0.3`.
- Original FE solution uses SciPy for internal equilibrium and a six-dimensional reduced end compliance matrix: `K_red = U^T K U`, `C = inv(K_red)`, `q = C F`. The original numerical work was based on **original paceval** for explicit material, frozen-state energy and audit-related functions. It does NOT mean paceval performed the sparse FE solution.
- Separate effective stiffness for *one* axis `j` with all other **reaction forces** zero: `k_j = 1/C_jj`. Do not replace it with `(K_red)_jj` or assume off-diagonal compliance vanished.
- Original VTR formula `VTR = k_torsion * 60 * 1e-6 * pi/180` in Nm²/deg.
- Recalibrating any material or geometry means solving FE again and rebuilding the frozen-energy expressions. V0.7 **does not** claim to provide this yet.

## 3. Archived equal-torsion proof, including directions previously overlooked

From `results/additional.json`, read *both* recorded six-axis reciprocal compliances (in order shear X, shear Y, axial Z, bending X, bending Y, torsion Z). These model values are **RUN-ARCHIVED**. The derived ratios and one-axis elastic energies calculated in V0.7 are **RUN-RELEASE Python reference arithmetic** and not new FE solves.

| Mode | A | B | B / A | Change B relative to A |
|---|---:|---:|---:|---:|
| Shear X (N/mm) | 952.527 | 865.278 | 0.9084 | -9.16% |
| Shear Y (N/mm) | 602.026 | 862.816 | 1.4332 | +43.32% |
| Axial Z (N/mm) | 17,116.496 | 24,169.865 | 1.4121 | +41.21% |
| Bending X (Nmm/rad) | 661,759.849 | 1,111,244.314 | 1.6792 | +67.92% |
| Bending Y (Nmm/rad) | 1,249,636.752 | 1,109,730.532 | 0.8880 | -11.20% |
| Torsion Z (Nmm/rad) | 816,464.858 | 816,464.858 | 1.0000 | ~0.00% |

Both models have `VTR ≈ 0.855 Nm²/deg` by fitting to the same **ovine training-group mean**. Model A is a 3-mm gap with 50% bridge, `Esoft=5 MPa`, `cutoff=625 mgHA/cm³`, `beta≈1.754`. Model B is a 17-mm gap with 75% bridge, `Esoft=500 MPa`, `cutoff=825 mgHA/cm³`, `beta≈0.971`.

**Key inference:** Equal torsional stiffness does not uniquely constrain any other axis. Neither model dominates the other: B is less stiff in shear X and bending Y. The construction varies several parameters concurrently; this is **not** a controlled one-parameter causal effect, nor evidence that VTR is clinically inferior.

## 4. Mathematical graph extension: 20 persistent candidate expressions

`scripts/multiaxial_audit_v07.py` generates 20 individually named, readable expressions and their SHA256/variable manifest in restored `audit_v07_functions/` (original files are packed under `data/paceval_graphs.zip`).

1. `ratio_j = kB_j/kA_j` for all six modes.
2. `energy_A_j = F_j²/(2 kA_j)` for all six *single-axis* test loads.
3. `energy_B_j = F_j²/(2 kB_j)` for all six single-axis test loads.
4. `torsion_vtr_difference = vB-vA`.
5. `non_torsion_dimensionless_spread = sqrt(sum_{j=0..4}(kB_j/kA_j -1)^2)`.

These are genuinely parseable **paceval expression strings**, not C++ substitutes; with a user-supplied licensed runtime at `PACEVAL_LIB`, the tool compiles and executes all 20 via original `Engine` batch API, then compares outputs against independently computed Python values with a max scaled tolerance of `1e-10`. Without a runtime, it generates the exact expressions and independent reference report, marks `sdk.status = not_run`, and NEVER asserts native execution.

**Units and physical scope:** the energy formula is exactly `W=F_j² C_jj/2` **for a single nonzero force/moment component**. It is a virtual linear-elastic diagnostic. If two or more loads act simultaneously, `W = 0.5 F^T C F` requires the full off-diagonal terms of the archived compliance, which are *not* provided in `additional.json`. The audit intentionally does not approximate those cross terms. The illustrative `100 N` and `1000 Nmm` probe loads are not measured patient activities and are NOT proposed safe load limits. Both bending energies and shear energies have consistent Nmm units when force/moment and displacement/rotation units are respected.

## 5. Material-law units: important discrepancy, unresolved

The existing V0.6 host code uses an empirical modulus slope `10.225 MPa/(mgHA/cm³)` whereas the 2022 published wording describes `10,225 MPa·cm³/mgHA`. That is a factor 1000 difference in the written slope, and the published model's density convention must be reproduced EXACTLY before using source parameters. The V0.6 original code handled this by interpreting the slope as per gHA/cm³ and fitting `alpha`, while the publication and related 2022 material-assignment paper quote a slope **10,225** with density in mgHA/cm³. In other words: the model is NOT yet an independently validated reproduction of the published density-to-modulus law. This extension **does not silently modify the coefficients or rerun calibration**. The 2022 source and its units should be reviewed with original authors/data owners, including the true meaning of density before adapting the code.

Primary references: https://doi.org/10.1038/s41598-022-06267-8 and https://doi.org/10.1080/10255842.2022.2119383.

## 6. Claims that remain out of scope

- A *failure-onset index* based on assumed stress limits is **not a fracture load**. Scaling the assumed strengths scales the onset load without modifying stiffness. Clinical threshold identification needs paired destructive-test data from the same specimens.
- Synthetic HU interpolation is not an implemented patient CT pipeline.
- Previous V0.5 cohesive/damage tests are not coupled to the V0.6 FE material assumptions, and neither mesh-objective crack growth nor implant contact is validated.
- Intervals from paceval TINC bound selected numerical evaluations, not uncertainty in segmentation, loads, material or biological healing.
- Calibrating to published group VTR means does not establish independent per-bone prediction.
- A novel longer formula is not a scientific achievement unless it computes a justified contribution.

## 7. A staged falsifiable scientific program

**Stage A (immediate, no additional samples):** verify archived function manifests and source-unit interpretation; native paceval audit when authorized runtime is supplied; retrieve full six-by-six compliance matrices or recompute them from original FE sources. Compare 6-axis responses at fixed geometry and material, including perturbations of boundary conditions; use FE reference and strict numerical error budgets. Audit algorithmic and model uncertainty separately.

**Stage B (specimen-paired data):** obtain CT volumes with phantoms, segmentation, matched calibrated in-vitro bending/axial/torsion tests and failure location, implant configuration, timepoint, scanner calibration, and full force-displacement/torque-angle curves. Secure authorization and subject/animal ethics approval where needed. Define training/test split by specimen, never by scan.

**Stage C (new physical model):** couple spatially varying callus damage/cohesive failure with multi-axis loading, contact, and anisotropy; check mesh objectivity and energy accounting. Do not equate damage threshold with clinical permission to load.

**Stage D (prospective comparison):** preregister performance for VTR-only, 6-axis stiffness, and full failure/damage models on a blinded holdout. Report MAE, RMSE, bias, uncertainty coverage, strength and failure-location error, strain sensitivity to alignment, calibration, clinical subgroup performance, and every unsuccessful hypothesis. Require clinically relevant incremental value *before* any translational proposal.

## 8. Reproducible commands

```bash
python scripts/prepare_assets.py
python validation/verify_archive.py
python scripts/multiaxial_audit_v07.py
python3 -m unittest discover -s validation -v
# Optional licensed native verification (the .so is NOT part of this archive):
export PACEVAL_LIB=/absolute/path/libpaceval_linux_sharedLIB.so
python scripts/multiaxial_audit_v07.py --require-paceval
# Re-run full older V0.6 FEM ONLY in a new copy (it rewrites artifacts):
bash scripts/run_all.sh
```

The archived source-based numbers should not be reported as freshly rerun experiments. The independent audit's `results/multiaxial_audit_v07.json` reports its SDK status explicitly.

## 9. External context

See `REFERENCES_VERIFIED_20261214.md` for source URLs, dates, scientific contributions and limitations, and `STUDY_PROTOCOL_V07.md` for a testable collaboration and data acquisition design. Research sources provide NO user-owned patient data and NO commercial rights to their raw images.
