# Verification, 2026-12-06

## Rerun

The bundle was rebuilt from a fresh copy outside the project, with `outputs/` removed:

```bash
cp -R code "$OUTSIDE/code"
rm -rf "$OUTSIDE/code/outputs"
cd "$OUTSIDE/code" && bash run_all.sh
```

The run exited 0 in 26 s and printed "all tables match" and "all panels match". Both
verification scripts stop with an error on any unexpected difference. The Seurat object
was read once, by `scripts/00_extract/00_extract_from_seurat.R` with
`EXTRACT_REFERENCE=1`. No script, style file or `run_all.sh` contains an absolute path
(`grep -rn "/Users/\|/private/\|/tmp\|Dropbox"` returns nothing).

## Tables (`scripts/verify_tables.R`)

| Table | Result |
| --- | --- |
| `clonal_memory_genes.csv` (12,621 genes) | byte identical to 2026-12-03 |
| `clonal_memory_genes_tightened.csv` (878 genes) | byte identical |
| `clonal_memory_genes_reproducible.csv` (878 genes) | byte identical |
| `panel_gene_selection.csv` (30 genes) | identical except `clone_label` reads "Lineage N" for "L N" |
| `intraclonal_heterogeneity.csv` (2,000 draws) | barcodes, n and p_lower identical, ratio within 2e-15 |
| panel C purity | 0.7400843882 from the extract and on the object, p = 0.000999 |
| panel C UMAP, extract against object | max difference 5e-15 |
| panel D lineage matrix from counts | max difference 4e-16 |
| panel D pseudolineage matrix from counts | max difference 6e-16 |
| `inputs/metadata.csv`, `inputs/pca.csv` | byte identical to `Drive_Upload_WithinLineageHeterogeneity/inputs/` |

## Panels (`scripts/verify_panels.R`, 300 dpi)

| Panel | Result against the placed PDF |
| --- | --- |
| A | pixel identical (2234 x 1575 px) |
| B | pixel identical (1200 x 780 px) |
| C | 1.55% of pixels differ, all on anti-aliased edges (tolerance 3%). All 324 circles and all text origins within 0.01 pt |
| D | pixel identical (2184 x 505 px) |

The random elements reproduce exactly. These are the cells drawn for Lineage 5 and NT1 in
A, the jitter in B and the pseudolineage partition in D. Panel C differs because the script that drew it
was not saved. The replacement draws the same coordinates with cairo rather than Quartz.

## Against `SydAddition1Clones_V2.ai` (`pdftoppm -r 200`, PyMuPDF)

| Panel | Result |
| --- | --- |
| A | all text labels identical, heatmap and colour bar rasters identical |
| B | 79 point centres and sizes identical after translation (residual < 0.0001 pt), median bars at 0.9766 and 0.8552 |
| C | 324 circles within 0.013 pt, labels identical to `panelC_umap_n_labels.pdf` |
| D | 98 tiles within 0.0001 pt, colours within 0.0005, labels identical |

Panel B points in the .ai differ from the 2,000-draw ratios by at most 0.00004 and from the
10,000-draw ratios by up to 0.0095. The .ai therefore shows the 2,000-draw version.
