"""Tables for the corrected re-analysis of cochrane-modern-re, from the existing pipeline outputs
(recompute/cochrane-modern-re/outputs/old and /new; produced earlier by recompute/run.sh) joined to the
fault flags from 01_fault_counts.py.  No pooling is done here."""
import json, sys, re
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from common import load_all, PAPER, req

RC = req("PIPELINE_OUT")   # outputs/ folder of the pipeline copy (contains old/ and new/)
R = PAPER / "results"
A = pd.read_csv(R / "true_analyses_fault_flags.csv"); O = pd.read_csv(R / "old_analyses.csv")
O["ma_id"] = O.review + "__A" + O.number.astype(str)
res = {}
def load(tag):
    f = pd.read_parquet(RC / tag / "flips.parquet"); m = pd.read_parquet(RC / tag / "method_results.parquet")
    dl = m[m.method == "DL"].set_index("ma_id"); rh = m[m.method == "REML_HKSJ_PI"].set_index("ma_id")
    f = f.set_index("ma_id")
    f["k"] = dl.k_effective.reindex(f.index)
    for c in ("estimate", "ci_lo", "ci_hi"):
        f["dl_" + c] = dl[c].reindex(f.index); f["rh_" + c] = rh[c].reindex(f.index)
    return f.reset_index(), m
fo, mo = load("old"); fn, mn = load("new")
assert set(fo.ma_id) <= set(O.ma_id) and set(fn.ma_id) <= set(A.ma_id), "ids not reconciled"
fo = fo.merge(O[["ma_id", "review", "old_type", "n_comparisons", "fixed_type_on_merged"]], on="ma_id")
fn = fn.merge(A[["ma_id", "review", "fixed_type", "old_type", "merged_in_old", "type_misread_in_old", "k_rows"]], on="ma_id")
res["ids"] = {"old_flip_rows": len(fo), "old_ids_in_old_analyses": True, "new_flip_rows": len(fn), "new_ids_in_true_analyses": True,
              "old_methods_rows": len(mo), "new_methods_rows": len(mn)}

def tier(df, t):
    s = df[t].dropna(); return dict(n=int(len(s)), flips=int((s == True).sum()), pct=round(100 * float((s == True).mean()), 2) if len(s) else None)  # noqa
def headline(df):
    return {t: tier(df, t) for t in ("tier1_sig_flip", "tier2_direction_flip", "tier3_mid_flip")}
res["headline_old"] = headline(fo); res["headline_new"] = headline(fn)
res["comparator_unconverged"] = {"old": int((fo.reason_code == "comparator_unconverged").sum()), "new": int((fn.reason_code == "comparator_unconverged").sum())}

# cluster bootstrap over reviews (tier 1)
def boot(df, B=2000, seed=20261209):
    d = df.dropna(subset=["tier1_sig_flip"]).copy(); d["f"] = d.tier1_sig_flip.astype(int)
    g = d.groupby("review").f.agg(["sum", "count"]).to_numpy(); rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(g), (B, len(g))); s = g[idx, 0].sum(1) / g[idx, 1].sum(1)
    return [round(100 * float(np.percentile(s, 2.5)), 1), round(100 * float(np.percentile(s, 97.5)), 1)]
res["bootstrap_ci_tier1"] = {"old": boot(fo), "new": boot(fn), "reviews_old": int(fo.review.nunique()), "reviews_new": int(fn.review.nunique())}

# strata
kbin = lambda k: pd.cut(k, [-1, 4, 9, 19, 10**9], labels=["k<5", "5-9", "10-19", "20+"])
fo["kbin"] = kbin(fo.k); fn["kbin"] = kbin(fn.k)
def by(df, col, t="tier1_sig_flip"):
    return {str(i): tier(g, t) for i, g in df.groupby(col, observed=True)}
res["tier1_by_k_old"] = by(fo, "kbin"); res["tier1_by_k_new"] = by(fn, "kbin")
res["tier1_by_type_old"] = by(fo, "old_type"); res["tier1_by_type_new"] = by(fn, "fixed_type")
for t in ("tier2_direction_flip", "tier3_mid_flip"):
    res[t + "_by_type_old"] = by(fo, "old_type", t); res[t + "_by_type_new"] = by(fn, "fixed_type", t)
res["tier1_by_type_k_new"] = {f"{a}|{b}": tier(g, "tier1_sig_flip") for (a, b), g in fn.groupby(["fixed_type", "kbin"], observed=True)}
res["tier1_by_type_k_old"] = {f"{a}|{b}": tier(g, "tier1_sig_flip") for (a, b), g in fo.groupby(["old_type", "kbin"], observed=True)}

# composition of the new analysed set by what the old loader did to it
fn["old_fault"] = np.select([fn.merged_in_old & fn.type_misread_in_old, fn.merged_in_old, fn.type_misread_in_old],
                            ["both", "merged only", "type only"], "neither")
res["new_set_by_old_fault"] = {k: dict(n_analyses=int(len(g)), **tier(g, "tier1_sig_flip")) for k, g in fn.groupby("old_fault")}
res["new_analyses_in_old_loaded_ids"] = None

