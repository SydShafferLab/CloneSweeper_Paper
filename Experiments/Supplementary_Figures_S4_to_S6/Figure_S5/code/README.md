# Code for Fig_19geneCore_v2 (the frozen 19-gene priming program)

Vander Velde et al., CloneSweeper, Cell Systems revision. The figure `../Fig_19geneCore_v2.ai` was assembled in Illustrator on 2026-12-06 from three panel PDFs. This folder regenerates those panel PDFs, their caption notes and their value tables from frozen tables. It needs nothing else from the project.

## What the folder regenerates

| Panel | Content | File placed in the .ai | Script |
|---|---|---|---|
| A | the 19 frozen genes (14 up, 5 down) in the 7 targeted lineages, NT1 and 8 random non-targeted (NT) lineages. Tile = mean log expression minus reference | `panel_heatmap_with_NT.pdf` | `scripts/04_illustrator_panels.R` |
| B | 19-gene priming program score per targeted lineage, with 95% cell-bootstrap interval | `panel_lineage_scores.pdf` | `scripts/07_panelC_fourband_style.R` |
| C | holdout test. Mean score after removing one lineage, or Lineage 5 and one more, against 2,000 size-matched control-lineage draws (200 plotted) | `panel_holdout.pdf` | `scripts/07_panelC_fourband_style.R` |

The scripts keep older panel letters internally. Script 04 calls the heatmap "panel B". Script 07 calls the score panel "panel A" (files `A2_*`) and the holdout panel "panel C" (files `C3_*`).

Other outputs in `code/outputs/`:

- `panel_heatmap_NT_displayed.csv` and `panel_heatmap_values.csv`: the 9 NT lineages and all 304 tiles of panel A
- `A2_caption_note.txt`, `A2_values.csv`: legend note and values for panel B
- `C3_caption_note.txt`, `C3_values.csv`: legend note for panel C, and per row the observed mean and the number of draws at or above it
- `sessionInfo.txt`: R session of the run

Panel C draws use the stored scores of the 214 control lineages with at least 3 cells and a fixed reference. The K3 benchmark instead subsamples cells and recomputes the reference. The all-seven null mean is 0.038 here and 0.039 in K3.

## How to run

```bash
bash code/run_all.sh     # from any directory, about 5 s
```

Requirements: R with ggplot2, dplyr, tidyr and tibble, built with cairo (`capabilities("cairo")` TRUE). The verified run used R 4.6.1 on macOS 26.5.1 (aarch64), ggplot2 4.0.3, dplyr 1.2.1, tidyr 1.3.2, tibble 3.3.1, scales 1.4.0 and cairo 1.18.6. Nothing outside `code/outputs/` is written.

Panel type is Helvetica 8 pt. Illustrator changed it to HelveticaNeue-Light at assembly. Without Helvetica, cairo substitutes another font, so pixel comparisons hold only on a Mac.

`reference/` holds the placed panel PDFs, original caption notes and values, and v1 legend drafts, whose "Panel B" text is the legend for v2 panel A. `layout/` records the Illustrator build and is not run.

## Inputs

All inputs are byte copies in `inputs/control_lineage_fluctuation/outputs/K3/`, from the K3 control-library benchmark.

| File | Content | Source |
|---|---|---|
| `frozen_primary_signature.csv` | the 19 genes, direction and `logFC_median` | copy of E2 `E2_robust_clone_level_signature.csv` |
| `lineage_key.csv` | barcode to Lineage 1 to 7 | K3 `04_program_comparison.py` |
| `lineage_scores_all_scenarios.csv` | per-lineage scores, all K3 scenarios (only `primary` is used) | K3 `04_program_comparison.py` |
| `primary_gene_by_lineage.csv` | per gene and lineage: mean_log, reference_log, difference | K3 `05_figure_and_verify.py` |

## Packaging changes

Scripts were copied from `analysis/signature_19_core/scripts/`. Each code edit is marked `PACKAGE EDIT`.

