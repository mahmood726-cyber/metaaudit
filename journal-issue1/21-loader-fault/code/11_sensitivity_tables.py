"""Aggregate the estimator sensitivity run (10_sensitivity.R) into results/sensitivity.json.
Usage: python 11_sensitivity_tables.py <dir with sens_F.csv, sens_O.csv, ma_F.json, ma_O.json>
Per analysis, the verdict is 'interval excludes 0'.  Baseline DL_Wald; flip = verdict differs from baseline.
Intervals: 95% from resampling whole reviews (2,000 resamples, seed 20261209).  Also checks that the baseline and the
first article's comparator (REML_HKSJ_floor) reproduce the stored pipeline outputs (outputs/old, outputs/new)."""
import os, sys, json, gzip, shutil
from pathlib import Path
import numpy as np, pandas as pd
D = Path(sys.argv[1]); P = Path(__file__).resolve().parent.parent; RC = Path(os.environ["PIPELINE_OUT"])
BASE = "DL_Wald"
VARS = ["REML_HKSJ_floor", "REML_HKSJ_nofloor", "REML_Wald", "DL_HKSJ_floor", "DL_HKSJ_nofloor", "PM_HKSJ_floor", "PM_HKSJ_nofloor", "ML_Wald", "SJ_Wald"]
KB = ["k=2", "k=3", "k=4", "5-9", "10-19", "20+"]
kb = lambda k: pd.cut(k, [1, 2, 3, 4, 9, 19, 10**9], labels=KB)
def boot(rev, f, B=2000, seed=20261209):
    g = pd.DataFrame({"r": rev, "f": f.astype(int)}).groupby("r").f.agg(["sum", "count"]).to_numpy(); rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(g), (B, len(g))); s = g[idx, 0].sum(1) / g[idx, 1].sum(1)
    return [round(100 * float(np.percentile(s, 2.5)), 1), round(100 * float(np.percentile(s, 97.5)), 1)]
res = {}
for tag, stored in (("F", "new"), ("O", "old")):
    S = pd.read_csv(D / f"sens_{tag}.csv"); S["review"] = S.ma_id.str.split("__").str[0]
    mj = json.load(open(D / f"ma_{tag}.json")); meta = pd.DataFrame([dict(ma_id=m["ma_id"], scale=m["scale"]) for m in mj]).set_index("ma_id").scale
    shutil.rmtree(P / "results" / "sensitivity", ignore_errors=True) if tag == "F" else None
    (P / "results" / "sensitivity").mkdir(exist_ok=True)
    S.to_csv(P / "results" / "sensitivity" / f"sens_{tag}.csv.gz", index=False, compression="gzip")
    W = {c: S.pivot(index="ma_id", columns="variant", values=c) for c in ("est", "lo", "hi", "tau2", "k")}
    k = W["k"][BASE]; rev = pd.Series(W["est"].index.str.split("__").str[0], index=W["est"].index)
    sig = lambda v: (W["lo"][v] > 0) | (W["hi"][v] < 0)
    out = {"n_analyses_fitted": int(len(k)), "by_scale_n": meta.reindex(k.index).value_counts().to_dict()}
    # reproduction of the stored pipeline output
    mr = pd.read_parquet(RC / stored / "method_results.parquet")
    chk = {}
    for m, v in (("DL", BASE), ("REML_HKSJ_PI", "REML_HKSJ_floor")):
        s = mr[(mr.method == m) & mr.converged].set_index("ma_id")
        j = s.index.intersection(W["est"].index)
        chk[v] = dict(n_stored=int(len(s)), n_in_both=int(len(j)), max_abs_diff_est=float((W["est"].loc[j, v] - s.loc[j, "estimate"]).abs().max()),
                      max_abs_diff_lo=float((W["lo"].loc[j, v] - s.loc[j, "ci_lo"]).abs().max()), max_abs_diff_hi=float((W["hi"].loc[j, v] - s.loc[j, "ci_hi"]).abs().max()))
    out["reproduces_stored_pipeline_output"] = chk
    rows = {}
    for v in VARS:
        ok = W["est"][v].notna() & W["est"][BASE].notna(); f = (sig(v) != sig(BASE))[ok]; d = (np.sign(W["est"][v]) != np.sign(W["est"][BASE]))[ok]
        r = dict(n=int(ok.sum()), flips=int(f.sum()), pct=round(100 * float(f.mean()), 2), ci=boot(rev[ok], f),
                 lost=int((f & sig(BASE)[ok]).sum()), gained=int((f & ~sig(BASE)[ok]).sum()), direction_flips=int(d.sum()),
                 median_tau2=round(float(W["tau2"][v][ok].median()), 5), tau2_zero_pct=round(100 * float((W["tau2"][v][ok] == 0).mean()), 1))
        r["by_k"] = {str(b): dict(n=int(g.sum()), flips=int(f[g].sum()), pct=round(100 * float(f[g].mean()), 1)) for b, g in ((b, (kb(k[ok]) == b)) for b in KB)}
        g5 = (k[ok] >= 5); r["k_ge5"] = dict(n=int(g5.sum()), flips=int(f[g5].sum()), pct=round(100 * float(f[g5].mean()), 1), ci=boot(rev[ok][g5], f[g5]))
        r["by_scale"] = {s: dict(n=int(g.sum()), flips=int(f[g].sum()), pct=round(100 * float(f[g].mean()), 1)) for s, g in ((s, (meta.reindex(f.index) == s)) for s in sorted(meta.unique()))}
        rows[v] = r
    out["variants"] = rows
    out["baseline_tau2_zero_pct"] = round(100 * float((W["tau2"][BASE] == 0).mean()), 1)
    res[tag] = out
json.dump(res, open(P / "results" / "sensitivity.json", "w"), indent=1)
for tag in res:
    print(tag, res[tag]["n_analyses_fitted"], res[tag]["reproduces_stored_pipeline_output"])
    for v, r in res[tag]["variants"].items(): print(" ", v, r["n"], r["flips"], r["pct"], r["ci"], "k>=5", r["k_ge5"]["pct"], "k<5", r["by_k"]["k=2"]["pct"], "dir", r["direction_flips"])
