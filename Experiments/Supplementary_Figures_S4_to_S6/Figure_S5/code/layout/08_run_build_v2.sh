#!/bin/bash
# Build Fig_19geneCore_v2.ai: panels A, B and C on the paper template.
# Leaves Fig_19geneCore.ai and the template alone.
set -euo pipefail
ROOT="<PROJECT_ROOT>"
TEMPLATE="$ROOT/Revision_Response/Paper_Figure_Template/PaperFigure_Template.ai"
OUTDIR="$ROOT/analysis/signature_19_core/outputs/illustrator"
WORK="$OUTDIR/Fig_19geneCore_v2.ai"
JSX="$ROOT/analysis/signature_19_core/scripts/08_build_Fig_v2.jsx"

for f in panel_heatmap_with_NT.pdf panel_lineage_scores.pdf panel_holdout.pdf; do
  [ -f "$OUTDIR/$f" ] || { echo "missing panel: $f"; exit 1; }
done
echo "copying template -> $(basename "$WORK")"
cp "$TEMPLATE" "$WORK"
echo "running the build in Illustrator..."
osascript -e "tell application id \"com.adobe.illustrator\" to do javascript (POSIX file \"$JSX\")" >/dev/null
echo; echo "---- build log ----"; cat "$OUTDIR/build_log_v2.txt"
