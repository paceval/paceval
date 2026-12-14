# Patient-Specific Fracture Load Stability: Auditable Multi-Axis Bone Mechanics with paceval

![Conceptual synthetic tibia with FE wireframe and mechanical response fields](figures/cover_v07_engineering.png)

*Concept illustration, not a CT image, patient reconstruction or computed failure field.*

**Functional numerical research demonstrator · V0.8.3 · 14 December 2026 · English · original paceval Mathematical Engine**

> **PRECLINICAL / COMPUTATIONAL RESEARCH ONLY.** The models are synthetic; no patient-specific CT geometry, paired physical failure dataset, validated fracture-strength limit or evidence for medical weight-bearing clearance is available. The project must not be used to change patient treatment, prescribe a safe load or diagnose fracture union.

**[English scientific whitepaper (PDF)](paceval_Fracture_Load_Stability_Whitepaper_EN.pdf)** · **[Python FE + paceval SDK implementation](src/benchmark.py)** · **[Original paceval graph archive](data/paceval_graphs.zip)** · **[TINC verification](results/tinc_validation_v08.json)** · **[Independent numerical tests](validation/)**

## 1. Research question and significance

Radiographic fracture healing, elastic stiffness, destructive failure strength and readiness for physical activity are related but distinct quantities. Existing CT-based virtual torsion testing is an established experimental research method. The **specific hypothesis** studied here is whether six-axis elastic measurements, versioned explicit mathematical expressions and independently audited computations reveal information that a single virtual torsional rigidity (VTR) value cannot determine.

![Original physician-oriented explanation of fracture callus and mechanical load transfer, re-typeset in English](figures/cover.jpg)

*Educational anatomy illustration based on earlier source artwork. The fixation hardware shown is **not** included in the present numerical FE solver.*

Clinical activities generate combinations of axial forces, shear, bending and torsion. The original medical illustrations have been reconstructed with legible English labels; they explain concepts, not measured clinical outcomes.

| Basic forces and moments | Other relevant loading situations |
|---|---|
| ![Compression and tension](figures/loads1_axial_en.png) | ![Shear and impact loading](figures/loads2_shear_impact_en.png) |
| ![Bending and torsion](figures/loads1_bending_torsion_en.png) | ![Repeated cyclic loading](figures/loads2_cyclic_en.png) |

## 2. Numerical model and division of work

The archived synthetic geometry is a tube representing a simplified tibial segment: length **60 mm**, inner radius **4 mm**, outer radius **12 mm**, idealized gaps **3 / 10 / 17 mm** and prescribed two-zone callus patterns. Elasticity is isotropic and linear with $\nu = 0.3$. The physical specimen is **not** a segmented clinical CT, and implant contact, tissue anisotropy, mesh-objective damage and true destructive fracture evolution are not validated.

The host (Python, NumPy, SciPy) creates the tetrahedral mesh, classifies material regions, assembles and solves FE equilibrium and records results. The **real original paceval SDK** executes persistent, explicit mathematical expression graphs for material values, frozen FE element energies, comparison metrics, combined-load energy and TINC numerical intervals. It is not described as an independent replacement for the FE solver.

For element $e$ and its strain-displacement and material matrices:

```math
\begin{aligned}
K &= \sum_e V_e B_e^{\mathsf T} D_e B_e, \\
K_{\mathrm{red}} &= U^{\mathsf T} K U, \\
C &= K_{\mathrm{red}}^{-1}, \\
q &= C F.
\end{aligned}
```

The generalized load $F = (F_x,F_y,F_z,M_x,M_y,M_z)$ has forces in N and moments in Nmm; the corresponding generalized displacement has translations in mm and rotations in rad. For a force-controlled single-axis load, the effective stiffness is $k_j = 1/C_{jj}$, **not** generally the $(j,j)$ entry of $K_{\mathrm{red}}$. Complete mixed-load energy is

```math
W(F) = \frac{1}{2} F^{\mathsf T} C F
     = \frac{1}{2} q^{\mathsf T} K_{\mathrm{red}} q.
```

