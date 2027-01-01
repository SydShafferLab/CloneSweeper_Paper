#!/usr/bin/env bash
# Regenerate the three panels of Fig_19geneCore_v2 and their caption notes / value tables.
#
#   bash run_all.sh            (from any directory; paths resolve from this file)
#
# Writes into code/outputs/:
#   panel_heatmap_with_NT.pdf      figure panel A   (scripts/04_illustrator_panels.R)
#   panel_heatmap_NT_displayed.csv the NT1 + 8 random (seed 42) lineages shown in panel A
#   panel_heatmap_values.csv       every tile of panel A
#   panel_lineage_scores.pdf       figure panel B   (scripts/07_panelC_fourband_style.R)
#   A2_caption_note.txt, A2_values.csv   panel B legend note and values
#   panel_holdout.pdf              figure panel C   (scripts/07_panelC_fourband_style.R)
#   C3_caption_note.txt, C3_values.csv   panel C legend note and values
#   sessionInfo.txt                R and package versions of this run
#
# Needs R >= 4.4 with ggplot2, dplyr, tidyr, tibble, and a cairo-capable R
# (capabilities("cairo") TRUE) for cairo_pdf. Reads only code/inputs/; touches nothing
# outside code/outputs/. Does not run Illustrator: the .ai assembly is documented in layout/.
set -euo pipefail
CODE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RSCRIPT="${RSCRIPT:-Rscript}"
mkdir -p "$CODE/outputs"

echo "== panel A: 19-gene heatmap, targeted and non-targeted lineages"
"$RSCRIPT" "$CODE/scripts/04_illustrator_panels.R"

echo "== panels B and C: lineage scores and holdout test"
"$RSCRIPT" "$CODE/scripts/07_panelC_fourband_style.R"

"$RSCRIPT" -e 'suppressPackageStartupMessages({library(ggplot2); library(dplyr); library(tidyr); library(tibble)}); cat("cairo:", capabilities("cairo"), "\n"); print(sessionInfo())' \
  > "$CODE/outputs/sessionInfo.txt"

echo
echo "done. outputs in $CODE/outputs:"
ls -1 "$CODE/outputs"
