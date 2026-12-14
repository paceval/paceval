# Proposed preregistered study: incremental information beyond virtual torsion

**Proposal, not a completed study.** The current repository cannot answer whether any patient can safely bear more weight. Study is restricted to properly authorized retrospective, bench, animal or ex-vivo research until independent clinical evidence and regulatory arrangements exist.

## Hypotheses, including the null

- Primary null: adding 5 other axis-aligned virtual stiffness measures to VTR produces no improvement in held-out specimen-level accuracy for the independently measured mechanical endpoint.
- Alternative: the extra axes improve predictive error and calibration when specimen characteristics, alignment, data acquisition and model class are held fixed.
- Separately: a validated nonlinear damage-to-failure model may improve prediction of destructive-test maximum load/torque and failure locus, *if and only if* the same specimen has paired CT and a measured destructive test.

## Data schema per specimen

`specimen_id`, species (animal/human), pretest CT DICOM with phantom and scanner protocol, density calibration and reference frame, cortical/callus segmentation, implant/fixation geometry and material, fracture morphology, healing stage/time, boundary-condition fixture and six-axis loading, full six-by-six measured stiffness/compliance when possible, applied waveform/cycles, test-to-failure force-displacement/torque-angle curve with first yield, peak load, final fracture and location; measurement and registration uncertainties. Protect any human data as required.

## Implementation plan

1. Freeze VTR-only baseline and its exact CT segmentation and material law. Resolve density units and physical calibration first.
2. Match FE and experimental coordinate frames, boundary clamps, load definitions, temperature, rates, units, and imposed contact/friction conditions. Verify rigid-body modes and mesh convergence of the quantities actually compared.
3. For each specimen compute all six axis-specific `1/Cjj` values (with five other reactions zero); optionally archive full 6-by-6 `C`, including off-diagonals for mixed loads. Compute strain, stress and energy with an independently validated mechanical solver. paceval can host the explicit constitutive, energies, scores, sensitivity and audit expressions.
4. First compare same-specimen in vitro axis-specific stiffness against simulation, then evaluate held-out failure predictions only with independently calibrated strengths and appropriate nonlinear evolution models.
5. Split by specimen or patient, not CT scan or time point. Preregister benchmark sample size, error endpoints, subgroup checks, training/test split, alignment perturbations and failure criteria before optimizing candidate models.
6. Report MAE/RMSE, slope/intercept/bias, uncertainty interval coverage, uncertainty decomposition and improvement confidence intervals. Include cases where simple VTR wins. Avoid reused holdouts and compare against existing ParOSol and equivalent full FEM baselines.
7. Design any translation toward a clinical question only after ex-vivo validation; no model-based early weight bearing for patients in this research.

## Priority risks

- Published density-to-modulus slope and current code's convention differ by a factor of 1000; fitted `alpha` may hide the discrepancy.
- Realistic three-dimensional fracture and callus topology differs from an idealized annular tibia.
- A linear elastic stiffness proxy cannot uniquely predict ultimate strength.
- Implant load sharing, contact, cross-axis coupling, orientation and mixed loading can invalidate one-axis extrapolation.
- The synthetic HU interpolation in the archive is not a patient-specific CT image pipeline.
- Sensor validation and experimental destructive endpoints must not be interchanged.

**Exit criterion:** Never issue a recommended maximum load unless paired external validation, quantified uncertainties and clinical/regulatory review separately support that particular claim. This demonstrator does not meet those requirements.