Each archived element contributes its 21 unique quadratic monomials. Persistent paceval text graphs represent these contributions and are validated against independent FE-matrix arithmetic. **An altered material/geometry state requires a new FE solution and new frozen-state mathematical graphs**; the archived energies are not universal patient-specific formulas.

![Synthetic density assignment and two-zone callus model, not patient CT](figures/v06_callus.png)

### Open material-unit issue

The historical density-to-modulus formula used `E = alpha * 10.225 * rho * (1-gap+gap*beta)` with `rho` in `mgHA/cm³` on its hard-material branch. The printed coefficient `10225` in the cited original publication creates a factor-1,000 interpretation ambiguity unless the density scale is reconciled. The current historical fitting parameters must **not** be presented as confirmed material constants or silently corrected. Physical units and source conventions require independent verification before further calibration.

## 3. What the model actually demonstrates

Two original **synthetic models**, both separately calibrated to VTR of approximately `0.855 Nm²/degree`, can have materially different directional stiffnesses. More than one geometric and constitutive parameter changes between the models; this is a constructive **non-identifiability example**, not causal isolation or proven clinical added value.

| Stiffness quantity | Model B relative to Model A |
|---|---:|
| Shear X | −9.16% |
| Shear Y | +43.32% |
| Axial Z | +41.21% |
| Bending X | +67.92% |
| Bending Y | −11.20% |
| Torsion Z | ≈0% |

![Six direction-by-direction stiffness differences derived from real archived synthetic FE results](figures/v08_six_axis_change_en.png)

The opposite signs are essential: model B is **not uniformly stiffer**. The result also does **not** contradict the utility of VTR as a practical experimental biomarker. An independent, held-out specimen-level added-value test is still required.

A newly executed V0.8 synthetic 1,728-tetrahedron FE experiment calculates a complete `6×6` generalized compliance. For one illustrative mixed load, the full-matrix energy is **13.051005 Nmm**; discarding off-diagonal compliance gives **13.435994 Nmm**. This demonstrates cross-axis coupling in the chosen synthetic model, not the strength of a patient bone.

## 4. Authentic paceval graphs and TINC

The archived project comprises **221 original function-text files** and their hashes; V0.7 adds **20** named multi-axis graphs; V0.8 adds **two** verified mixed-load energy graphs. The original V0.8 native SDK run employed a separately provided **paceval 4.25 Developer Linux library**. The present GitHub-layout release reorganizes the files, without changing the model or claiming new medical validation.

This compact checkout stores the unchanged original mathematical graph files in [`data/paceval_graphs.zip`](data/paceval_graphs.zip) rather than publishing hundreds of separate top-level files. `scripts/prepare_assets.py` checks the historical manifests and safely restores the original `functions/`, `audit_v07_functions/` and `audit_v08_functions/` directories *locally* for the original scripts. These generated folders are Git-ignored.

| Evidence | Status and scope |
|---|---|
| 221 historical graph hashes | Verified, historical source content preserved |
| 20 additional multiaxial paceval formulas | Evaluated by original paceval, independently cross-checked |
| 20 associated TINC intervals | Each encloses its independent fixed-input reference |
| 113,102-character long graph | 16/16 reference values enclosed in whole-graph and additive-block TINC checks |
| Four additional historic long FE energy blocks | 8/8 references enclosed per block |
| New small FE model and two complete energy graphs | Independently checked; 8/8 references enclosed per graph |
| Pure-Python scientific unit tests | 14/14 passed |
| Complete original V0.6 FE pipeline | Archived results retained; **not rerun** for this release |

TINC is numerical interval verification at particular input points, **not** proof of model correctness, patient uncertainty, FE-discretization bounds or clinical safety. The wrapper rejects invalid inputs, native arithmetic/domain errors and untrusted or inverted intervals. It may retry **only a provably exact top-level additive decomposition**, evaluating every block using original paceval TINC and summing bounds with outward rounding. It never silently substitutes Python for the SDK or declares an untrusted interval valid.

Independent checks and the precise limitations are in [`validation/VALIDATION_V08_EN.md`](validation/VALIDATION_V08_EN.md) and [`results/tinc_validation_v08.json`](results/tinc_validation_v08.json).

