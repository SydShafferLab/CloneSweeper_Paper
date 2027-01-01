# Does a random set of control lineages reproduce Figure 4?

> Panel letters: this document was written before the figure was laid out. Panel F
> here is panel E of SuppFig_ControlLibrary (gene count), and panel G here is panel D (markers).


Analysis: `analysis/fig4_matched_control_benchmark`, 2026-12-06.
Design frozen before results: `FIG4_MATCHED_CONTROL_BENCHMARK.md`. Amendments 1 to 3 are
dated before any control draw was computed. Amendment 4 (the bootstrap interval) and amendment 5
(the depth-matched sensitivity) were added after the primary results were known.

## The short answer

Partly, and the split is informative. A random set of seven expanded control lineages reproduces
the size of the Figure 4 result (the number of significantly changed genes) but not its
content. The two markers carrying the manuscript's claim most directly, DCT (melanocyte
differentiation, down) and CD59 (mesenchymal, up), are beyond all 2,000 control draws. MKI67,
the prespecified negative control, sits in the middle of the control distribution, which is the
result the manuscript's own cell-cycle claim predicts.

## What was benchmarked, and what was not

Figure 4's panels were re-run on 2,000 draws of seven control lineages matched cell for cell to the
targeted lineages (sizes 115, 14, 10, 8, 4, 4, 3). The draws are K3's frozen
`primary_matched_draws.csv`, not a new design.

| Figure 4 panel | Benchmarked | Why not |
| --- | --- | --- |
| 4A volcano | yes, as the count of significant genes | |
| 4B DCT, PMEL, TYR | yes | |
| 4C CD44, CD59 | yes | |
| 4D MKI67 | yes, as a prespecified negative control | |
| 4E GSEA Hallmark | no | MSigDB Hallmark sets are not in this repository and no GSEA output was saved |
| 4F-4H SCENIC regulons | no | SCENIC AUC exists for the Enriched sample only; re-inferring regulons 2,000 times is not feasible |

4E and 4F-4H are therefore untested by this benchmark. They are not covered by the panels and
should not be described as if they were.

## How to read the two panels

Both are drawn as Figure 4B-D strips: one thin framed sub-panel per gene with its own y scale, the
gene name in italic above it, the p-value stacked beneath that, and the two groups on the x axis
with rotated labels. Boxes carry 1.5 x IQR whiskers and show outliers as open dots. The colours are
Figure 4's own, sampled from the rendered `Figure_4.ai`: grey `#767676` for the reference and rose
red `#BF6C78` for the group of interest. Panel G keeps Figure 4's grouping of the six genes, and
the bold letter over each group is written 4B / 4C / 4D rather than B / C / D, because the
supplementary figure has panel letters of its own.

The targeted side is not a box. In Figure 4 both sides of a comparison are distributions of
cells. Here the grey box is spread across *which seven lineages you pick*, and the targeted set is
not a draw from that. There is one targeted set, giving one contrast. Panel G does carry a
95% bootstrap interval on the targeted value (amendment 4, 2,000 resamples of the seven
lineages, since cells within a lineage are clonal and not independent), drawn as an interval
through the diamond rather than as a second box. The two spreads measure different things: for
CD44 the targeted interval (+0.20 to +1.74) is *wider* than the whole control distribution, and
reading the panel as "do the boxes overlap?" would be the wrong test. The test is where the diamond
falls in the grey box. The bootstrap changes no p-value, and every p-value was verified unchanged
after it was added. Panel F keeps a single point, because a lineage bootstrap repeats cells and a
rank-sum test is not defined on repeated observations.

## Panel F: Figure 4A's gene count

| Arm | Targeted | Control draws, mean | 95% of draws | Max of 2,000 | Reaching targeted | p |
| --- | --- | --- | --- | --- | --- | --- |
| All 7 targeted lineages | 298 | 191 | 46 to 353 | 496 | 275 / 2,000 | 0.138 |
| Excluding Lineage 5 | 333 | 21 | 1 to 130 | 459 | 7 / 2,000 | 0.004 |

