"""F6 (added 22 December 2026): review-cluster bootstrap interval for the correlation of velocity (studies per year) with the decay ratio,
original run and corrected run, same rows as 05b_mem_extra.py (decay ratio at most 10).  2,000 resamples of reviews, seed 20261209.
Writes results/mem_cluster_r.json.  Needs MEM_DATA."""
import json, numpy as np, pandas as pd
from pathlib import Path
import sys; sys.path.insert(0, str(Path(__file__).parent)); from common import req
from scipy import stats
R = Path(__file__).parent.parent / "results"
pub = pd.read_csv(req("MEM_DATA") / "mem_decay_full.csv"); pv = pd.read_csv(req("MEM_DATA") / "mem_velocity_full.csv")
fx = pd.read_csv(R / "mem_decay_fixed.csv"); fv = pd.read_csv(R / "mem_velocity_fixed.csv")
rev = set(pub.review.str.replace(".rds", ".rda", regex=False)); fx = fx[fx.review.isin(rev)]; fv = fv[fv.review.isin(rev)]
pub["review"] = pub.review.str.replace(".rds", ".rda", regex=False); pv["review"] = pv.review.str.replace(".rds", ".rda", regex=False)
out = {}
for nm, d, v in (("published", pub, pv), ("corrected", fx, fv)):
    d = d.assign(dr=pd.to_numeric(d.decay_ratio, errors="coerce")); ne = d[d.dr.notna() & (d.dr <= 10)]
    m = v.merge(ne[["review", "analysis", "dr"]], on=["review", "analysis"])
    r, p = stats.pearsonr(m.studies_per_year, m.dr)
    m = m.assign(x=m.studies_per_year.astype(float), y=m.dr.astype(float)); m["xx"] = m.x ** 2; m["yy"] = m.y ** 2; m["xy"] = m.x * m.y; m["one"] = 1.0
    g = m.groupby("review")[["one", "x", "y", "xx", "yy", "xy"]].sum().to_numpy(); rng = np.random.default_rng(20261209)
    idx = rng.integers(0, len(g), (2000, len(g))); s = g[idx].sum(1); n_, sx, sy, sxx, syy, sxy = (s[:, i] for i in range(6))
    with np.errstate(all="ignore"): rb = (n_ * sxy - sx * sy) / np.sqrt((n_ * sxx - sx ** 2) * (n_ * syy - sy ** 2))
    rb = rb[np.isfinite(rb)]
    out[nm] = dict(n=int(len(m)), reviews=int(len(g)), pearson_r=round(float(r), 3), cluster_ci=[round(float(np.percentile(rb, 2.5)), 3), round(float(np.percentile(rb, 97.5)), 3)], resamples_used=int(len(rb)))
json.dump(out, open(R / "mem_cluster_r.json", "w"), indent=1); print(json.dumps(out, indent=1))