# like-for-like: analyses untouched by either fault -> identical results?
cons = A.groupby(["review", "number"]).size().rename("nc").reset_index()
un = fn[fn.old_fault == "neither"].merge(A[["ma_id", "number"]], on="ma_id")
un["old_ma_id"] = un.review + "__A" + un.number.astype(str)
cmp_ = un.merge(fo, left_on="old_ma_id", right_on="ma_id", suffixes=("_n", "_o"))
res["like_for_like"] = {"new_unaffected_analysed": len(un), "also_analysed_in_old": len(cmp_),
    "identical_dl_estimate": int(np.isclose(cmp_.dl_estimate_n, cmp_.dl_estimate_o, rtol=1e-9, atol=1e-12, equal_nan=True).sum()),
    "identical_rh_ci": int((np.isclose(cmp_.rh_ci_lo_n, cmp_.rh_ci_lo_o, rtol=1e-9, atol=1e-12, equal_nan=True) & np.isclose(cmp_.rh_ci_hi_n, cmp_.rh_ci_hi_o, rtol=1e-9, atol=1e-12, equal_nan=True)).sum()),
    "identical_tier1": int((cmp_.tier1_sig_flip_n.astype(str) == cmp_.tier1_sig_flip_o.astype(str)).sum()),
    "tier1_unaffected_new": tier(un, "tier1_sig_flip"), "tier1_unaffected_old_same_ids": tier(cmp_.rename(columns={"tier1_sig_flip_o": "t"}).assign(tier1_sig_flip=lambda d: d.t), "tier1_sig_flip")}

# what old analyses were: share of old loaded analyses affected
fo["old_fault"] = np.select([fo.n_comparisons.gt(1) & fo.old_type.eq("binary") & fo.fixed_type_on_merged.ne("binary"), fo.n_comparisons.gt(1), fo.old_type.eq("binary") & fo.fixed_type_on_merged.ne("binary")],
                            ["both", "merged only", "type only"], "neither")
res["old_set_by_fault"] = {k: dict(n_analyses=int(len(g)), **tier(g, "tier1_sig_flip")) for k, g in fo.groupby("old_fault")}

# denominators / skipped
A["analysed_new"] = A.ma_id.isin(fn.ma_id) | A.ma_id.isin(pd.read_parquet(RC / "new" / "flips.parquet").ma_id)
skipped = A[~A.ma_id.isin(pd.read_parquet(RC / "new" / "flips.parquet").ma_id)]
res["new_denominator"] = {"true_analyses": len(A), "loaded": 13308, "skipped": len(skipped),
    "skipped_rows_lt2": int((skipped.k_rows < 2).sum()), "skipped_rows_ge2_but_lt2_valid": int((skipped.k_rows >= 2).sum()),
    "skipped_by_type": skipped.fixed_type.value_counts().to_dict(), "comparable_tier1": res["headline_new"]["tier1_sig_flip"]["n"]}
oskip = O[~O.ma_id.isin(fo.ma_id)]
res["old_denominator"] = {"old_analyses": len(O), "loaded": len(fo), "skipped": len(oskip), "skipped_rows_lt2": int((oskip.rows < 2).sum()),
                          "loaded_by_old_type": fo.old_type.value_counts().to_dict()}
res["new_loaded_by_type"] = fn.fixed_type.value_counts().to_dict()

# single-overall-estimate sensitivity (stored weights sum 99-101 % within analysis, as in the HKSJ-floor paper)
revs = load_all(); rows = []
need = set(fn.ma_id)
for (rid, g, n), d in pd.concat([df.assign(review=k) for k, df in revs.items()], ignore_index=True)[["review", "Analysis.group", "Analysis.number", "Weight", "Subgroup"]].groupby(["review", "Analysis.group", "Analysis.number"]):
    rows.append((f"{rid}__G{g}A{n}", float(d.Weight.sum()), d.Subgroup.astype(str).nunique(), d.Weight.notna().all()))
W = pd.DataFrame(rows, columns=["ma_id", "wsum", "n_subgroups", "all_weights"])
fn = fn.merge(W, on="ma_id", how="left"); fn["single_overall"] = fn.wsum.between(99, 101)
res["single_overall"] = {"n_loaded": int(fn.single_overall.sum()), "tier1": tier(fn[fn.single_overall], "tier1_sig_flip"),
    "tier2": tier(fn[fn.single_overall], "tier2_direction_flip"), "tier3": tier(fn[fn.single_overall], "tier3_mid_flip"),
    "not_single_overall_tier1": tier(fn[~fn.single_overall], "tier1_sig_flip"), "by_type": by(fn[fn.single_overall], "fixed_type"),
    "by_k": by(fn[fn.single_overall], "kbin")}
fn.to_csv(R / "new_flips_annotated.csv", index=False); fo.to_csv(R / "old_flips_annotated.csv", index=False)

# direction of the change in verdict: DL significant -> HKSJ not, or the reverse
def dirn(df):
    d = df.dropna(subset=["tier1_sig_flip"]); f = d[d.tier1_sig_flip == True]  # noqa
    dl_sig = ~((f.dl_ci_lo <= 0) & (0 <= f.dl_ci_hi))
    return {"flips": len(f), "lost_significance": int(dl_sig.sum()), "gained_significance": int((~dl_sig).sum())}
res["flip_direction_old"] = dirn(fo); res["flip_direction_new"] = dirn(fn)
json.dump(res, open(R / "reanalysis_tables.json", "w"), indent=1, default=str)
print(json.dumps(res, indent=1, default=str)[:9000])
