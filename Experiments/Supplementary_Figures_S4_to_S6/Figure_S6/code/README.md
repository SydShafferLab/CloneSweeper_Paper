# SuppFig_ControlLibrary: code and data

This folder regenerates the data panels (B to E) of SuppFig_ControlLibrary (Vander Velde et
al., CloneSweeper, Cell Systems revision) from the files in this folder. Panel A is a
hand-drawn schematic. Rerun results are in `VERIFICATION.md`.

## What the folder regenerates

The panel files keep the letters of an earlier draft. `PanelF_*` is figure panel E and
`PanelG_*` is figure panel D. All functions are in `SuppFig_ControlLibrary_figure_code.py`.

| Panel | Content | Function | Panel files (`figures/`) | Data read (`outputs/`) |
| --- | --- | --- | --- | --- |
| B | Control library after QC, 12,064 cells, CellRanger clusters | `build_panel_b` | `PanelB_control_postQC_umap` | `control_only_umap_qcpass.csv`, `control_cellranger_umap.csv` (from `r_prerequisites/09_control_umap.R`) |
| C | 19-gene priming score, four groups | `build_panel_c` | `PanelC_19gene_score` | K3 `lineage_scores_all_scenarios.csv` (scenario `unthinned`), `untransduced_random_group_scores.csv` (from `r_prerequisites/16_untransduced_random_groups.R`) |
| D | Six Figure 4B to 4D markers, 2,000 control draws vs targeted | `build_panels_de` | `PanelG_fig4BCD_marker_benchmark` | `benchmark_summary.json`, `control_draw_statistics.csv` |
| E | Genes significant at Bonferroni p < 0.05, two arms | `build_panels_de` | `PanelF_fig4A_gene_count_benchmark` | same as D |

In full mode, `run_implementation_check` first reproduces the published Figure 4 contrast
(332 significant genes, identical set). `run_benchmark` then writes the panel D and E tables.
`run_tail_diagnostic` writes `tail_diagnostic.json` and `control_lineage_cluster8.csv`
(not plotted). `sensitivity/depth_matched_panelE.py` (amendment 5) reruns the benchmark with
every cell downsampled to 10,000 UMIs.

## How to run

```bash
bash run_all.sh            # gate, full benchmark, depth-matched sensitivity, all panels
bash run_all.sh --quick    # redraw the four panels from the results in outputs/ (about 10 s)
bash run_all.sh --with-r   # first rerun 09_control_umap.R, then the full run
```

Each run ends with `verify_outputs.py`, which compares `figures/` and `outputs/` with
`reference/` and exits non-zero on any difference. The full run took about 20 min on an Apple
silicon Mac. It writes a 73 MB cache that `run_all.sh` deletes unless `KEEP_CACHE=1`.

Requirements:

- `uv` 0.12.3, which provisions Python 3.12.13 with numpy 2.5.5, scipy 1.18.1, pandas 3.1.2,
  matplotlib 3.11.2, fonttools 4.69.1 and pillow 13.0.0 (pinned in `run_all.sh`).
- macOS, for `/System/Library/Fonts/HelveticaNeue.ttc` (not redistributable). Elsewhere the
  panels are drawn in DejaVu Sans with a warning, and only the pixel check fails.
- For the R scripts: R 4.6.1, Seurat 6.0.1, SeuratObject 5.4.0, uwot 0.2.5, irlba 2.4.1,
  RcppAnnoy 0.0.23, Matrix 1.7.5, ggplot2 4.0.3, patchwork 1.3.2, jsonlite 2.0.0, RANN 2.6.3.

`09_control_umap.R` runs from this folder in about 15 s. It also writes a diagnostic figure,
`figures/Fig_control_library_umap`, which is not in the supplementary figure.
`16_untransduced_random_groups.R` needs the manuscript's full Seurat object
(`seurat_strict_barcode_requirements.rds`, 5.1 GB, not shipped). Run it with
`SEURAT_STRICT_RDS=/path/to/object.rds Rscript r_prerequisites/16_untransduced_random_groups.R`.

## Inputs

All inputs are in `inputs/`, in the project's directory layout.

