# Code for supplementary figure SydAddition1Clones (panels A to D)

Vander Velde et al., CloneSweeper, Cell Systems revision. Packaged 2026-12-06.
This folder rebuilds every panel PDF placed in `../SydAddition1Clones_V2.ai` from small
shipped tables. No file outside this folder is read.

Panel B uses 2,000 null draws (seed 42). This is the version plotted in the figure, and
every number in this folder comes from it. The 79 points in the .ai match the 2,000-draw
ratios to 0.00004 and the median bars sit at 0.9766 and 0.8552. A later 10,000-draw run
(`Revision_Response/Drive_Upload_WithinLineageHeterogeneity/`) was a precision check only.
Ratios moved by at most 0.012 and no conclusion changed, but its numbers (medians 0.975
and 0.860, p = 0.192) are not this figure's.

## What the folder regenerates

| Panel | Statistic | Figure | Placed PDF reproduced (`reference/placed_panels/`) |
| --- | --- | --- | --- |
| A | `scripts/A_genes/01_F_permutation.R`, then `02_kruskal_wallis.R`, `03_split_half.R`, `04_per_lineage_selection.R` | `scripts/AB_figure/16_paper_panels.R` | `panelA_heatmap.pdf` |
| B | `scripts/B_heterogeneity/01_heterogeneity_2000draws.R` | `scripts/AB_figure/16_paper_panels.R` | `panelB_heterogeneity.pdf` |
| C | `scripts/C_umap/01_purity_and_umap.R` | `scripts/C_umap/02_panelC_figure.R` | `panelC_umap.pdf` |
| D | `scripts/D_correlation/01_pseudobulk_from_counts.R` (check of the pinned matrices) | `scripts/D_correlation/build_panelD.sh`, which calls `pseudobulk_correlation_figure.R --from-csv` | `pseudobulk_correlation_side_by_side.pdf` |

Panels A and B share one script because they share one random number stream. Outputs go to
`outputs/panels/`, `outputs/tables/` and `outputs/verification/` (from
`scripts/verify_tables.R` and `scripts/verify_panels.R`). Each script header states its
method and parameters. `VERIFICATION.md` gives the check results.

Cells and lineages:

* Sample `orig.ident == "Enriched"`, 7,708 cells. Lineage identity for A and B is
  `Lineage_Barcode_w_Max_Count`, which non-targeted cells also carry.
* The seven targeted barcodes with >= 3 cells, sorted alphabetically, are Lineage 1 to 7.
  `scripts/common.R` stops unless this gives the published counts 4, 4, 14, 3, 115, 8, 10.
* A and B use lineages with >= 4 cells (79 lineages, 6 targeted and 73 non-targeted, 662
  cells). Lineage 4 (3 cells) is therefore absent from A and B. C and D use the 7 targeted
  lineages with >= 3 cells (158 cells), so Lineage 4 is present.
* NT1 to NT12 are the 12 largest non-targeted lineages with >= 4 cells, by size.
* Historical names (`clonal_memory_genes*.csv`, `intraclonal_heterogeneity.csv`, column
  `clone`) were kept for byte comparison with the originals. No rendered label uses them.

## How to run

```bash
bash run_all.sh
```

The run takes about 30 s on a laptop and needs no Seurat object. It was run on macOS 26.5.1
with R 4.6.1 and Seurat 6.0.1, SeuratObject 5.4.0, Matrix 1.7-5, ggplot2 4.0.3, dplyr 1.2.1,
tidyr 1.3.2, patchwork 1.3.2, RANN 2.6.3, uwot 0.2.5, irlba 2.4.1, reshape2 1.4.5, jsonlite
2.0.0 and png 0.1-9 (`outputs/session_info.txt`). Seurat is needed only for panel C's
re-embedding and panel D's check. `scripts/verify_panels.R` needs poppler's `pdftoppm`.
No Python is needed. Illustrator sets all type to HelveticaNeue-Light on assembly.

## Inputs

| Path | Contents and source |
| --- | --- |
| `inputs/metadata.csv`, `inputs/pca.csv` | per cell metadata and PCs 1 to 50, all 12,996 cells in object order |
| `inputs/panelA_lognorm_lineages_ge4.rds` | log-normalised RNA "data" layer, all 29,024 genes, the 662 cells of panels A and B (30 heatmap genes also in `panelA_heatmap_genes_expression.csv`) |
| `inputs/panel_gene_selection.csv` | the 30 genes selected on 2026-12-03, read by the extraction script |
| `inputs/panelCD_rna_316cells.rds` | RNA counts and data for the 158 targeted and 158 background cells of panel C |
| `inputs/panelC_umap_coordinates_published.csv` | the 316 plotted UMAP coordinates, recovered from the panel's source SVG |
| `inputs/panelD/` | the two pinned pseudobulk correlation matrices |
| `inputs/reference_from_seurat/` | panel C and panel D results computed on the Seurat object itself |
| `style/` | snapshots of the palette, `lineage_style.R` and `paper_figure_spec.json` |
| `reference/placed_panels/` | the four PDFs placed in Illustrator and panel C's source SVG |
| `reference/original_tables/` | the 2026-12-03 tables from `Revision_Response/PanelA_Candidates_2026-12-03/data/` |

