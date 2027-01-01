#!/usr/bin/env bash
# Rebuild panels A-D of SydAddition1Clones_V2.ai from the shipped tables in inputs/.
# Does not need the 5.1 GB Seurat object. About 1 minute on a laptop.
# Panel PDFs land in outputs/panels/, every regenerated table in outputs/tables/.
set -euo pipefail
cd "$(dirname "$0")"
run() { echo; echo "== $*"; Rscript "$@"; }

# Panel A: gene selection chain, then panel B statistic (2,000 draws, seed 42; this is
# the version in the .ai), then the A and B figure, which must run after both.
run scripts/A_genes/01_F_permutation.R
run scripts/A_genes/02_kruskal_wallis.R
run scripts/A_genes/03_split_half.R
run scripts/A_genes/04_per_lineage_selection.R
run scripts/B_heterogeneity/01_heterogeneity_2000draws.R
run scripts/AB_figure/16_paper_panels.R

# Panel C: purity statistic and re-embedding from the 316 extracted cells, then the
# figure from the published embedding coordinates.
run scripts/C_umap/01_purity_and_umap.R
run scripts/C_umap/02_panelC_figure.R

# Panel D: pseudobulk correlation recomputed from counts (check only), then the figure
# from the pinned correlation matrices with the SydAddition1Clones_V2 settings.
run scripts/D_correlation/01_pseudobulk_from_counts.R
echo; echo "== scripts/D_correlation/build_panelD.sh"
bash scripts/D_correlation/build_panelD.sh

# Compare every regenerated table with the original it replaces, and every panel PDF
# with the PDF that was placed in Illustrator (300 dpi pixel comparison).
run scripts/verify_tables.R
if command -v pdftoppm > /dev/null; then
  run scripts/verify_panels.R
else
  echo "pdftoppm not found, skipping the pixel comparison (scripts/verify_panels.R)"
fi
Rscript -e 'suppressPackageStartupMessages(for (p in c("Seurat", "Matrix", "ggplot2", "dplyr", "tidyr", "patchwork", "RANN", "reshape2", "jsonlite", "png")) library(p, character.only = TRUE)); writeLines(capture.output(sessionInfo()), "outputs/session_info.txt")' \
  > /dev/null 2>&1 || true
echo; echo "Done. Panels in outputs/panels/, tables in outputs/tables/."
