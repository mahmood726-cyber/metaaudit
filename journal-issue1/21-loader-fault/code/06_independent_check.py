"""Independent Python re-implementation (numpy/scipy; none of the pipeline's code) of DL+Wald and REML+HKSJ(floor, t_{k-1})
for a seeded random sample of the 13,308 analyses in the corrected run; compares estimate, CI limits and the tier-1 verdict
with the R/metafor output stored in outputs/new/method_results.parquet."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats, optimize
sys.path.insert(0, str(Path(__file__).parent))
from common import load_all, PAPER, req
RC = req("PIPELINE_OUT") / "new"
A = pd.read_csv(PAPER / "results" / "true_analyses_fault_flags.csv")
mr = pd.read_parquet(RC / "method_results.parquet"); fl = pd.read_parquet(RC / "flips.parquet").set_index("ma_id")
dl = mr[mr.method == "DL"].set_index("ma_id"); rh = mr[mr.method == "REML_HKSJ_PI"].set_index("ma_id")
revs = load_all()

def effects(d, typ):
    if typ == "binary":
        a, n1, c, n2 = (d[x].to_numpy(float) for x in ("Experimental.cases", "Experimental.N", "Control.cases", "Control.N"))
        b, dd = n1 - a, n2 - c; z = (a == 0) | (b == 0) | (c == 0) | (dd == 0); k = np.where(z, .5, 0)
        a, b, c, dd = a + k, b + k, c + k, dd + k
        with np.errstate(all="ignore"): return np.log(a * dd / (b * c)), 1/a + 1/b + 1/c + 1/dd
    if typ == "continuous":
        m1, s1, n1, m2, s2, n2 = (d[x].to_numpy(float) for x in ("Experimental.mean", "Experimental.SD", "Experimental.N", "Control.mean", "Control.SD", "Control.N"))
        with np.errstate(all="ignore"): return m1 - m2, s1**2 / n1 + s2**2 / n2
    return d["GIV.Mean"].to_numpy(float), d["GIV.SE"].to_numpy(float) ** 2

def tau2_dl(y, v):
    w = 1 / v; mu = (w * y).sum() / w.sum(); Q = (w * (y - mu) ** 2).sum()
    return max(0.0, (Q - (len(y) - 1)) / (w.sum() - (w**2).sum() / w.sum())), Q
def tau2_reml(y, v):
    def nll(t):
        w = 1 / (v + t); mu = (w * y).sum() / w.sum()
        return 0.5 * (np.log(v + t).sum() + np.log(w.sum()) + (w * (y - mu) ** 2).sum())
    hi = max(10 * np.var(y), 10 * v.max(), 1.0)
    r = optimize.minimize_scalar(nll, bounds=(0, hi), method="bounded", options={"xatol": 1e-10})
    return 0.0 if nll(0.0) <= r.fun + 1e-12 else r.x
def pool(y, v, t):
    w = 1 / (v + t); mu = (w * y).sum() / w.sum(); return mu, np.sqrt(1 / w.sum()), w

rng = np.random.default_rng(20261209)
ids = rng.choice(fl.index.to_numpy(), size=1200, replace=False)
rows = []
for i in ids:
    m = A[A.ma_id == i].iloc[0]; d = revs[m.review]
    d = d[(d["Analysis.group"] == m.group) & (d["Analysis.number"] == m.number)]
    y, v = effects(d, m.fixed_type); ok = np.isfinite(y) & np.isfinite(v) & (v > 0); y, v = y[ok], v[ok]
    k = len(y)
    if k < 2 or not (rh.loc[i, "converged"] and dl.loc[i, "converged"]): continue
    t, _ = tau2_dl(y, v); mu, se, _ = pool(y, v, t); lo, hi = mu - 1.959964 * se, mu + 1.959964 * se
    tr = tau2_reml(y, v); mur, ser, w = pool(y, v, tr)
    q = max(1.0, (w * (y - mur) ** 2).sum() / (k - 1)); seh = ser * np.sqrt(q); tc = stats.t.ppf(.975, k - 1)
    rl, rhh = mur - tc * seh, mur + tc * seh
    sig = lambda a, b: not (a <= 0 <= b)
    rows.append(dict(ma_id=i, k=k, dl_est_err=abs(mu - dl.loc[i, "estimate"]), rh_est_err=abs(mur - rh.loc[i, "estimate"]),
        dl_ci_err=max(abs(lo - dl.loc[i, "ci_lo"]), abs(hi - dl.loc[i, "ci_hi"])) / max(1e-12, hi - lo),
        rh_ci_err=max(abs(rl - rh.loc[i, "ci_lo"]), abs(rhh - rh.loc[i, "ci_hi"])) / max(1e-12, rhh - rl),
        my_flip=sig(lo, hi) != sig(rl, rhh), r_flip=bool(fl.loc[i, "tier1_sig_flip"]) if pd.notna(fl.loc[i, "tier1_sig_flip"]) else None))
C = pd.DataFrame(rows); C.to_csv(PAPER / "results" / "independent_check.csv", index=False)
S = dict(sampled=len(ids), compared=len(C), flip_agree=int((C.my_flip == C.r_flip).sum()), flip_disagree=int((C.my_flip != C.r_flip).sum()),
         my_flips=int(C.my_flip.sum()), r_flips=int(C.r_flip.sum()),
         dl_est_max_err=float(C.dl_est_err.max()), rh_est_max_err=float(C.rh_est_err.max()),
         dl_ci_max_rel_err=float(C.dl_ci_err.max()), rh_ci_n_gt_1e4=int((C.rh_ci_err > 1e-4).sum()), rh_ci_max_rel_err=float(C.rh_ci_err.max()),
         rh_est_n_gt_1e5=int((C.rh_est_err > 1e-5).sum()))
json.dump(S, open(PAPER / "results" / "independent_check.json", "w"), indent=1); print(json.dumps(S, indent=1))
