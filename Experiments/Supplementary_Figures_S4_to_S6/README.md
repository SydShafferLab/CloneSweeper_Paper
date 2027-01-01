# Supplementary Figures S4 to S6, Vander Velde et al., CloneSweeper (Cell Systems revision)

This folder holds three supplementary figures and Supplementary Table 6 added in revision. Each figure folder has its final Illustrator file, PDF, PNG, caption, and the self-contained code bundle that regenerates every data panel.

## Contents

| Folder or file | Contents |
| --- | --- |
| `Figure_S4/` | Supplementary Figure 4 (clonal memory and within-lineage heterogeneity): lineage memory gene heatmap (A), within-lineage heterogeneity (B), neighbor purity UMAP (C), pseudobulk correlation (D). |
| `Figure_S5/` | Supplementary Figure 5 (19-gene priming program): heatmap with non-targeted lineages (A), per-lineage scores (B), lineage holdout test (C). |
| `Figure_S6/` | Supplementary Figure 6 (untreated bottleneck control library): experimental design (A), control UMAP (B), 19-gene score across populations (C), Figure 4 benchmark against control lineages (D, E). |
| `Supplementary_Table_6_Clonal_Memory_Genes.xlsx` | Supplementary Table 6: reproducible clonal memory genes across lineages. |
| `Methods_additions_new_supplementary_figures.docx` | Methods text for Figures S4 to S6, formatted with the manuscript's Word styles. |

Each figure folder contains:

| File | Contents |
| --- | --- |
| `Figure_S<N>.ai` | Final Illustrator figure. |
| `Figure_S<N>.pdf` | PDF exported from Illustrator. |
| `Figure_S<N>.png` | PNG exported from Illustrator. |
| `caption.txt` | Figure legend. |
| `code/` | Scripts, inputs, and outputs. `code/README.md` maps each panel to its script and lists software versions. `code/VERIFICATION.md` records the rerun. |

## Rerunning

Each `code/run_all.sh` rebuilds its figure's panels from the files in its own folder.

| Figure | Command | Time | Requirements |
| --- | --- | --- | --- |
| `Figure_S4` | `bash code/run_all.sh` | about 1 min | R 4.6 with ggplot2, dplyr, tidyr, patchwork, Seurat 6, RANN, and uwot. Also `pdftoppm`. |
| `Figure_S5` | `bash code/run_all.sh` | under 10 s | R 4.4 or later with ggplot2, dplyr, tidyr, tibble, and cairo. |
| `Figure_S6` | `bash code/run_all.sh` | about 20 min (`--quick` redraws the panels in seconds) | `uv`, which installs pinned Python 3.12 packages. macOS Helvetica Neue for pixel identity. |

The 5.1 GB Seurat object is not included. The few upstream extraction scripts that read it are marked in each `code/README.md`, and their extracted outputs are included in `inputs/`.

## Verification

We rebuilt all three figures from fresh copies of this folder.

| Figure | Result |
| --- | --- |
| `Figure_S4` | Panels A, B, and D were pixel identical to the placed panels. Panel C is drawn from the published UMAP coordinates and differed only on anti-aliased edges. All tables matched. |
| `Figure_S5` | All three panels were pixel identical to the placed panels. |
| `Figure_S6` | All 25 tables and panels matched the reference outputs, byte for byte or pixel for pixel. The published Figure 4 contrast (332 genes) was reproduced exactly. |

Every value, n, label, and p-value in the panels matches the final `.ai` files. The visible differences are fonts and layout edits made in Illustrator.

Panel B of Figure S4 uses 2,000 null draws, which is the version in the final figure.

## Where the Methods text goes

The Word file has six subsections that fit into the manuscript Methods as follows.

| Subsection | Place it |
| --- | --- |
| Untreated bottleneck control and 10x scRNA-seq | after "Enrichment of primed cells and 10x scRNA-seq" |
| Analysis of the untreated bottleneck control library | after "Analysis of scRNA-seq and identification of CloneSweeper barcodes" |
| 19-gene priming program | after the control library analysis |
| Lineage memory genes | before "SCENIC analysis of inferred transcription factor activity" |
| Within-lineage heterogeneity | before SCENIC |
| Neighbor purity of targeted lineages | before SCENIC |

The pseudobulk correlation in Figure S4D is described in the existing Methods.