The panel C coordinates were written by `scripts/C_umap/00_recover_published_coordinates.R`,
which `run_all.sh` does not run. The gene list and the panel D matrices were copied from
the project. `scripts/00_extract/00_extract_from_seurat.R` wrote all other files.

## Packaging changes

Each script header names the project script it was copied from. Changes:

* Absolute paths and temporary output folders were replaced by paths relative to this
  folder (`scripts/common.R`). Style files are read from `style/`.
* Scripts read the extracted tables in `inputs/` instead of the Seurat object.
* `01_F_permutation.R` lost a closing section that built a superseded heatmap. Console
  diagnostics were trimmed in `02_kruskal_wallis.R` and `03_split_half.R`. A dead
  `pdf_info()` loop was removed from `16_paper_panels.R`. Plot code is unchanged.
* `04_per_lineage_selection.R` writes "Lineage N" instead of "L N" in `clone_label`.
* `01_heterogeneity_2000draws.R` is a reconstruction, because the original script was
  deleted. It reproduces the original table (p-values identical, ratios to 2e-15).
* `01_purity_and_umap.R` runs only the 1x background ratio and writes tables, not plots.
* `00_recover_published_coordinates.R` and `02_panelC_figure.R` are new (see below).
* `pseudobulk_correlation_figure.R` gained one environment variable,
  `CLONESWEEPER_MATRIX_DIR`, which defaults to the original behaviour. `build_panelD.sh`
  calls this copy and no longer prints an Illustrator placement hint.
* The two verification scripts stop with an error on any unexpected difference. This
  was added on 2026-12-06, after the primary results were known.

## Layout change after packaging (2026-12-19)

Panel A's lineage labels now hang directly under the heatmap with no ticks. Each label is
centred on its lineage block and reads upward, ending just under the heatmap. They used to
hang from ticks set at two staggered heights. The heatmap, the cells shown and panel B are
unchanged.

* `scripts/AB_figure/16_paper_panels.R` makes the label strip only as tall as the longest
  label. The page shrinks from 5.25 to 4.4 in, so the heatmap keeps its size.
* In `../SydAddition1Clones_V2.ai` the panel is native Illustrator art, not a placed PDF, so
  the same change was made there directly: the 18 tick strokes and their clip groups were
  deleted and the label text frames moved up. Panels B to D, with their letters, then moved
  up 62.06 pt in all (47.19 + 8.87 + 6), leaving about 8 pt below the longest label. The PDF
  and PNG beside the .ai were re-exported (PNG at 300 dpi from the PDF).
* Earlier states are in `../previous_version/` with dated names: `before_flush_labels`
  (original), `with_ticks` (flush labels with ticks) and `noticks_draft`.
* `reference/placed_panels/panelA_heatmap.pdf` is still the original, so
  `verify_panels.R` now reports a difference for panel A in the label strip only.

## Upstream provenance

The extraction step is not needed to rerun. It regenerates `inputs/` from the 5.1 GB object
`seurat_strict_barcode_requirements.rds` (Seurat 6):

```bash
SEURAT_RDS=/path/to/seurat_strict_barcode_requirements.rds \
  Rscript scripts/00_extract/00_extract_from_seurat.R
```

Adding `EXTRACT_REFERENCE=1` also writes `inputs/reference_from_seurat/`. On 2026-12-06
the extracted `metadata.csv` and `pca.csv` were byte identical to those in
`Drive_Upload_WithinLineageHeterogeneity/inputs/`. Software for the extraction is in
`inputs/extract_sessionInfo.txt`.

The placed panel C was drawn on 2026-11-25 from the 2026-06-15 run of
`analysis/clone_separation/scripts/02_A2_subsampled_umap.R` (R 4.4, Seurat 5.1). The script
that drew it was not saved. Its 316 points match that run's own plot to 0.0007 UMAP units,
and its purity is that run's 1x result (0.7401, p = 0.000999). Current software reproduces
the purity exactly but not the UMAP layout (`outputs/tables/panelC_umap_rerun.csv`), so the
panel is drawn from the published coordinates. The placed legend reads
"Lineage 1 (4)". The figure uses "Lineage 1 (n = 4)", reproduced in
`outputs/panels/panelC_umap_n_labels.pdf`.
