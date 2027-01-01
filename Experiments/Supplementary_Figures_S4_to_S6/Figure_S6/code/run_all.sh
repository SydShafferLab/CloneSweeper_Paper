#!/usr/bin/env bash
# Regenerate every data panel of SuppFig_ControlLibrary (B, C, D, E) from this folder
# alone, then check the result against the files this folder shipped (reference/).
#
#   bash run_all.sh            gate + full benchmark recompute + sensitivity runs + all panels (about 20 min)
#   bash run_all.sh --quick    redraw the four panels from the frozen results (seconds)
#   bash run_all.sh --with-r   first re-run 09_control_umap.R (panel B embedding;
#                              needs R 4.6 + Seurat 6.0.1), then the full run
#
# Nothing outside this folder is read, except macOS's /System/Library/Fonts/HelveticaNeue.ttc
# (not redistributable; on other systems the panels fall back to DejaVu Sans with a
# warning, and only the pixel check against reference/ will then fail).
set -euo pipefail
cd "$(dirname "$0")"

MODE="--all"
WITH_R=0
for arg in "$@"; do
  case "$arg" in
    --quick)  MODE="--panels-only" ;;
    --with-r) WITH_R=1 ;;
    *) echo "unknown option $arg" >&2; exit 2 ;;
  esac
done

# Exact versions used to produce and verify the shipped panels (2026-12-06).
PY="uv run --quiet --python 3.12 \
  --with numpy==2.5.5 --with scipy==1.18.1 --with pandas==3.1.2 \
  --with matplotlib==3.11.2 --with fonttools==4.69.1 --with pillow==13.0.0 \
  python3 -I"
export MPLCONFIGDIR="${MPLCONFIGDIR:-$PWD/.mplconfig}"

if [ "$WITH_R" = 1 ]; then
  echo "== 09_control_umap.R: control-only UMAP of the 12,064 QC-passing cells (panel B)"
  Rscript r_prerequisites/09_control_umap.R
fi

echo "== SuppFig_ControlLibrary_figure_code.py $MODE"
$PY SuppFig_ControlLibrary_figure_code.py "$MODE"

if [ "$MODE" = "--all" ]; then
  echo "== sensitivity/depth_matched_panelE.py: panel D/E benchmark with every cell downsampled to 10,000 UMIs"
  $PY sensitivity/depth_matched_panelE.py
fi

echo "== comparing with the shipped reference"
$PY verify_outputs.py .

# The 73 MB control-matrix cache written by --all is derived; drop it so the folder
# stays the size it shipped at. Set KEEP_CACHE=1 to keep it for a faster re-run.
if [ "${KEEP_CACHE:-0}" != 1 ]; then
  rm -f outputs/control_universe_counts.npz outputs/control_universe_cells.npy
fi
echo "done"
