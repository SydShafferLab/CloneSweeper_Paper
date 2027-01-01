# Figure 4 matched-control benchmark

> Panel letters: this document was written before the figure was laid out. Panel F
> here is panel E of SuppFig_ControlLibrary (gene count), and panel G here is panel D (markers).


Status: prespecification frozen 2026-12-06, before any control result was computed.
Parents: `control_lineage_fluctuation` (K3 frozen draws and QC), `robustness_drop_clone` (the
frozen Figure 4 contrast), `rv_enriched_joint_integration` (control QC and library harmonisation).

## 1. The question

Figure 4 characterises the targeted ("primed") lineages by contrasting them against the
non-targeted cells of the same library. Reviewer 3's objection is that an arbitrary expanded
lineage might produce the same contrast, so the panels describe lineage identity rather than
priming.

Question: if we take the Figure 4 analyses exactly as published and re-run them on sets of
control lineages that are matched to the targeted set, how often does a control set reproduce the
targeted result?

This is positional and inferential about the *contrast statistic only*. It does not re-derive any
biological claim and it does not replace Figure 4.

## 2. Which Figure 4 panels this covers

| Panel | What it shows | Benchmarkable here | Why |
| --- | --- | --- | --- |
| 4A | Volcano, primed vs non-primed, Wilcoxon + Bonferroni | yes | statistic = number of significant genes |
| 4B | DCT, PMEL, TYR normalised expression | yes | statistic = per-gene avg_log2FC |
| 4C | CD44, CD59 normalised expression | yes | same |
| 4D | MKI67 normalised expression | yes | same |
| 4E | GSEA Hallmark pathways | no | MSigDB Hallmark sets are not in this repository; no GSEA output was saved. Gene lists were not reconstructed by hand. |
| 4F-4H | SCENIC regulon AUC | no | SCENIC AUC exists for the Enriched sample only (`clone_regulons/outputs/auc_mtx.csv`). There is no control AUC matrix, and re-inferring regulons 2,000 times is not feasible. |
| 3E | Average log2FC across the two contrasts | derivative of 4A | carried by the 4A statistic |

Panels 4E and 4F-4H are out of scope and will be stated as out of scope, not silently omitted.

## 3. Null model: the K3 frozen draws, reused verbatim

The matched draws are not designed here. They are
`control_lineage_fluctuation/outputs/K3/primary_matched_draws.csv`, frozen 2026-09-15:

- 2,000 draws, each of 7 control lineages with sizes exactly 115, 14, 10, 8, 4, 4, 3,
  matching the seven targeted lineages cell for cell (158 cells per draw).
- Drawn from the control (`RV_review`) library's retained lineages under the K3 primary
  assignment rule (support 3, gap 3, runner-up 3).
- Both arms of the frozen file are used: `drop_lineage5 = False` (all 7) and `drop_lineage5 = True`.

The frozen draws are reused rather than generating new ones. This keeps this benchmark on
the same null the 19-gene result already uses, and removes any chance of a draw design tuned after
seeing an answer.

## 4. Contrast definition, applied identically to both arms

Each contrast is internal to one library: a set of lineage cells against the remaining cells of
the same library. Because both sides of every contrast come from the same library, the depth
difference between the libraries (median ~30,000 vs ~20,300 UMIs) cannot bias a fold change, and no
UMI thinning is applied. This is the reason the benchmark is run as a within-library contrast
rather than a cross-library one. *Corrected 2026-12-06:* depth can still bias the count of
significant genes, which depends on detection and test power, and that bias favours the deeper,
targeted library (see FIG4_BENCHMARK_REPORT.md, "Harmonisations").

| | Targeted (observed) | Control (each of 2,000 draws) |
| --- | --- | --- |
| Foreground | 158 cells of the 7 targeted lineages | 158 cells of the drawn 7 control lineages |
| Background | remaining Enriched QC-pass cells | remaining retained control cells |
| Library | Enriched, 7,708 QC-pass | RV_review, 6,689 retained |

## 5. Test, frozen to match the published panel

Seurat `FindMarkers` defaults as used by `robustness_drop_clone/scripts/01_drop_dominant_clone.R`:

- Normalisation `log1p(counts / total * 10,000)`.
- `avg_log2FC = log2(mean(CP10k_fg) + 1) - log2(mean(CP10k_bg) + 1)`.
- Wilcoxon rank-sum, normal approximation with tie and continuity correction.
- Gene kept if `max(pct_fg, pct_bg) >= 0.1` (Seurat `min.pct`).
- Significance at Bonferroni-adjusted p < 0.05.

Two harmonisations, each applied to both arms:

1. Gene universe. The two libraries were quantified against different CellRanger references
   (29,024 vs 38,606 features). The benchmark restricts both to the K3 common gene universe
   (`common_gene_universe.csv`). Without this, the two arms would be testing different gene sets.
