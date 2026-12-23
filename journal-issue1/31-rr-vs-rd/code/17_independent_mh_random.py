"""Independent Python check of the Mantel-Haenszel random-effects results (post hoc; added 23 Dec 2026).

Re-reads the raw .rda files and re-implements, without R or metafor, the algorithm of
"Statistical algorithms in Review Manager": inverse-variance weights 1/(v + tau2), DerSimonian-Laird tau2 with Q taken
about the Mantel-Haenszel fixed-effect estimate (computed on the raw counts), Wald z test. Study effects use the
same zero-cell rule (0.5 added to all four cells of a study with a zero cell or a full cell). Compares estimates and
verdicts with results/posthoc_mh_random.csv (columns mhre_*) and recomputes the disagreement rates.
Usage: PAIRWISE70_DIR=<folder of .rda> python 17_independent_mh_random.py
"""
import json, os, sys
from pathlib import Path
import numpy as np
import pandas as pd
import pyreadr
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
DATA = os.environ.get("PAIRWISE70_DIR")
if not DATA:
    sys.exit("set PAIRWISE70_DIR to the folder holding the Pairwise70 .rda files")


def effects(a, n1, c, n2, m):
    z = (a == 0) | (c == 0) | (a == n1) | (c == n2)
    d = np.where(z, 0.5, 0.0)
    a, n1, c, n2 = a + d, n1 + 2 * d, c + d, n2 + 2 * d
    if m == "RR":
        return np.log(a / n1) - np.log(c / n2), 1 / a - 1 / n1 + 1 / c - 1 / n2
    p1, p2 = a / n1, c / n2
    return p1 - p2, p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2


def mh(a, n1, c, n2, m):
    N = n1 + n2
    if m == "RR":
        R, S = np.sum(a * n2 / N), np.sum(c * n1 / N)
        return np.log(R / S) if R > 0 and S > 0 else np.nan
    return np.sum((a * n2 - c * n1) / N) / np.sum(n1 * n2 / N)


def pool(y, v, about):
    w = 1 / v
    Q = np.sum(w * (y - about) ** 2)
    tau2 = max(0.0, (Q - (len(y) - 1)) / (np.sum(w) - np.sum(w ** 2) / np.sum(w)))
    ws = 1 / (v + tau2)
    mu = np.sum(ws * y) / np.sum(ws)
    return mu, 2 * norm.sf(abs(mu) * np.sqrt(np.sum(ws)))


S = pd.read_csv(RES / "primary_set.csv")
ref = pd.read_csv(RES / "posthoc_mh_random.csv")
out, cur, frame = [], None, None
for r in S.itertuples():
    if r.review != cur:
        frame = next(iter(pyreadr.read_r(str(Path(DATA) / f"{r.review}.rda")).values())); cur = r.review
    x = frame[(frame["Analysis.group"] == r.group) & (frame["Analysis.number"] == r.number)]
    a, n1, c, n2 = (pd.to_numeric(x[k], errors="coerce").to_numpy(float) for k in
                    ("Experimental.cases", "Experimental.N", "Control.cases", "Control.N"))
    use = (np.isfinite(a) & np.isfinite(n1) & np.isfinite(c) & np.isfinite(n2) & (n1 > 0) & (n2 > 0)
           & (a >= 0) & (c >= 0) & (a <= n1) & (c <= n2))
    use &= ~(((a == 0) & (c == 0)) | ((a == n1) & (c == n2)))
    a, n1, c, n2 = a[use], n1[use], c[use], n2[use]
    assert len(a) == r.k_p1
    row = {"review": r.review, "group": r.group, "number": r.number}
    for m in ("RR", "RD"):
        y, v = effects(a, n1, c, n2, m)
        ok = np.isfinite(y) & np.isfinite(v) & (v > 0)
        raw = mh(a, n1, c, n2, m)
        row[f"{m}_est"], row[f"{m}_p"] = pool(y[ok], v[ok], raw) if np.isfinite(raw) else (np.nan, np.nan)
    out.append(row)
P = pd.DataFrame(out).merge(ref, on=["review", "group", "number"])
P = P[P.RR_p.notna() & P.RD_p.notna()]
ok_ref = P.mhre_RR_p.notna() & P.mhre_RD_p.notna()
assert ok_ref.all() and len(P) == int(ref.mhre_RR_p.notna().sum())
res = {
    "n_compared": int(len(P)),
    "max_abs_diff_est_RR": float(np.abs(P.RR_est - P.mhre_RR_est).max()),
    "max_abs_diff_est_RD": float(np.abs(P.RD_est - P.mhre_RD_est).max()),
    "verdict_mismatch_RR": int(((P.RR_p < .05) != (P.mhre_RR_p < .05)).sum()),
    "verdict_mismatch_RD": int(((P.RD_p < .05) != (P.mhre_RD_p < .05)).sum()),
    "sigx_python": int(((P.RR_p < .05) != (P.RD_p < .05)).sum()),
    "sigx_R": int(((P.mhre_RR_p < .05) != (P.mhre_RD_p < .05)).sum()),
    "dir_python": int((np.sign(P.RR_est) != np.sign(P.RD_est)).sum()),
    "dir_R": int((np.sign(P.mhre_RR_est) != np.sign(P.mhre_RD_est)).sum()),
}
(RES / "independent_mh_random.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
print(json.dumps(res, indent=2))
