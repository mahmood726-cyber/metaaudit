"""Recompute the mem-ecosystem-model headline numbers (a) with its own code, to test reproduction, and
(b) with the two loader faults fixed and nothing else changed.
Original code: mem/run_mem_orig.py = `git show 91fb8ac:run_mem_full_analysis.py` (verbatim, CRLF stripped).
Corpus: Pairwise70 .rda files (the repo's own data/cleaned_rds is not on disk).  Read-only."""
import sys, json, io, re, types
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, str(Path(__file__).parent))
from common import PAPER, DATA, load_all, req
import loader_fixed as NEW

src = (Path(__file__).parent / "mem" / "run_mem_orig.py").read_text(encoding="utf-8")
sys.modules.setdefault("pytest", types.ModuleType("pytest"))   # original script rewraps stdout unless pytest is loaded
orig = types.ModuleType("mem_orig"); orig.__file__ = str(Path(__file__).parent / "mem" / "run_mem_orig.py")
exec(compile(src, orig.__file__, "exec"), orig.__dict__)

# --- fixed variant: patch only grouping and the binary gate -------------------------------------
fx = src
a = "df['_group_id'] = df['_analysis'] + '::' + df['_subgroup']"
assert a in fx
fx = fx.replace(a, "df['_group_id'] = (df['Analysis.group'].astype(str) + '/' if 'Analysis.group' in df.columns else '') + df['_analysis'] + '::' + df['_subgroup']")
b = "if not has_binary or k < MIN_STUDIES_DECAY:"
assert b in fx
fx = fx.replace(b, "if not has_binary or _NEW.detect_data_type(sub).value != 'binary' or k < MIN_STUDIES_DECAY:")
fixed = types.ModuleType("mem_fixed"); fixed.__file__ = orig.__file__; fixed._NEW = NEW
exec(compile(fx, orig.__file__, "exec"), fixed.__dict__)

files = sorted(DATA.glob("*.rda"))
def run(mod):
    V, D = [], []
    for f in files:
        v, d = mod.process_review(f)
        V += v; D += d
    return pd.DataFrame(V), pd.DataFrame(D)

def headline(V, D, label):
    D = D.copy()
    D["dr"] = pd.to_numeric(D["decay_ratio"], errors="coerce")
    ne = D[D.dr.notna() & (D.dr <= 10)]
    rev = D[D.direction_change.astype(str).str.lower() == "true"]
    mean_ = rev[(pd.to_numeric(rev.early_effect).abs() > 0.2) & (pd.to_numeric(rev.final_effect).abs() > 0.2)]
    m = V.merge(D[["review", "analysis", "dr"]], on=["review", "analysis"])
    m = m[m.dr.notna() & (m.dr <= 10)]
    r, p = stats.pearsonr(m.studies_per_year, m.dr)
    rho, _ = stats.spearmanr(m.studies_per_year, m.dr)
    return {
        "label": label, "velocity_trajectories": len(V), "velocity_reviews": int(V.review.nunique()),
        "median_velocity": round(float(V.studies_per_year.median()), 3), "median_span_years": float(V.span_years.median()),
        "decay_analyses": len(D), "decay_reviews": int(D.review.nunique()),
        "valid_ratio": int(D.dr.notna().sum()), "nonextreme_n": len(ne),
        "median_decay": round(float(ne.dr.median()), 3), "q1": round(float(ne.dr.quantile(.25)), 3), "q3": round(float(ne.dr.quantile(.75)), 3),
        "shrinkage_pct": round(100 * float((ne.dr < 1).mean()), 1), "major_shrinkage_pct": round(100 * float((ne.dr < 0.5).mean()), 1),
        "reversals_n": len(rev), "reversals_pct": round(100 * len(rev) / len(D), 1),
        "meaningful_reversals_n": len(mean_), "meaningful_reversals_pct": round(100 * len(mean_) / len(D), 1),
        "pearson_velocity_decay_nonextreme": round(float(r), 3), "spearman_velocity_decay_nonextreme": round(float(rho), 3),
        "n_velocity_decay_pairs": len(m),
    }