- Paths. The originals ran from `analysis/signature_19_core/` with `normalizePath("../..")` as root. The copies find `code/` from their own location, read `style/`, `scripts/_common.R` and `inputs/`, and write to `outputs/`. `core_paths()` in `_common.R` was changed the same way.
- `04_illustrator_panels.R`. Two unplaced panels were removed (`panel_heatmap_targeted.pdf`, `panel_leave_one_out_simple.pdf`). Neither used random numbers and both came after the NT draw. The two CSV outputs above were added.
- `07_panelC_fourband_style.R`. The unplaced renders `C3_fourband_style.pdf` and `A2_fourband_style.pdf` now go to a temporary file. The C3 render is kept because `geom_jitter()` draws from R's random stream at render time. Removing it would move the grey points of `panel_holdout.pdf`.
- Layout files. Absolute paths were replaced by `<PROJECT_ROOT>` and the shell script is not executable.
- Comments and documentation, including in `upstream/`, were edited for clarity. The only code change in `upstream/` is in K3 scripts 01 and 02, which now read the sequencing data folder from `CLONESWEEPER_DATA` or a placeholder path.

Project scripts 00, 01, 02, 03, 05 and 06 were not shipped because nothing they make is in the figure. Script 03 makes the same NT draw as panel A (`reference/caption_notes_original/F6_NT_displayed.csv`).

## Upstream provenance

`upstream/robustness_drop_clone/` (E2, not run here). `scripts/02_primed_pseudobulk.R` (run 2026-08-07, log in `provenance_records/`) wrote `E2_robust_clone_level_signature.csv` (sha256 a65e20f27d49e47fce37e5eb2771bd2413ec67104efb293218cf4260bcc7bce3). It compared 7 targeted-lineage pseudobulks (158 cells) with 7 size-matched non-targeted pseudobulks (7,538 cells) by edgeR TMM and limma-voom, over 50 random partitions (seeds 1001 to 1050, 3,727 genes). Genes passed if BH-adjusted p < 0.05 in at least 90% of partitions and higher in at least 6 or at most 1 of the 7 lineages. The 19 passing genes were frozen as the K3 primary program on 2026-09-15 (`reports/K3/PRESPECIFICATION.md`), before any control outcome was scored. `run.sh` runs only `01_drop_dominant_clone.R`, which writes `E_DE_full.csv` for audit tables.

`upstream/control_lineage_fluctuation/` (K3). `run.sh` runs scripts 03 to 06 under Python 3.12 with `requirements-k3.txt`. Scripts 01 and 02 (earlier K1/K2 analyses) do not feed this figure. `provenance_records/` holds the environment freeze, source hashes and verification record.

Rerunning either analysis needs the project layout and these inputs (paths from `VanderVelde_CloneHeterogeneity/` unless they start with `Shaffer_Lab/Data`). All were present on 2026-12-06, and every recorded hash matched.

| Input | Used by |
|---|---|
| `analysis/clone_separation/outputs/enriched_all.rds` (1.91 GB) | K3 03, E 01 and 02 |
| `analysis/clone_separation/outputs/targeted_subset.rds` | E 01 |
| `analysis/clone_separation/outputs/clone_key.csv` | K3 04, E 01 and 02 |
| `Shaffer_Lab/Data/RV_review/RV_review/outs/filtered_feature_bc_matrix.h5` | K3 04 |
| `Shaffer_Lab/Data/RV_review/barcode_run/combo_counts.txt`, `EB_output_modified.txt` | K3 04 |
| `Revision_Response/latest_from_drive/draft_accepted.txt` (21 target oligos) | K3 04 |
| `analysis/robustness_drop_clone/outputs/E_DE_full.csv` | K3 04, E 02 |
| `outputs/K3/frozen_primary_signature.csv` | K3 04 and 05, copied by hand from the E2 file |

K3 used numpy 2.3.5, pandas 2.2.3, scipy 1.18.1, rdata 1.1.0, h5py 3.16.0, scrublet 0.2.3, scikit-learn 1.9.1 and matplotlib 3.11.2 (`environment_freeze.txt`). It also writes `analysis/<namespace>/outputs/numbers.json`. E2 needs R with Seurat, limma and edgeR. The 2026-08-07 run used R 4.4.x and did not record package versions. E2 sources `analysis/lineage_style.R`, whose label format changed after August. This affects only E2's lineage key and figure labels. The `.rds` objects come from `analysis/clone_separation/scripts/00_prep.R`, which is not shipped.
