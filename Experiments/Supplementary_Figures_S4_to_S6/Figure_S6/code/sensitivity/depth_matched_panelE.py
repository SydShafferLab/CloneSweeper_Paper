"""Depth-matched rerun of the Figure 4 benchmark (SuppFig_ControlLibrary panels D and E).

Amendment 5, added 2026-12-06 after the primary results were known. The
gene-count statistic of panel E compares the deeper enrichment
library (median 30,002 UMIs over the shared genes) with the shallower control library
(median 20,715), and the count of significant genes depends on detection and test
power. This is a sensitivity analysis, not a replacement of the prespecified primary.

What changes relative to 02_benchmark.py, and nothing else:
  every cell of both libraries is downsampled to exactly TARGET_UMIS counts over the
  28,993 shared genes (multivariate hypergeometric, without replacement), so every cell
  has the same depth before normalization, ranking and testing. Every cell has at least
  10,046 counts over the shared genes, so no cell is dropped. TARGET_UMIS = 10,000
  matches the depth K3 uses for the 19-gene score.
What stays identical: the cell sets, the targeted foregrounds, the 2,000 frozen K3
draws per arm, the within-lineage subsample seeds, the test (ContrastEngine), min.pct,
the Bonferroni multiplier and the empirical p-value rules.

Writes outputs/depth_matched_draw_statistics.csv and outputs/depth_matched_benchmark.json.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

# Package copy of analysis/fig4_matched_control_benchmark/scripts/08_depth_matched.py.
# The only change: the engine and loaders come from the shipped single-file module
# (../SuppFig_ControlLibrary_figure_code.py) instead of _common.py, so this runs from
# the package's own inputs/ and writes to the package's outputs/.
import importlib.util
_spec = importlib.util.spec_from_file_location(
    "figcode", Path(__file__).resolve().parents[1] / "SuppFig_ControlLibrary_figure_code.py")
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)
(K3, MARKER_GENES, MULTIPLIER, NEGATIVE_CONTROL_GENE, N_DRAWS, N_TARGETED, N_TARGETED_NO_L5,
 OUT, SUBSAMPLE_SEED, ContrastEngine, load_control, load_enriched, load_universe, log_step,
 n_significant, py_pctl, require) = (
    _m.K3, _m.MARKER_GENES, _m.MULTIPLIER, _m.NEGATIVE_CONTROL_GENE, _m.N_DRAWS, _m.N_TARGETED,
    _m.N_TARGETED_NO_L5, _m.OUT, _m.SUBSAMPLE_SEED, _m.ContrastEngine, _m.load_control,
    _m.load_enriched, _m.load_universe, _m.log_step, _m.n_significant, _m.py_pctl, _m.require)

TARGET_UMIS = 10_000
THIN_SEED = 20261208          # one stream per library: [THIN_SEED, 0] enriched, [THIN_SEED, 1] control


def thin_columns(counts_csc, target, seed):
    """Downsample every cell (column) to exactly `target` counts, without replacement."""
    m = counts_csc.tocsc().astype(np.int64)
    m.sort_indices()
    rng = np.random.default_rng(seed)
    data = np.empty_like(m.data)
    for j in range(m.shape[1]):
        s, e = m.indptr[j], m.indptr[j + 1]
        col = m.data[s:e]
        require(int(col.sum()) >= target, f"cell {j} has fewer than {target} counts")
        data[s:e] = rng.multivariate_hypergeometric(col, target)
    out = sparse.csc_matrix((data, m.indices.copy(), m.indptr.copy()), shape=m.shape)
    out.eliminate_zeros()
    totals = np.asarray(out.sum(axis=0)).ravel()
    require(np.all(totals == target), "thinning did not conserve the target depth")
    return out


def summarise(result, gene_pos):
    row = {"n_sig": n_significant(result, MULTIPLIER)}
    for gene in MARKER_GENES:
        row[f"lfc_{gene}"] = float(result["lfc"][gene_pos[gene]])
    return row


def empirical(stat, observed, null):
    vals = np.asarray(null, dtype=np.float64)
    if stat == "n_sig":
        exceed = int(np.sum(vals >= observed)); tail = "one-sided (draw >= observed)"
    else:
        mean = float(vals.mean())
        exceed = int(np.sum(np.abs(vals - mean) >= abs(observed - mean)))
        tail = "two-sided about the null mean"
    return dict(observed=float(observed), null_mean=float(vals.mean()),
                null_median=float(np.median(vals)), null_p2_5=py_pctl(vals, 0.025),
                null_p97_5=py_pctl(vals, 0.975), n_draws_reaching=exceed,
                empirical_p=(1 + exceed) / (1 + vals.size), tail=tail,
                is_prespecified_negative_control=stat == f"lfc_{NEGATIVE_CONTROL_GENE}")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    uni = load_universe()
    genes = uni["gene"].to_numpy()
    gene_pos = {g: i for i, g in enumerate(genes)}

    log_step("thinning the enriched library")
    enr_counts, enr_genes, idx_all, idx_no_l5, _, _ = load_enriched(uni)
    enr_before = float(np.median(np.asarray(enr_counts.sum(axis=0)).ravel()))
    enr_engine = ContrastEngine(thin_columns(enr_counts, TARGET_UMIS, [THIN_SEED, 0]), enr_genes)

    observed = {}
    for arm, idx in (("all7", idx_all), ("no_l5", idx_no_l5)):
        res = enr_engine.contrast(idx)
        observed[arm] = summarise(res, gene_pos)
        observed[arm].update(n_foreground=int(res["n1"]), n_background=int(res["n2"]),
                             n_tested=int(res["tested"].sum()))
        log_step(f"  targeted {arm}: {observed[arm]['n_sig']} significant genes")

    log_step("thinning the control library")
    ctl_counts, lineage_of = load_control(uni)
    ctl_before = float(np.median(np.asarray(ctl_counts.sum(axis=0)).ravel()))
    ctl_engine = ContrastEngine(thin_columns(ctl_counts, TARGET_UMIS, [THIN_SEED, 1]), genes)
    cells_of = {lin: np.where(lineage_of == lin)[0] for lin in np.unique(lineage_of)}

    draws = pd.read_csv(K3 / "primary_matched_draws.csv")
    require(len(draws) == 2 * N_DRAWS)
    draws["drop_lineage5"] = draws["drop_lineage5"].astype(str) == "True"
    rows = []
    for arm, drop in (("all7", False), ("no_l5", True)):
        sub = draws.loc[draws["drop_lineage5"] == drop].reset_index(drop=True)
        expected_n = N_TARGETED_NO_L5 if drop else N_TARGETED
        log_step(f"  control draws, arm {arm}")
        for i, rec in enumerate(sub.itertuples(index=False)):
            lins = str(rec.lineages).split(";")
            sizes = [int(s) for s in str(rec.sizes).split(";")]
            # identical subsample to 02_benchmark.py: same seed keyed to arm and draw
            rng = np.random.default_rng([SUBSAMPLE_SEED, int(drop), int(rec.draw)])
            fg = np.concatenate([np.sort(rng.choice(cells_of[l], s, replace=False))
                                 for l, s in zip(lins, sizes)])
            require(fg.size == expected_n and np.unique(fg).size == expected_n)
            row = summarise(ctl_engine.contrast(fg), gene_pos)
            row.update(arm=arm, draw=int(rec.draw))
            rows.append(row)
            if (i + 1) % 500 == 0:
                log_step(f"    {i + 1}/{N_DRAWS}")
    null = pd.DataFrame(rows)
    null.to_csv(OUT / "depth_matched_draw_statistics.csv", index=False)

    summary = dict(
        amendment="5: depth-matched sensitivity, added 2026-12-06 after primary results were seen",
        target_umis=TARGET_UMIS, thin_seed=THIN_SEED, multiplier=MULTIPLIER,
        median_shared_gene_umis_before=dict(enriched=enr_before, control=ctl_before),
        arms={})
    primary = json.loads((OUT / "benchmark_summary.json").read_text())
    for arm in ("all7", "no_l5"):
        sub = null.loc[null["arm"] == arm]
        stats = {k: empirical(k, observed[arm][k], sub[k]) for k in ["n_sig"] + [f"lfc_{g}" for g in MARKER_GENES]}
        summary["arms"][arm] = dict(observed=observed[arm], statistics=stats,
            primary_empirical_p={k: primary["arms"][arm]["statistics"][k]["empirical_p"] for k in stats})
        for k in stats:
            log_step(f"  {arm} {k}: obs {stats[k]['observed']:.3f}, p {stats[k]['empirical_p']:.4f} "
                     f"(primary {summary['arms'][arm]['primary_empirical_p'][k]:.4f})")
    (OUT / "depth_matched_benchmark.json").write_text(json.dumps(summary, indent=1))
    log_step("wrote depth_matched_benchmark.json and depth_matched_draw_statistics.csv")


if __name__ == "__main__":
    main()