2. Bonferroni multiplier. Seurat multiplies by the feature count of the object, which differs
   between libraries and would make significance *harder* in the control arm, a bias in favour of
   our own claim. The multiplier is fixed to the size of the common gene universe on both sides.

`N_COMMON_UNIVERSE` is therefore a constant of the benchmark, not a per-arm quantity.

## 6. Implementation check, run before any control draw

Before the benchmark runs, the Python Wilcoxon implementation is run on the published
contrast (170 barcode-positive vs 7,538 others, full 29,024-gene Enriched universe, Seurat's own
Bonferroni multiplier) and must reproduce
`robustness_drop_clone/outputs/E_DE_full.csv`:

- 332 significant genes exactly,
- `p_val` to relative tolerance 1e-3 on every tested gene (amendment 1),
- `avg_log2FC` to absolute tolerance 1e-9,
- `pct.1` / `pct.2` exactly.

If this check fails the benchmark does not run. It is the only thing standing between a
re-implementation and a silently different test. This applies a rule the project adopted
on 2026-12-04: check that an instrument reports the known answer on unmodified input before
trusting it on new input.

## 7. Prespecified statistics and decision rules

Per contrast:

- `n_sig`: genes with Bonferroni-adjusted p < 0.05.
- `log2fc_<gene>` for the six Figure 4B-D markers: DCT, PMEL, TYR, CD44, CD59, MKI67.

Reported per statistic:

- the null distribution over 2,000 draws (mean, 2.5th and 97.5th percentile, maximum),
- the targeted observed value,
- one-sided empirical p for `n_sig` (the claim is directional: more significant genes), as
  `(1 + #{draw >= observed}) / (1 + 2000)`,
- two-sided empirical p for each marker gene, as
  `(1 + #{|draw - null_mean| >= |observed - null_mean|}) / (1 + 2000)`, because the published
  direction differs per gene and MKI67 is explicitly a *null* claim in the manuscript.

MKI67 is prespecified as the negative control of this benchmark. Figure 4D's claim is that
primed cells are *indistinguishable* from the rest. A benchmark that declared MKI67 extreme would
be evidence the procedure manufactures extremity, not evidence for priming. MKI67 is expected to
sit inside the control band, and that expectation is recorded here before the result is seen.

Percentiles use the same `py_pctl` convention as the sibling analyses.

Prespecified sensitivity run (added by amendment 3). The first 200 draws of each arm are
recomputed with every cell of the selected lineages held out of both groups, and the resulting
`n_sig` null is compared with the primary null over the same 200 draws. If the two nulls disagree
enough to move the decision, the sensitivity result is reported as the primary one.

## 8. What this cannot show

- It cannot speak to 4E or 4F-4H (section 2).
- The control library is a different experiment, not a counterfactual of the enrichment. A control
  draw differs from the targeted set in library, in transduction, and in sequencing depth as well
  as in priming. The benchmark bounds how often lineage identity alone reproduces the Figure 4
  contrast; it does not isolate priming as the cause.
- The 115-cell Lineage 5 dominates the matched size vector, so every draw is likewise dominated by
  one large lineage. The `drop_lineage5` arm is the check on that, and it is reported alongside.
- If the control library is a single culture, control lineages are not independent replicates and
  the empirical p is optimistic. The culture metadata has been outstanding since September.

## 9. Placement in the figure

`scripts/05_place_panelsFG.jsx` places both panels into `SuppFig_ControlLibrary.ai`
(`Revision_Response/Illustrator_Assembly_2026-12-04/`). It is re-runnable and never saves.

- Panel F at (36, -482), panel G at (306, -482); letters on Layer 2 at y = -461.
- Both import with zero clipping groups, so every element is directly selectable: 286 items in
  panel F, 251 in panel G. This is the thing that made panel C painful, and it does not recur here
  because a boxplot is a few hundred paths rather than twelve thousand jittered markers.
- Letters D and E were left free. The 19-gene matched benchmark and the
  clonal-coherence panel (`rv_enriched_joint_integration/figures/PanelD_*`, `PanelE_*`) are built
  but not placed, and they belong between C and these two. Lettering these F and G means placing
  those later relabels nothing. The reserved space is the column right of panel C, x 306-576,
  y -215 to -455.
- The panels carry no explanatory text beyond what Figure 4B-D itself carries. The bootstrap bar,
  the meaning of the grey box and the MKI67 negative control all belong in the figure legend; the
  wording is in `reports/FIG4_BENCHMARK_REPORT.md`.

## 10. The single-file copy for collaborators

