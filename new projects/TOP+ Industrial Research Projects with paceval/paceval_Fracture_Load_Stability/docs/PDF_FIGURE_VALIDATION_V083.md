# PDF figure and layout validation (V0.8.3 documentation update)

**Date:** 14 December 2026  
**Scope:** Physician-oriented illustrations, historical plots, whitepaper pagination, English labels, image resolution, links, scientific provenance.

## Findings corrected from the previous V0.8.2 PDF

1. A caption continued alone on page 4 after the clinical illustration on page 3. The revised 36-page PDF has no analogous orphan page.
2. Four clinical loading modes and three further mechanisms had been reduced to small multi-panel images with unreadable body labels. They have been re-typeset as larger English two-row medical figures, now on separate pages.
3. The synthetic two-zone callus figure now has a dedicated full-width explanatory page, with units and the synthetic nature of the threshold clearly stated.
4. FE tissue and damage figures were overpacked together with two force/damage plots. They now occupy four separate pages with legible axes, legends and captions.
5. Older English-rendered force/damage pictures could not be treated as exact numerical evidence because their plotting points were not sourced directly from the archived histories. These have been REPLACED, not merely enlarged, by graphs reconstructed exactly from the original saved V0.5 `summary.json` histories. The 3D figures likewise use the original V0.5 `mesh.npz` array. The earlier charts are not new FE solves.
6. The original medical artwork has been cropped for its image content, while labels have been composed independently in English. No residual German label boxes are used in the published clinical images.

## Exact data provenance

The file `data/figure_source_assets_v05.zip` includes the source illustrations and original synthetic numerical plotting arrays from the archived earlier research version, specifically:

- `cover.jpg`, `loads1.jpg`, `loads2.jpg`: source educational medical illustrations, not patient images.
- `results/mesh.npz`: archived 3D tetrahedral mesh, tissue regions and damage state.
- `results/summary.json`: archived compression history data (including reaction forces and maximum damage).

The script `scripts/render_medical_figures_en.py` regenerates the English illustration and plot files from these inputs. It does not rerun or alter the V0.8 FE model, paceval mathematical engine, original V0.8 function files, calibration results or validation evidence.

## Verification performed

- Whitepaper generated using `scripts/make_whitepaper_v08_en.py`.
- 36 pages rendered with MuPDF and selected image-heavy pages visually inspected at enlarged scale.
- Full-page text positions checked: no PDF text span lies outside the page bounds.
- Embedded figures on pages 4, 7-10, 12 and 26-29 are above approximately 200 pixels per printed inch.
- Image and caption pairs are kept together to avoid caption-only pages.
- The original 221 mathematical function files pass `validation/verify_archive.py` (23,743,011 expression characters and 387,179 archived evaluations reported).
- The existing 14 automated numerical/API error-handling unit tests pass; these tests were not added to support clinical claims.

## Scientific limits

The figures are educational/synthetic. Restoring and relabeling historical damage plots does not independently validate damage evolution, crack growth, clinical healing or safe weight bearing. Their provenance is V0.5, whereas the principal V0.8 mechanical computations are synthetic linear-elastic FE and original SDK numerical checks. The density-to-modulus unit ambiguity and missing paired CT/destructive test data remain unresolved. No clinical guidance, patient load clearance, model superiority or new physiological results follow from this documentation correction.

## GitHub layout update

For the compact GitHub release, `README.md` and the English PDF reside at repository root; the illustrative images are under `figures/`; the original V0.5 illustration and plotting-source data reside in `data/figure_source_assets_v05.zip`; and the regenerators reside in `scripts/`. This reorganizes files only and does not change mechanical input values.
