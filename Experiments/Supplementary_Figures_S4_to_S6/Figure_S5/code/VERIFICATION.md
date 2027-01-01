# Verification, 2026-12-06

The bundle was rebuilt from a fresh copy outside the project, with `code/outputs/` removed first. The run took about 5 s with no errors. Running it in place gave identical outputs.

```bash
cp -Rp code <NEW_DIR>/code && rm -rf <NEW_DIR>/code/outputs
bash <NEW_DIR>/code/run_all.sh
```

## Panels against the PDFs placed in the .ai

`reference/placed_panels/` holds the panel PDFs placed in Fig_19geneCore_v2.ai (written 2026-12-06 08:06).

```bash
pdftoppm -r 300 -singlefile outputs/<panel>.pdf new
pdftoppm -r 300 -singlefile reference/placed_panels/<panel>.pdf placed
python3 verification/ppmdiff.py new.ppm placed.ppm
```

| Panel | Page size (pt) | 300 dpi render | Pixels differing |
|---|---|---|---|
| A `panel_heatmap_with_NT.pdf` | 536 x 330 | 2234 x 1375 | 0 of 3,071,750 |
| B `panel_lineage_scores.pdf` | 262 x 130 | 1092 x 542 | 0 of 591,864 |
| C `panel_holdout.pdf` | 262 x 200 | 1092 x 834 | 0 of 910,728 |

The PDF bytes differ only in the cairo creation date and the random font subset tag. `pdftotext` output is identical for each panel.

## Notes and value tables

Compared with `cmp` against `reference/caption_notes_original/`:

| File | Result |
|---|---|
| `A2_caption_note.txt` | identical |
| `A2_values.csv` | identical |
| `C3_caption_note.txt` | identical |
| `C3_values.csv` (observed mean and draws reaching it, 14 rows) | identical |
| `panel_heatmap_NT_displayed.csv` against `F6_NT_displayed.csv` | same 9 lineages, barcodes and n, scores equal to 1e-12 |

The seed-42 draw selects NT1 (n = 177), NT50, NT66, NT75, NT123, NT147, NT154, NT229 and NT230.

## Panels against the assembled figure

The .ai (sha256 600a20d8...) was rendered with pdftoppm and not modified.

```bash
AI=Fig_19geneCore_v2.ai
pdftoppm -r 200 -png -singlefile -x 70  -y 80   -W 1550 -H 1000 $AI ai_crop_panelA
pdftoppm -r 200 -png -singlefile -x 70  -y 1080 -W 790  -H 440  $AI ai_crop_panelB
pdftoppm -r 200 -png -singlefile -x 840 -y 1080 -W 790  -H 620  $AI ai_crop_panelC
for f in panel_heatmap_with_NT panel_lineage_scores panel_holdout; do pdftotext -raw outputs/$f.pdf -; done \
  | tr -s ' \n' '\n\n' | sed '/^$/d' | sort > tok_new.txt
pdftotext -raw $AI - | tr -s ' \n' '\n\n' | sed '/^$/d' | sort > tok_ai.txt
diff tok_new.txt tok_ai.txt
```

Text. The only tokens found in the .ai and not in the panels are the panel letters A, B and C. Two other lines differ because concatenating the panels joined two words. All lineage labels, n values, the 19 gene names, NT labels, strip labels, axis titles and ticks match. No label contains "clone", "clonal", "intraclonal" or "L5".

Visual. The crops in `verification/` match the regenerated panels in tile colours, point positions, intervals, grey clouds and dashed lines. The only visible difference is the typeface, Helvetica in R and HelveticaNeue-Light in the .ai. `layout/build_log_v2.txt` records 343 text frames re-faced and none resized. The .ai artwork boxes are slightly smaller than the PDF pages because one clipping group per panel was released.
