"""Extra uncertainty for the MEM recomputation: p value and CI of velocity-decay r; review-cluster bootstrap CI of the median decay ratio."""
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
    m = v.merge(ne[["review", "analysis", "dr"]], on=["review", "analysis"]); r, p = stats.pearsonr(m.studies_per_year, m.dr)
    z = np.arctanh(r); se = 1 / np.sqrt(len(m) - 3)
    g = {k: x.dr.to_numpy() for k, x in ne.groupby("review")}; keys = list(g); rng = np.random.default_rng(20261209)
    meds = []; sh = []
    for _ in range(2000):
        s = np.concatenate([g[keys[i]] for i in rng.integers(0, len(keys), len(keys))]); meds.append(np.median(s)); sh.append((s < 1).mean())
    out[nm] = dict(n=len(ne), reviews=len(keys), pearson_r=round(float(r), 3), p=float(p), r_ci=[round(float(np.tanh(z - 1.96 * se)), 3), round(float(np.tanh(z + 1.96 * se)), 3)],
                   median=round(float(ne.dr.median()), 3), median_ci=[round(float(np.percentile(meds, 2.5)), 3), round(float(np.percentile(meds, 97.5)), 3)],
                   shrink_ci=[round(100 * float(np.percentile(sh, 2.5)), 1), round(100 * float(np.percentile(sh, 97.5)), 1)])
json.dump(out, open(R / "mem_extra.json", "w"), indent=1); print(json.dumps(out, indent=1))
