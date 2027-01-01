# New supplementary figures, Vander Velde et al., CloneSweeper (Cell Systems revision)

This folder holds three supplementary figures added in revision. Each has its final Illustrator
file, a PDF, a caption and the code that regenerates every data panel. Assembled 2026-12-06.

Supplementary figure numbers are not assigned yet. Each caption has `****` where the number goes.

## Contents

| Folder or file | Contents |
| --- | --- |
| `SuppFig_ControlLibrary/` | Untreated bottleneck control library: design (A), control UMAP (B), 19-gene score across populations (C), Figure 4 benchmark against control lineages (D, E). 644 MB |
| `SydAddition1Clones/` | Lineage memory: lineage memory gene heatmap (A), within-lineage heterogeneity (B), neighbor purity UMAP (C), pseudobulk correlation (D). 25 MB |
| `Fig_19geneCore/` | 19-gene priming program: heatmap with non-targeted lineages (A), per-lineage scores (B), holdout test (C). 28 MB |
| `Methods_additions_new_supplementary_figures.docx` | Methods text for these analyses, formatted with the manuscript's Word styles. |

Each figure folder contains:

| File | Contents |
| --- | --- |
| `<name>.ai` | Final figure. |
| `<name>.pdf` | PDF exported from the `.ai` in Illustrator. |
| `caption.txt` | Figure legend. |
| `code/` | Scripts, inputs and outputs. `code/README.md` maps each panel to its script and lists software versions. `code/VERIFICATION.md` records the rerun. |

## Rerunning

Each `code/run_all.sh` rebuilds its figure's panels from the files in its own folder.

| Figure | Command | Time | Requirements |
| --- | --- | --- | --- |
| SuppFig_ControlLibrary | `bash code/run_all.sh` | about 20 min (`--quick` redraws the panels in seconds) | `uv`, which installs pinned Python 3.12 packages. macOS Helvetica Neue for pixel identity. |
| SydAddition1Clones | `bash code/run_all.sh` | about 1 min | R 4.6 with ggplot2, dplyr, tidyr, patchwork, Seurat 6, RANN and uwot. Also `pdftoppm`. |
| Fig_19geneCore | `bash code/run_all.sh` | under 10 s | R 4.4 or later with ggplot2, dplyr, tidyr, tibble and cairo. |

The 5.1 GB Seurat object is not included. The few scripts that need it are marked in each
`code/README.md`, and their outputs are included as inputs.

## Verification

We rebuilt all three figures from fresh copies of this folder on 2026-12-06.

| Figure | Result |
| --- | --- |
| SuppFig_ControlLibrary | All 25 tables and panels matched the reference outputs, byte for byte or pixel for pixel. The published Figure 4 contrast (332 genes) was reproduced exactly. |
| SydAddition1Clones | Panels A, B and D were pixel identical to the placed panels. Panel C is drawn from the published UMAP coordinates and differed only on anti-aliased edges. All tables matched. |
| Fig_19geneCore | All three panels were pixel identical to the placed panels. |

Every value, n, label and p-value in the panels matches the final `.ai` files. The visible
differences are fonts and layout edits made in Illustrator.

Panel B of SydAddition1Clones uses 2,000 null draws, which is the version in the final figure.

## Where the Methods text goes

The Word file has six subsections. They fit into the manuscript Methods as follows.

| Subsection | Place it |
| --- | --- |
| Untreated bottleneck control and 10x scRNA-seq | after "Enrichment of primed cells and 10x scRNA-seq" |
| Analysis of the untreated bottleneck control library | after "Analysis of scRNA-seq and identification of CloneSweeper barcodes" |
| 19-gene priming program | after the control library analysis |
| Lineage memory genes | before "SCENIC analysis of inferred transcription factor activity" |
| Within-lineage heterogeneity | before SCENIC |
| Neighbor purity of targeted lineages | before SCENIC |

The pseudobulk correlation in SydAddition1Clones D is described in the existing Methods.