The full seven-lineage count does not separate. One draw of seven expanded control lineages in
eight produces at least as many significantly changed genes as the targeted set does. This is a
real negative and it is drawn on the panel exactly as the separating results are.

It is also the expected behaviour of this statistic. A count of significant genes is driven by cell
number and by whether a draw happens to contain a transcriptionally distinct lineage, and the
control library contains 25 cluster-8-dominant lineages that supply exactly that. The count
measures how *loud* a contrast is, not whether it is the Figure 4 contrast.

The excluding-Lineage-5 arm does separate, and for a reason worth stating plainly: 43 control cells
almost never yield hundreds of significant genes, and the targeted 43 do. That is the arm where the
count carries information.

The two arms show very different control distributions. They are two matched nulls, not one
null drawn twice: the all-7 arm draws 158 control cells, the excluding-Lineage-5 arm draws 43.
`scripts/06_tail_diagnostic.py` separates the two causes.

*Cohort size sets the floor.* Median significant genes per draw falls from 209 (Q1 94, Q3 266)
at 158 cells to 8 (Q1 4, Q3 18) at 43; 27 of the 2,000 small draws produce no significant gene
at all. A 3.7-fold cut in cells costs a 26-fold cut in the median count, because Bonferroni over
28,993 genes is a hard bar for 43 cells.

*Cluster-8 lineages make the tail.* 33 of the 249 control lineages are cluster-8 dominant (a
majority of their retained cells in the control library's cluster 8, the population with no
counterpart in the Enriched sample). In the 43-cell arm, draws containing one have median 13 genes
against 6 without, and a maximum of 459 against 88, and all 25 of the 25 highest draws contain
one. In the 158-cell arm the same split does nothing (median 208 with, 210 without; 10 of the top
25), because at that size almost any draw clears the bar.

So the right-hand arm's p = 0.004 comes mostly from the null collapsing, not from the targeted
contrast strengthening. The targeted count nevertheless *rises*, 298 to 333, on 115 fewer cells,
which says Lineage 5 was diluting the contrast rather than carrying it.

We did not add a better-aimed statistic for 4A. The obvious candidate, scoring
each draw on the 332 published primed genes, is circular, because those genes were selected on the
targeted contrast itself. Adding it after seeing that the prespecified statistic came back null
would be exactly the selection the prespecification exists to prevent. The identity-level evidence
is carried by panel G below, and by the frozen 19-gene score already in panels C and D, which is
independent of this contrast and gives 0 / 2,000.

## Panel G: Figure 4B-D's markers (all seven targeted lineages)

| Gene | Figure 4 panel | Targeted avg log2FC | 95% of control draws | Draws reaching it | p |
| --- | --- | --- | --- | --- | --- |
| DCT | 4B | -1.105 | -0.663 to +0.542 | 0 / 2,000 | < 0.001 |
| PMEL | 4B | -0.258 | -0.287 to +0.796 | 84 / 2,000 | 0.042 |
| TYR | 4B | -0.266 | -0.261 to +0.333 | 100 / 2,000 | 0.051 |
| CD44 | 4C | +0.571 | -0.688 to +0.508 | 26 / 2,000 | 0.014 |
| CD59 | 4C | +0.350 | -0.265 to +0.161 | 0 / 2,000 | < 0.001 |
| MKI67 | 4D | -0.001 | -0.195 to +0.282 | 1,258 / 2,000 | 0.629 |

Excluding Lineage 5, the same six genes give DCT p = 0.038, PMEL p = 0.82, TYR p = 0.70,
CD44 p = 0.007, CD59 p < 0.001, MKI67 p = 0.87. CD44 and CD59 strengthen without the dominant
lineage; PMEL and TYR, the two weakest markers in the published figure, lose what separation they
had at 43 cells.

