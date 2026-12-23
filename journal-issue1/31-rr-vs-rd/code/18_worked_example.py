"""Constructed two-by-two illustration (not data from any review) and a check of the z-statistic share (post hoc, 23 Dec 2026).

Part 1: four invented studies (events are common, the counted event is the outcome of interest), pooled with inverse-variance weights (fixed effect, so that every step can be followed by hand),
        giving a significant RR and a non-significant RD. Writes results/worked_example.json.
Part 2: recomputes from results/primary_set.csv the share of significance disagreements in which at least one of the two
        z statistics (RR, RD; z from the REML P value) lies within 0.5 of 1.96. Writes results/z_share_check.json.
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import norm
RES = Path(__file__).resolve().parent.parent / "results"

# a = events treated, n1 = treated, c = events control, n2 = control
studies = [("A", 240, 400, 200, 400), ("B", 180, 300, 150, 300), ("C", 25, 100, 50, 100), ("D", 1, 60, 1, 60)]
a, n1, c, n2 = (np.array([s[i] for s in studies], float) for i in (1, 2, 3, 4))
lrr, vrr = np.log(a / n1) - np.log(c / n2), 1 / a - 1 / n1 + 1 / c - 1 / n2
p1, p2 = a / n1, c / n2
rd, vrd = p1 - p2, p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2
def fe(y, v):
    w = 1 / v; mu = (w * y).sum() / w.sum(); se = w.sum() ** -0.5
    return w, mu, se, mu / se, 2 * norm.sf(abs(mu / se))
wr, mr, ser, zr, pr = fe(lrr, vrr); wd, md, sed, zd, pd_ = fe(rd, vrd)
out = {"studies": [dict(zip(("id", "events_treated", "n_treated", "events_control", "n_control"), s)) for s in studies],
       "weight_share_RR": [float(x) for x in wr / wr.sum()], "weight_share_RD": [float(x) for x in wd / wd.sum()],
       "study_RR": [float(x) for x in np.exp(lrr)], "study_RD": [float(x) for x in rd],
       "pooled_RR": float(np.exp(mr)), "RR_lo": float(np.exp(mr - 1.96 * ser)), "RR_hi": float(np.exp(mr + 1.96 * ser)), "RR_z": float(zr), "RR_p": float(pr),
       "pooled_RD": float(md), "RD_lo": float(md - 1.96 * sed), "RD_hi": float(md + 1.96 * sed), "RD_z": float(zd), "RD_p": float(pd_)}
assert pr < 0.05 < pd_ and all(x > 0 for x in (a.min(), c.min()))
(RES / "worked_example.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out, indent=1))

S = pd.read_csv(RES / "primary_set.csv")
z1, z2 = norm.isf(S.reml_RR_p / 2), norm.isf(S.reml_RD_p / 2)
d = (S.reml_RR_p < .05) != (S.reml_RD_p < .05)
near = (np.abs(z1 - 1.96) < 0.5) | (np.abs(z2 - 1.96) < 0.5)
sh = {"n_discordant": int(d.sum()), "n_near": int((d & near).sum()), "share": float((d & near).sum() / d.sum()),
      "n_both_near": int((d & (np.abs(z1 - 1.96) < 0.5) & (np.abs(z2 - 1.96) < 0.5)).sum())}
sh["share_both"] = sh["n_both_near"] / sh["n_discordant"]
(RES / "z_share_check.json").write_text(json.dumps(sh, indent=2), encoding="utf-8"); print(sh)
