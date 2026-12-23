"""F2 (post hoc, added 22 December 2026 after the fresh review): explain the 1,005 binary study rows (318 analyses)
whose stored Cochrane estimate the main validation did not reproduce, and bound how much the headline depends on them.
(1) Peto odds ratio recomputed from the four counts (the main validation only used the stored O.E and Variance columns,
which are empty for these rows).  (2) Headline (significance verdict changed) re-computed without those 318 analyses.
Reads: results/validation_by_analysis.csv, new_flips_annotated.csv, old_flips_annotated.csv, true_analyses_fault_flags.csv
and the Pairwise70 files (PAIRWISE70_DIR).  Writes results/unmatched_binary.json."""
import json
import numpy as np, pandas as pd
from common import load_all, PAPER
R = PAPER / "results"
TOL_REL, TOL_ABS = 1e-4, 1e-6
V = pd.read_csv(R / "validation_by_analysis.csv")
U = V[(V.fixed_type == "binary") & (V.n_assess > V.fixed_match)].copy()
revs = load_all()

def cands(d):
    a, n1, c, n2 = (d[k].to_numpy(float) for k in ("Experimental.cases", "Experimental.N", "Control.cases", "Control.N"))
    b, dd = n1 - a, n2 - c
    zero = (a == 0) | (b == 0) | (c == 0) | (dd == 0); both0 = ((a == 0) & (c == 0)) | ((b == 0) & (dd == 0))
    k = np.where(zero, 0.5, 0.0); N = n1 + n2
    with np.errstate(all="ignore"):
        A, B, C, D = a + k, b + k, c + k, dd + k
        OR = np.where(both0, np.nan, (A * D) / (B * C)); RR = np.where(both0, np.nan, (A / (A + B)) / (C / (C + D))); RD = a / n1 - c / n2
        E = (a + c) * n1 / N; Vr = (a + c) * (b + dd) * n1 * n2 / (N ** 2 * (N - 1)); peto = np.exp((a - E) / Vr)
    return {"OR": OR, "RR": RR, "RD": RD, "PetoOR_from_counts": peto}, zero

def match(e, m): return np.isfinite(e) & np.isfinite(m) & (np.abs(e - m) <= TOL_ABS + TOL_REL * np.abs(m))
rows = []
for r in U.itertuples():
    d = revs[r.review]; d = d[(d["Analysis.group"] == r.group) & (d["Analysis.number"] == r.number)]
    m = d["Mean"].to_numpy(float); ass = np.isfinite(m); cs, zero = cands(d)
    res = {n: match(e, m) & ass for n, e in cs.items()}
    n, mm = max(res.items(), key=lambda kv: kv[1].sum())
    rows.append(dict(review=r.review, group=r.group, number=r.number, n_assess=int(ass.sum()), main_match=int(r.fixed_match), new_measure=n,
                     new_match=int(mm.sum()), peto_match=int(res["PetoOR_from_counts"].sum()), unmatched_zero_new=int((ass & ~mm & zero).sum())))
X = pd.DataFrame(rows); X.to_csv(R / "unmatched_binary_by_analysis.csv", index=False)
out = dict(analyses=len(X), reviews=int(X.review.nunique()), rows_unmatched_main=int((X.n_assess - X.main_match).sum()),
           best_measure_counts=X.new_measure.value_counts().to_dict(),
           analyses_all_rows_match_with_peto_counts=int((X.new_match == X.n_assess).sum()),
           analyses_best_is_peto=int((X.new_measure == "PetoOR_from_counts").sum()),
           rows_matched_with_peto_added=int(X.new_match.sum()), rows_total=int(X.n_assess.sum()),
           rows_still_unmatched=int((X.n_assess - X.new_match).sum()), still_unmatched_with_zero_cell=int(X.unmatched_zero_new.sum()),
           analyses_with_row_still_unmatched=int((X.n_assess > X.new_match).sum()))
# all binary rows re-counted with Peto-from-counts available (analysis-level best measure, as in the main validation)
bb = V[V.fixed_type == "binary"]
out["binary_rows_total"] = int(bb.n_assess.sum())
out["binary_rows_matched_with_peto_added"] = int(bb.fixed_match.sum() - X.main_match.sum() + X.new_match.sum())
# headline without these analyses
def boot(df, B=2000, seed=20261209):
    d = df.dropna(subset=["tier1_sig_flip"]).copy(); d["f"] = d.tier1_sig_flip.astype(int)
    g = d.groupby("review").f.agg(["sum", "count"]).to_numpy(); rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(g), (B, len(g))); s = g[idx, 0].sum(1) / g[idx, 1].sum(1)
    return [round(100 * float(np.percentile(s, 2.5)), 1), round(100 * float(np.percentile(s, 97.5)), 1)]
def hl(df):
    s = df.tier1_sig_flip.dropna(); return dict(n=int(len(s)), flips=int((s == True).sum()), pct=round(100 * float((s == True).mean()), 2), ci=boot(df))
key = set(zip(U.review, U.group, U.number))
fn = pd.read_csv(R / "new_flips_annotated.csv"); fo = pd.read_csv(R / "old_flips_annotated.csv")
A = pd.read_csv(R / "true_analyses_fault_flags.csv")
A["bad"] = [(r, g, n) in key for r, g, n in zip(A.review, A.group, A.number)]
bad_new = set(A[A.bad].ma_id); bad_old = set(A[A.bad].old_ma_id)   # an old merged group is dropped if any constituent is in the set
inn = fn.ma_id.isin(bad_new); ino = fo.ma_id.isin(bad_old)
out["corrected_all"] = hl(fn); out["corrected_without"] = hl(fn[~inn]); out["corrected_only_these"] = hl(fn[inn])
out["corrected_loaded_in_set"] = int(inn.sum()); out["corrected_loaded_total"] = int(len(fn))
out["old_all"] = hl(fo); out["old_without"] = hl(fo[~ino]); out["old_groups_in_set"] = int(ino.sum()); out["old_groups_total"] = int(len(fo))
json.dump(out, open(R / "unmatched_binary.json", "w"), indent=1); print(json.dumps(out, indent=1))