MKI67 is the result that makes the rest credible. It was prespecified as a negative control
before anything was computed, precisely because Figure 4D's claim is that primed cells are
*indistinguishable* from the rest. A benchmark that flagged MKI67 as extreme would be evidence that
the procedure manufactures extremity. It did not: the targeted value is -0.001 against a control
distribution centred on +0.067, with 1,258 of 2,000 draws further from the centre.

## Validation and sensitivity

The engine reproduces the published contrast. Before any control draw ran, the Python Wilcoxon
implementation was run on the published Figure 4 contrast (170 barcode-positive vs 7,538 others)
and returned 332 significant genes, the identical gene set, `avg_log2FC` to 1.5e-14 and the
same 11,586 tested genes. `run.sh` runs this gate first and stops on failure, so no benchmark can
run on an unvalidated implementation.

Matching Seurat took three non-obvious details, each checked against Seurat's output: ranks are taken
on the normalized layer (log1p(CP10k) is not monotone in raw count across cells, so ranking counts
gives a different test); the fold-change pseudocount is added to the group *sum*, not the mean; and
`pct.1`/`pct.2` are rounded to three decimals before the `min.pct` filter, which is what decides
the 11,586th gene.

Leaving sister cells in the background does not bias the result. The primary benchmark
leaves the unsampled sister cells of a drawn lineage in the control background (mean 188 cells, max
497). Recomputing the first 200 draws of each arm with every cell of the selected lineages held out
of both groups moves the control mean from 187 to 191 significant genes in the all-7 arm and from
22.5 to 23.4 in the no-L5 arm. Neither decision changes: all 7 remains non-separating (30 / 200
draws reach the observed 301), and excluding Lineage 5 remains separating (0 / 200 reach 334).

*Corrected 2026-12-06.* An earlier version of this run kept the ranks of the full cell set while
shrinking the background, which biased every excluded count upward (269 and 39 genes) and was read
here as evidence that the primary null is optimistic. The sensitivity run now removes the held-out
cells and re-ranks the rest, which matches an independent Mann-Whitney test. The primary benchmark
never used that code path and is unchanged.

## Harmonisations, stated because they are choices

Both libraries are restricted to the K3 common gene universe (28,993 genes), and the Bonferroni
multiplier is fixed to that number on both sides. Seurat multiplies by the object's own feature
count, which differs between the libraries (29,024 vs 38,606) and would have made significance
harder to reach in the control arm, again a bias in our favour, which is why it was removed.

Every contrast is internal to one library, so the depth difference between the libraries
(median ~30,000 vs ~20,300 UMIs) cannot bias a fold change. It can bias the count of significant
genes, because deeper cells detect more genes and give the rank-sum test more power, and the
deeper library is the targeted one. No UMI thinning is applied in the primary run. *Corrected 2026-12-06:* an earlier
version said depth cannot bias this comparison at all.

Depth-matched sensitivity (amendment 5, added after the primary results were known).
`scripts/08_depth_matched.py` downsamples every cell of both libraries to exactly 10,000 UMIs
over the shared genes (every cell has at least 10,046, so none is dropped) and reruns the
targeted contrast and all 2,000 draws per arm with the same draws and subsample seeds. The gene
counts fall in both libraries, and neither decision changes: all 7, 108 significant genes against
a control median of 101 (p = 0.43; primary 298, p = 0.14); excluding Lineage 5, 152 against 6
(p = 0.0075; primary 333, p = 0.004). Markers, all 7: DCT p = 0.0005, PMEL 0.051, TYR 0.022,
CD44 0.0075, CD59 0.003, MKI67 0.68. Excluding Lineage 5: DCT 0.054, PMEL 0.73, TYR 0.43,
CD44 0.0045, CD59 0.0015, MKI67 0.59. Results: `outputs/depth_matched_benchmark.json`.

## What this does not establish

A control draw differs from the targeted set in library, in transduction and in sequencing depth as
well as in priming. This benchmark bounds how often lineage identity alone reproduces the Figure 4
contrast; it does not isolate priming as the cause. And if the control library is a single culture,
its lineages are not independent replicates and every empirical p here is optimistic. The culture
metadata has been outstanding since September.