| File | Origin |
| --- | --- |
| `analysis/control_lineage_fluctuation/outputs/K3/*` | K3 analysis: cell QC and lineage calls (15,935 control and 7,708 Enriched cells), the 28,993-gene common universe, the 7 targeted lineages (158 cells), the 21 library barcodes, 2,000 frozen matched draws per arm, lineage scores, the 19 frozen genes, raw Enriched counts |
| `analysis/robustness_drop_clone/outputs/E_DE_full.csv` | Published Figure 4 contrast (Seurat FindMarkers, 170 vs 7,538 cells) |
| `analysis/rv_enriched_joint_integration/outputs/merged_raw.rds` | Merged Enriched and control object (258 MB) |
| `data/RV_review/outs/...` | CellRanger 10.0.0 output for the control library (GRCh38-2024-A, 38,606 features x 15,935 cells), with graph clusters and UMAP |
| `analysis/lineage_style.R`, `Revision_Response/Paper_Figure_Template/paper_figure_spec.json` | Lineage palette and house figure style |

## Packaging changes

Relative to the project copies:

1. `SuppFig_ControlLibrary_figure_code.py`: the fallback to an absolute project path was
   removed, the font cache moved from `/tmp` to `.font_cache/`, and the panels fall back to
   DejaVu Sans without HelveticaNeue. No computation changed.
2. `r_prerequisites/*.R`: absolute paths replaced by paths relative to the script. Script 16
   reads the Seurat object from `$SEURAT_STRICT_RDS`.
3. `sensitivity/depth_matched_panelE.py`: imports the engine from the figure script.
4. Added `run_all.sh`, `verify_outputs.py`, `reference/`, `upstream/`, this README,
   `VERIFICATION.md`, and three inputs (`merged_raw.rds`, the CellRanger `projection.csv`,
   `frozen_primary_signature.csv`).
5. Comments and documents were edited for wording only. The copy of
   `upstream/control_lineage_fluctuation/reports/K3/PRESPECIFICATION.md` therefore no longer
   matches the checksum of the frozen original (sha256 `c0d73cbf...`), which stays in the project.

## Upstream provenance

`upstream/` holds the scripts and design documents that produced the inputs. They are for
audit and do not run from this folder, because they read the full project folder and
multi-GB objects. To run them elsewhere, set `CLONESWEEPER_REPO` to the project folder
(`VanderVelde_CloneHeterogeneity`) and `CLONESWEEPER_DATA` to the sequencing data folder
(`RV_review`), or edit the placeholder paths at the top of each script.

| Folder | Produced | Needs to rerun |
| --- | --- | --- |
| `clone_separation/` | `enriched_all.rds` (1.9 GB), the 7 targeted lineages | `seurat_strict_barcode_requirements.rds` (5.1 GB) |
| `robustness_drop_clone/` | `E_DE_full.csv`, the 19-gene signature | `enriched_all.rds`, R with Seurat, limma and edgeR |
| `control_lineage_fluctuation/` (K3) | every `K3/*` input | `enriched_all.rds`, control CellRanger `.h5` and barcode tables, Python 3.12 per `requirements-k3.txt` |
| `rv_enriched_joint_integration/` | `merged_raw.rds`, originals of the R prerequisites and of the panel B and C code | `enriched_all.rds`, control matrix, K3 QC tables |
| `fig4_matched_control_benchmark/` | sources of the figure script (assembled by `07_build_single_file.py`), `08_depth_matched.py` | the inputs above |

Design documents: `FIG4_MATCHED_CONTROL_BENCHMARK.md` (panels D and E, with four amendments.
Its section 10 describes the earlier project copy, which did not bundle the count matrices),
`FIG4_BENCHMARK_REPORT.md`, `upstream/control_lineage_fluctuation/reports/K3/` and
`upstream/rv_enriched_joint_integration/RV_ENRICHED_JOINT_INTEGRATION.md`.

## Hand edits in the final figure

In `../SuppFig_ControlLibrary.ai` the panels were rescaled and repositioned, the panel B title
and a vertical cluster legend were added, panel C lost the dashed line and second x-axis line
and gained boxes around the row blocks, panel D sub-panels were evenly spaced, and text was
set in HelveticaNeue-Light. No data value, n or p-value was changed.