res = {}
Vo_all, Do_all = run(orig); Vf_all, Df_all = run(fixed)
RP = req("MEM_DATA")   # data/ folder of mem-ecosystem-model at commit 91fb8ac
pv = pd.read_csv(RP / "mem_velocity_full.csv"); pdc = pd.read_csv(RP / "mem_decay_full.csv")
# The repo analysed 501 review files (data/cleaned_rds, not on disk); Pairwise70 holds 595.  Restrict to the reviews that
# contributed to the published velocity table.  Splitting groups can only lower k, so a review with no published
# trajectory cannot gain one under the fixed grouping: this restriction is equivalent to using the original 501.
subset = set(pv.review.str.replace(".rds", ".rda", regex=False))
Vo, Do = Vo_all[Vo_all.review.isin(subset)].copy(), Do_all[Do_all.review.isin(subset)].copy()
Vf, Df = Vf_all[Vf_all.review.isin(subset)].copy(), Df_all[Df_all.review.isin(subset)].copy()
res["all_595_files_original_code"] = {"velocity": len(Vo_all), "decay": len(Do_all), "reviews_velocity": int(Vo_all.review.nunique())}
res["all_595_files_fixed_code"] = {"velocity": len(Vf_all), "decay": len(Df_all), "reviews_velocity": int(Vf_all.review.nunique())}
res["subset_reviews"] = len(subset)
Vo.to_csv(PAPER / "results" / "mem_velocity_rerun_orig.csv", index=False); Do.to_csv(PAPER / "results" / "mem_decay_rerun_orig.csv", index=False)
Vf.to_csv(PAPER / "results" / "mem_velocity_fixed.csv", index=False); Df.to_csv(PAPER / "results" / "mem_decay_fixed.csv", index=False)

# reproduction test against the published CSVs in the repo
key = lambda d: set(zip(d.review.str.replace(r"\.rd[sa]$", "", regex=True), d.analysis.astype(str)))
res["reproduction"] = {
    "published_velocity_rows": len(pv), "rerun_velocity_rows": len(Vo),
    "velocity_keys_equal": key(pv) == key(Vo), "published_decay_rows": len(pdc), "rerun_decay_rows": len(Do),
    "decay_keys_equal": key(pdc) == key(Do),
}
mm = pdc.assign(r=pdc.review.str.replace(".rds", "", regex=False)).merge(
    Do.assign(r=Do.review.str.replace(".rda", "", regex=False)), on=["r", "analysis"], suffixes=("_p", "_n"))
res["reproduction"]["decay_rows_matched"] = len(mm)
res["reproduction"]["max_abs_diff_final_effect"] = float((pd.to_numeric(mm.final_effect_p) - pd.to_numeric(mm.final_effect_n)).abs().max())
res["published_csv_headline"] = headline(pv, pdc, "published CSV")
res["rerun_original_code"] = headline(Vo, Do, "original code, .rda input")
res["fixed_code"] = headline(Vf, Df, "grouping + type fixed")

# fault exposure inside the published trajectories: constituents of each (analysis number, subgroup) group
revs = load_all(); rows = []
for _, r in Do.iterrows():
    rid = r.review.replace(".rda", ""); num, sg = r.analysis.split("::")
    d = revs[rid]; d = d[d["Analysis.number"] == int(float(num))]
    if sg != "overall": d = d[d["Subgroup.number"].astype(str) == sg]
    types = {NEW.detect_data_type(x).value for _, x in d.groupby("Analysis.group")}
    rows.append(dict(review=r.review, analysis=r.analysis, n_comparisons=d["Analysis.group"].nunique(), types="|".join(sorted(types))))
X = pd.DataFrame(rows); X.to_csv(PAPER / "results" / "mem_decay_exposure.csv", index=False)
res["exposure_decay_trajectories"] = {"n": len(X), "merge_ge2_comparisons": int((X.n_comparisons > 1).sum()),
    "any_nonbinary_constituent": int(X.types.str.contains("continuous|giv").sum()),
    "all_constituents_binary_and_single": int(((X.n_comparisons == 1) & (X.types == "binary")).sum())}
# how many original k>=5 groups (velocity) contain >1 comparison; and zero-event share, as in the scout note
json.dump(res, open(PAPER / "results" / "mem_recompute.json", "w"), indent=1)
print(json.dumps(res, indent=1))