## 5. Compact GitHub structure

```text
paceval_Fracture_Load_Stability/
├── README.md
├── paceval_Fracture_Load_Stability_Whitepaper_EN.pdf
├── data/          # Historical graph ZIP, source illustration ZIP, calibration tables
├── docs/          # Research protocol, scientific references and figure validation
├── figures/       # English medical illustrations and FE figures
├── results/       # Historical and actual original-SDK numerical evidence
├── scripts/       # Asset preparation, reruns, TINC checks, PDF/figure generation
├── src/           # Original Python FE mechanics and ctypes paceval adapter
└── validation/    # Unit tests and independent verification
```

This is a **Python/SciPy FE research prototype with the real paceval SDK through ctypes**; it is not misrepresented as a newly implemented C++ solver. No proprietary `.so`, patient CT data or individual clinical measurement files are distributed.

## 6. Reproduction (Linux x86-64)

Install Python with NumPy and SciPy; `matplotlib`, `Pillow` and `reportlab` are needed only to rebuild the PDF and plots. Obtain the authentic paceval library separately and use it only under its applicable licensing terms.

```bash
cd paceval_Fracture_Load_Stability
python3 -m pip install -r src/requirements.txt

# Unpack and hash-check the complete original paceval graph texts.
python3 scripts/prepare_assets.py

# Check archived FE invariants and run independent numerical regression tests.
python3 validation/verify_archive.py
python3 -m unittest discover -s validation -p 'test_*.py' -v

# Actual paceval SDK tests, only with an authorized compatible runtime.
export PACEVAL_LIB=/absolute/path/libpaceval_linux_sharedLIB.so
bash scripts/run_checks.sh
```

The repository also includes the **original V0.8 English illustrated whitepaper** as a root PDF. To regenerate it, first install the document dependencies and run:

```bash
python3 -m pip install matplotlib pillow reportlab
python3 scripts/make_whitepaper_v08_en.py
```

The PDF/medical image builder reads the original explanatory artwork and V0.5 synthetic plot arrays from [`data/figure_source_assets_v05.zip`](data/figure_source_assets_v05.zip), with **English captions and labels**. No real patient records are needed. Do not mistake restored historical damage curves for newly calibrated failure mechanics.

For research teams repeating the **complete historical FE pipeline**, `bash scripts/run_all.sh` is provided; it **overwrites or regenerates result/graph files** and requires running in a separate *working copy*. Routine verification does not perform that run.

## 7. Experimental validation and collaboration concept

The necessary next experiment is **paired specimen-level data**: authorized CT/DICOM with calibration phantom and known coordinate systems, actual fracture and implant geometry, accurately matched test-fixture constraints, and six-axis force/displacement and failure data from the same specimens. A preregistered evaluation should compare **VTR-only**, **multiaxial stiffness**, and **separately calibrated nonlinear failure models** on an unchanged independent holdout. The null hypothesis of no additional benefit must be allowed.

[The study protocol](docs/STUDY_PROTOCOL_V07.md) uses **AO Research Institute Davos only as an illustrative possible research setting**. No collaboration, endorsement, contact, access agreement, personal representative or data sharing is implied. Patient load-clearance recommendations are explicitly out of scope.

### Core literature

- [2022 fracture-callus virtual mechanical testing](https://doi.org/10.1038/s41598-022-06267-8)
- [2025 CT-based digital-twin model assessment](https://doi.org/10.1016/j.jbiomech.2025.112492)
- [2026 dual-zone human callus modelling](https://doi.org/10.1115/1.4070473)
- [2026 validated FE/sensor comparison](https://doi.org/10.1016/j.jmbbm.2026.107614)
- [2021 mechanical stiffness-versus-failure distinction](https://doi.org/10.3389/fbioe.2020.593448)
- [Official paceval repository and documentation](https://github.com/paceval/paceval)

Detailed attribution and evidence limitations appear in [`docs/REFERENCES_VERIFIED_20261214.md`](docs/REFERENCES_VERIFIED_20261214.md). Rights for historic research files and illustrations must be verified before an actual **public** GitHub upload.