`Revision_Response/SuppFig_ControlLibrary_code/` is a self-contained folder for sharing outside
the repository: the one generated code file, the inputs it reads, the frozen results the panels are
drawn from, this design document and the report. Nothing outside the folder is read except Apple's
system fonts. 39 MB. It is generated
by `scripts/07_build_single_file.py`, which reads the real sources, applies a small set of explicit
edits (repository root, local imports, wrapping each panel script into a function) and concatenates
them. It is never edited by hand, and `run.sh` rebuilds it, so it cannot drift from the analysis.

The merge is verified by output, not by inspection: running the generated file redraws all four
panels and both sidecar JSONs pixel- and byte-identical to the ones in the repository.

It covers panels B, C, D and E. Panel A is a schematic finished by hand in Illustrator and is not
reproduced. Two R prerequisites are inputs rather than parts of the file: `09_control_umap.R`
(panel B's embedding) and `16_untransduced_random_groups.R` (panel C's untransduced row); both of
their outputs ship in the folder's `outputs/`.

The two count matrices are not bundled (103 MB for the Enriched matrix and 246 MB
for the control CellRanger run). They are sequencing data, not figure inputs, and only the `--check`
and `--all` modes need them. Those modes stop with a message naming the exact path rather than
falling back to a partial result. `MANIFEST.txt` lists every bundled file with its size.

Verified by copying the folder outside the repository, pointing `CLONESWEEPER_REPO` at a
non-existent path, and confirming all four panels come out pixel-identical.

## 11. Amendments

Amendment 4, 2026-12-06, after the results were seen. The panels originally drew
the targeted side as a single point, because the benchmark statistic is one contrast and there is
only one targeted set: the spread the grey box shows is spread across *which lineages you pick*,
and the targeted set is not a draw from that. That remains true, but the targeted estimate does
have a sampling uncertainty of its own, and not showing it understated how little 7 lineages pin
down. A bootstrap is therefore added:

- Resampling unit: the targeted lineage, not the cell. Cells within one lineage are clonally
  related, so a cell-level bootstrap would treat 158 correlated cells as 158 independent ones and
  understate the interval. This matches K3's own convention for the targeted interval in panel C.
- 2,000 resamples, seed recorded in `scripts/_common.py`; the background is held fixed, because it
  is the reference population and is not being resampled.
- It changes no p-value. Every empirical p in section 7 is unchanged and was verified
  unchanged after this was added. The bootstrap puts an interval on the point those p-values are
  about; it is not a second null.
- It is drawn as an interval through the diamond, not as a box. Two boxes side by side would
  invite the reading "do they overlap?", which is not the test here. The two spreads measure
  different things, and for CD44 the targeted interval is actually *wider* than the control
  distribution.
- `n_sig` is excluded. A lineage bootstrap repeats cells, and a rank-sum test is not defined on
  repeated observations. Panel F therefore keeps the single point, and the report says so.

Amendment 2, 2026-12-06, before any control result was computed. `primary_matched_draws.csv`
records which control lineages each draw selected and what size each contributed, but not which
cells K3 sampled inside a lineage larger than its slot (K3 line 297 takes `n` cells without
replacement; draw 0's 115-slot lineage has 138 cells). The cell-level subsample is therefore not
recoverable and is redrawn here, without replacement, from a seed recorded in
`scripts/02_benchmark.py` and keyed to the draw index so a re-run reproduces it. The frozen part of
the design (which lineages, and the exact size vector 115/14/10/8/4/4/3) is unchanged; only the
nuisance randomisation inside a lineage is new.

Amendment 3, 2026-12-06, before any control result was computed. K3 removes every cell of a
selected control lineage from its reference, not only the cells it sampled. Adopting that rule here
would make the rank-sum inexact, because the ranks are computed once over a fixed cell set and
cannot be recomputed per draw at this scale. The primary benchmark therefore uses no exclusion:
in both arms the foreground is a set of lineage cells and the background is every other cell of
that library. This is the closest analogue of what Figure 4 itself does, it is exact, and it is
symmetric across the two arms. It leaves the unsampled sister cells of a drawn lineage in the
control background, which shrinks the control contrast slightly, a bias in favour of our own
claim. Because the bias runs that way it is not left as a remark: section 7 adds a prespecified
sensitivity run in which the first 200 draws of each arm are recomputed with the whole selected
lineages held out of both groups, and the number of sister cells per arm is reported.

Amendment 1, 2026-12-06, before any control draw was computed. Section 6 originally required
`p_val` to relative tolerance 1e-6. The achieved agreement is 3.9e-4 at worst, on SAP18
(p = 2.7e-13); the median relative difference across all 11,586 tested genes is 8.2e-12. The
residual is the difference between R's and scipy's normal tail, not a difference in the test. The
tolerance is relaxed to 1e-3 and the requirement that the significant gene set be identical is
promoted from a consequence to an explicit pass condition, because that set, not the last digits of
a p-value, is what the benchmark acts on. Both conditions are asserted in
`scripts/01_implementation_check.py`.
