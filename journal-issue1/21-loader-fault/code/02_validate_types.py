"""Validate the type rule against Cochrane's own study-level estimate (column Mean, natural scale).
For every study row with a stored Mean, recompute the study estimate from the raw columns with each
candidate effect measure of the assigned data type; an analysis is 'explained' by a type if one single
measure reproduces its stored Mean for the rows.  Compare the type assigned by the fixed rule with the
type assigned by the old rule (old group's type applied to the true analysis's rows)."""
import json, sys
import numpy as np, pandas as pd
from common import load_all, PAPER

TOL_REL, TOL_ABS = 1e-4, 1e-6

def candidates(d, typ):
    """dict name -> estimate array (natural scale) for rows of d under data type typ."""
    c = {}
    if typ == "binary":
        a, n1, cc, n2 = (d["Experimental.cases"].to_numpy(float), d["Experimental.N"].to_numpy(float),
                         d["Control.cases"].to_numpy(float), d["Control.N"].to_numpy(float))
        b, dd = n1 - a, n2 - cc
        zero = (a == 0) | (b == 0) | (cc == 0) | (dd == 0)
        both0 = ((a == 0) & (cc == 0)) | ((b == 0) & (dd == 0))
        k = np.where(zero, 0.5, 0.0)
        with np.errstate(all="ignore"):
            A, B, C, D = a + k, b + k, cc + k, dd + k
            OR = (A * D) / (B * C)
            RR = (A / (A + B)) / (C / (C + D))
            RD = a / n1 - cc / n2
            OR = np.where(both0, np.nan, OR); RR = np.where(both0, np.nan, RR)
            c["OR"], c["RR"], c["RD"] = OR, RR, RD
            oe, var = d["O.E"].to_numpy(float), d["Variance"].to_numpy(float)
            c["PetoOR"] = np.exp(oe / var)
    elif typ == "continuous":
        m1, s1, n1 = d["Experimental.mean"].to_numpy(float), d["Experimental.SD"].to_numpy(float), d["Experimental.N"].to_numpy(float)
        m2, s2, n2 = d["Control.mean"].to_numpy(float), d["Control.SD"].to_numpy(float), d["Control.N"].to_numpy(float)
        with np.errstate(all="ignore"):
            md = m1 - m2
            sp = np.sqrt(((n1 - 1) * s1**2 + (n2 - 1) * s2**2) / (n1 + n2 - 2))
            J = 1 - 3 / (4 * (n1 + n2 - 2) - 1)
            c["MD"], c["SMD"] = md, md / sp * J
    else:
        g = d["GIV.Mean"].to_numpy(float)
        with np.errstate(all="ignore"):
            c["GIV"], c["expGIV"] = g, np.exp(g)
    return c

def match(est, mean):
    ok = np.isfinite(est) & np.isfinite(mean)
    return ok & (np.abs(est - mean) <= TOL_ABS + TOL_REL * np.abs(mean))

def best(d, typ):
    mean = d["Mean"].to_numpy(float)
    assess = np.isfinite(mean)
    if assess.sum() == 0:
        return None
    res = {n: match(e, mean) for n, e in candidates(d, typ).items()}
    n, m = max(res.items(), key=lambda kv: kv[1].sum())
    nz = 0
    if typ == "binary":
        cells = np.vstack([d["Experimental.cases"], d["Experimental.N"] - d["Experimental.cases"],
                           d["Control.cases"], d["Control.N"] - d["Control.cases"]]).astype(float)
        zero = (cells == 0).any(axis=0)
        nz = int((assess & ~m & zero).sum())
    return dict(measure=n, n_assess=int(assess.sum()), n_match=int(m.sum()), unmatched_with_zero_cell=nz)

A = pd.read_csv(PAPER / "results" / "true_analyses_fault_flags.csv")
revs = load_all()
out = []
for (rid, g, num), meta in A.groupby(["review", "group", "number"]):
    d = revs[rid]
    d = d[(d["Analysis.group"] == g) & (d["Analysis.number"] == num)]
    ft, ot = meta.fixed_type.iloc[0], meta.old_type.iloc[0]
    rf = best(d, ft); ro = best(d, ot) if ot != ft else rf
    if rf is None: continue
    out.append(dict(review=rid, group=g, number=num, fixed_type=ft, old_type=ot,
                    n_assess=rf["n_assess"], fixed_measure=rf["measure"], fixed_match=rf["n_match"],
                    old_measure=ro["measure"], old_match=ro["n_match"], fixed_unmatched_zero=rf["unmatched_with_zero_cell"]))
V = pd.DataFrame(out)
V.to_csv(PAPER / "results" / "validation_by_analysis.csv", index=False)

def summ(df, typ_col, match_col):
    r = {}
    for t, s in df.groupby(typ_col):
        r[t] = dict(analyses=len(s), rows_assessable=int(s.n_assess.sum()), rows_matched=int(s[match_col].sum()),
                    row_match_pct=round(100 * s[match_col].sum() / s.n_assess.sum(), 2),
                    analyses_all_rows_match=int((s[match_col] == s.n_assess).sum()),
                    analyses_all_rows_match_pct=round(100 * (s[match_col] == s.n_assess).mean(), 2))
    return r
S = {"tolerance": dict(rel=TOL_REL, abs=TOL_ABS),
     "assessable_analyses": len(V), "true_analyses": len(A),
     "fixed_rule_by_type": summ(V, "fixed_type", "fixed_match")}
mis = V[V.fixed_type != V.old_type]
S["misread_subset_n"] = len(mis)
S["misread_under_fixed_rule"] = summ(mis, "fixed_type", "fixed_match")
S["misread_under_old_rule"] = summ(mis, "old_type", "old_match")
S["all_under_old_rule"] = dict(rows_assessable=int(V.n_assess.sum()), rows_matched=int(V.old_match.sum()),
                               row_match_pct=round(100 * V.old_match.sum() / V.n_assess.sum(), 2))
S["all_under_fixed_rule"] = dict(rows_assessable=int(V.n_assess.sum()), rows_matched=int(V.fixed_match.sum()),
                                 row_match_pct=round(100 * V.fixed_match.sum() / V.n_assess.sum(), 2))
bb = V[V.fixed_type == "binary"]
S["binary_unmatched_rows"] = int((bb.n_assess - bb.fixed_match).sum())
S["binary_unmatched_rows_with_zero_cell"] = int(bb.fixed_unmatched_zero.sum())
S["binary_analyses_with_unmatched_row"] = int((bb.n_assess > bb.fixed_match).sum())
S["binary_reviews_with_unmatched_row"] = int(bb[bb.n_assess > bb.fixed_match].review.nunique())
S["measure_counts_fixed"] = V.groupby(["fixed_type", "fixed_measure"]).size().rename("n").reset_index().to_dict("records")
json.dump(S, open(PAPER / "results" / "validation_summary.json", "w"), indent=1)
print(json.dumps(S, indent=1))
