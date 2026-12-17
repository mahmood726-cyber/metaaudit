"""Second implementation of the main analysis, in Python (no metafor), over every analysis.

It re-reads the raw .rda files, re-applies the study exclusions and the eligibility rule, computes the
study effects, pools them (own restricted-likelihood search for tau2; own Mantel-Haenszel formulas) and
compares the results with the R/metafor output in results/primary_set.csv. The list of which analyses are
binary is taken from inputs/, built by 00c_build_inputs.py (that list is an input here, not re-derived).

Usage: PAIRWISE70_DIR=<folder of .rda> python 07_independent_check.py
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadr
from scipy.optimize import minimize_scalar
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
DATA = os.environ.get("PAIRWISE70_DIR")
if not DATA:
    sys.exit("set PAIRWISE70_DIR to the folder holding the Pairwise70 .rda files")
Z = norm.ppf(0.975)


def rll(t, y, v):
    w = 1.0 / (v + t)
    mu = np.sum(w * y) / np.sum(w)
    return -0.5 * (np.sum(np.log(v + t)) + np.log(np.sum(w)) + np.sum(w * (y - mu) ** 2))


def reml(y, v):
    """Global maximum of the restricted likelihood: log grid, then bounded refinement."""
    upper = max(10 * np.var(y, ddof=1), 10 * v.max(), 1e-8)
    grid = np.concatenate([[0.0], upper * 10 ** np.linspace(-9, 0, 200)])
    values = [rll(t, y, v) for t in grid]
    j = int(np.argmax(values))
    lo, hi = grid[max(j - 1, 0)], grid[min(j + 1, len(grid) - 1)]
    opt = minimize_scalar(lambda t: -rll(t, y, v), bounds=(lo, hi), method="bounded",
                          options={"xatol": max(hi * 1e-12, 1e-16), "maxiter": 1000})
    best = max([(rll(opt.x, y, v), opt.x), (rll(0.0, y, v), 0.0), (values[j], grid[j])])[1]
    return best


def inverse_variance(y, v, tau2):
    w = 1.0 / (v + tau2)
    mu = np.sum(w * y) / np.sum(w)
    return mu, 2 * norm.sf(abs(mu) * np.sqrt(np.sum(w)))


def corrected(a, n1, c, n2):
    zero = (a == 0) | (c == 0) | (a == n1) | (c == n2)
    add = np.where(zero, 0.5, 0.0)
    return a + add, n1 + 2 * add, c + add, n2 + 2 * add


def study_effects(a, n1, c, n2, measure):
    a, n1, c, n2 = corrected(a, n1, c, n2)
    if measure == "RR":
        return np.log(a / n1) - np.log(c / n2), 1 / a - 1 / n1 + 1 / c - 1 / n2
    p1, p2 = a / n1, c / n2
    return p1 - p2, p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2


def mantel_haenszel(a, n1, c, n2, measure):
    n = n1 + n2
    if measure == "RR":
        r, s = np.sum(a * n2 / n), np.sum(c * n1 / n)
        if r <= 0 or s <= 0:
            return np.nan, np.nan
        est = np.log(r / s)
        var = np.sum((n1 * n2 * (a + c) - a * c * n) / n ** 2) / (r * s)
    else:
        den = np.sum(n1 * n2 / n)
        est = np.sum((a * n2 - c * n1) / n) / den
        p = (n1 ** 2 * c - n2 ** 2 * a + n1 * n2 * (n2 - n1) / 2) / n ** 2
        q = (a * (n2 - c) + c * (n1 - a)) / (2 * n)
        var = (est * np.sum(p) + np.sum(q)) / den ** 2
    if not var > 0:
        return est, np.nan
    return est, 2 * norm.sf(abs(est) / np.sqrt(var))


def main():
    flags = pd.read_csv(HERE.parent / "inputs" / "true_analyses_fault_flags.csv")
    binary = flags[flags.fixed_type == "binary"]
    rows = []
    measure = pd.read_csv(HERE.parent / "inputs" / "validation_by_analysis.csv")
    measure = {(r.review, r.group, r.number): r.fixed_measure for r in measure.itertuples()}
    stored_n = stored_ok = 0
    for review, want in binary.groupby("review"):
        frame = next(iter(pyreadr.read_r(str(Path(DATA) / f"{review}.rda")).values()))
        groups = {k: g for k, g in frame.groupby(["Analysis.group", "Analysis.number"])}
        for _, item in want.iterrows():
            x = groups[(item.group, item.number)]
            a, n1, c, n2 = (pd.to_numeric(x[k], errors="coerce").to_numpy(float) for k in
                            ("Experimental.cases", "Experimental.N", "Control.cases", "Control.N"))
            use = (np.isfinite(a) & np.isfinite(n1) & np.isfinite(c) & np.isfinite(n2)
                   & (n1 > 0) & (n2 > 0) & (a >= 0) & (c >= 0) & (a <= n1) & (c <= n2))
            sub = x["Subgroup.number"].dropna().nunique() if "Subgroup.number" in x else 0
            dup = x["Study"].astype(str)[use].duplicated().any()
            keep = use & ~(((a == 0) & (c == 0)) | ((a == n1) & (c == n2)))
            if keep.sum() < 3 or sub > 1 or dup:
                continue
            if measure.get((review, item.group, item.number)) == "RR":
                # data check: the review's own stored study risk ratio must be reproduced from the counts
                stored = pd.to_numeric(x["Mean"], errors="coerce").to_numpy(float)[keep]
                y, _ = study_effects(a[keep], n1[keep], c[keep], n2[keep], "RR")
                stored_n += len(y)
                stored_ok += int(np.sum(np.abs(np.exp(y) - stored) <= 0.01 * np.abs(stored)))
            a, n1, c, n2 = a[keep], n1[keep], c[keep], n2[keep]
            row = {"review": review, "group": int(item.group), "number": int(item.number), "k": int(keep.sum())}
            for m in ("RR", "RD"):
                y, v = study_effects(a, n1, c, n2, m)
                ok = np.isfinite(y) & np.isfinite(v) & (v > 0)
                y, v = y[ok], v[ok]
                t = reml(y, v)
                row[f"re_{m}_est"], row[f"re_{m}_p"] = inverse_variance(y, v, t)
                row[f"re_{m}_tau2"] = t
                row[f"fe_{m}_est"], row[f"fe_{m}_p"] = inverse_variance(y, v, 0.0)
                row[f"mh_{m}_est"], row[f"mh_{m}_p"] = mantel_haenszel(*corrected(a, n1, c, n2), m)
                row[f"mhraw_{m}_est"], row[f"mhraw_{m}_p"] = mantel_haenszel(a, n1, c, n2, m)
            rows.append(row)
    d = pd.DataFrame(rows)
    d.to_csv(RES / "independent_python.csv", index=False)

    main_set = pd.read_csv(RES / "primary_set.csv")
    j = d.merge(main_set, on=["review", "group", "number"], how="outer", indicator=True)
    both = j[j._merge == "both"]
    out = {"n_binary_input": int(len(binary)), "n_eligible_python": int(len(d)),
           "n_eligible_metafor": int(len(main_set)), "n_in_both": int(len(both)),
           "n_k_mismatch": int((both.k != both.k_p1).sum())}

    out["stored_rr_rows_checked"], out["stored_rr_rows_reproduced"] = stored_n, stored_ok

    def outcomes(p1, e1, p2, e2):
        return {"sigx": float(np.mean((p1 < .05) != (p2 < .05))),
                "dir": float(np.mean(np.sign(e1) != np.sign(e2)))}

    for m in ("RR", "RD"):
        out[f"re_{m}_max_abs_diff_est"] = float(np.abs(both[f"re_{m}_est"] - both[f"reml_{m}_est"]).max())
        out[f"re_{m}_n_diff_gt_1e5"] = int((np.abs(both[f"re_{m}_est"] - both[f"reml_{m}_est"]) > 1e-5).sum())
        out[f"re_{m}_verdict_mismatch"] = int(((both[f"re_{m}_p"] < .05) != (both[f"reml_{m}_p"] < .05)).sum())
        # metafor's rma.mh estimate uses the raw counts (add= affects only its study-level values): compare with "mhraw"
        px, ex = f"mhraw_{m}_p", f"mhraw_{m}_est"
        h = both[both[f"mh_{m}_p_y"].notna() & both[px].notna()]
        out[f"mh_{m}_n_compared"] = int(len(h))
        out[f"mh_{m}_max_abs_diff_est"] = float(np.abs(h[ex] - h[f"mh_{m}_est_y"]).max())
        out[f"mh_{m}_verdict_mismatch"] = int(((h[px] < .05) != (h[f"mh_{m}_p_y"] < .05)).sum())
    out["re_python"] = outcomes(d.re_RR_p, d.re_RR_est, d.re_RD_p, d.re_RD_est)
    out["re_metafor"] = outcomes(main_set.reml_RR_p, main_set.reml_RR_est, main_set.reml_RD_p, main_set.reml_RD_est)
    out["fe_python"] = outcomes(d.fe_RR_p, d.fe_RR_est, d.fe_RD_p, d.fe_RD_est)
    for tag in ("mh", "mhraw"):
        s = d.dropna(subset=[f"{tag}_RR_p", f"{tag}_RD_p"])
        out[f"{tag}_python"] = dict(outcomes(s[f"{tag}_RR_p"], s[f"{tag}_RR_est"], s[f"{tag}_RD_p"], s[f"{tag}_RD_est"]), n=int(len(s)))
    (RES / "independent_python.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
