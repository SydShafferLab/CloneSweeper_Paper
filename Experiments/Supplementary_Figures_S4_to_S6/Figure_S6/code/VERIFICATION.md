# Verification, 2026-12-06

## 1. Regeneration from this folder

Each run used a fresh copy of the bundle outside the project.

| Command (from `code/`) | Files removed first | Result |
| --- | --- | --- |
| `bash run_all.sh` | none, but every Python output was rewritten during the run | exit 0, 25/25 files match, 20 min |
| `bash run_all.sh --quick` | `figures/` | exit 0, 25/25 files match |
| `bash run_all.sh --with-r --quick` | `figures/` and the two `09_control_umap.R` tables | exit 0, 25/25 files match, 23 s |

The gate reproduced the published Figure 4 contrast: 332 significant genes, identical set,
max error in avg_log2FC 1.6e-14, max relative error in p 3.9e-4.

`verify_outputs.py` gave these results:

| Files | Result |
| --- | --- |
| 13 tables in `outputs/` | byte-identical |
| `untransduced_random_group_scores.csv` | shipped copy, not regenerated (needs the 5.1 GB object) |
| 4 panel PNGs | pixel-identical |
| 4 panel PDFs | identical except `/CreationDate` and the embedded font timestamp |
| 3 panel SVGs | identical except the date stamp and random element ids |

Replacing one PDF and changing one digit in a JSON and one word in an SVG gave three failures.

Seeds: panel B UMAP `set.seed(42)`, panel C jitter `default_rng(42)`, Untransduced groups
`set.seed(42)`, draw subsamples `default_rng([20261206, arm, draw])`, lineage bootstrap
`default_rng([20261207, arm])`, depth matching `[20261208, library]`. Control lineages per
draw are read from the frozen K3 `primary_matched_draws.csv`.

## 2. Agreement with the Illustrator figure

A copy of the assembled figure was rendered (`pdftoppm -r 200`) and parsed with pdfplumber
0.11 and `pdfimages` (Poppler 26). Positions were compared with the regenerated SVGs by
least-squares linear maps.

| Panel | Result |
| --- | --- |
| B | scatter raster pixel-identical (1702 x 1236 px), 10 post-QC clusters listed |
| C | 655 grey dots matched (max residual 0.0008 pt), 7 targeted points within 0.0006 pt, row counts 258, 214, 183 |
| D | observed values, bootstrap intervals (3 decimals) and p-values match `benchmark_summary.json` |
| E | counts 298 and 333, box statistics, fliers (max residual 0.01 pt) and p = 0.14 and 0.004 match |

This comparison used the assembly file of 2026-12-04. The shipped `SuppFig_ControlLibrary.ai`
differs from it only in panel A text, the panel B legend position and the panel E arm title
("Excluding Lineage 5", as the code draws it).
