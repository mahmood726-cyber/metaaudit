"""Hand-checkable list: a seeded random sample of true analyses (10 per corrected data type) with their raw study rows and the
study estimate Cochrane stores, with the count of rows our formulas reproduce under the assigned type.  For a human to compare with the
published forest plot of the review (not done by the script).  Writes results/spotcheck_sample.csv (identifiers and flags only) and, if SPOTCHECK_RAW_OUT is set, the raw rows there (not for release).  Needs PAIRWISE70_DIR."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from common import load_all, PAPER
V = pd.read_csv(PAPER / "results" / "validation_by_analysis.csv"); revs = load_all(); rng = np.random.default_rng(20261210); rows = []
for t, g in V[V.n_assess > 0].groupby("fixed_type"):
    for _, r in g.iloc[rng.permutation(len(g))[:10]].iterrows():
        d = revs[r.review]; d = d[(d["Analysis.group"] == r.group) & (d["Analysis.number"] == r.number)]
        for _, x in d.head(4).iterrows():
            rows.append(dict(review=r.review, group=r.group, number=r.number, analysis_name=x.get("Analysis.name"), assigned_type=t, measure_matched=r.fixed_measure, study=x.get("Study"), year=x.get("Study.year"),
                             e_cases=x.get("Experimental.cases"), e_n=x.get("Experimental.N"), c_cases=x.get("Control.cases"), c_n=x.get("Control.N"), e_mean=x.get("Experimental.mean"), e_sd=x.get("Experimental.SD"),
                             c_mean=x.get("Control.mean"), c_sd=x.get("Control.SD"), giv_mean=x.get("GIV.Mean"), giv_se=x.get("GIV.SE"), stored_mean=x.get("Mean"), stored_ci_lo=x.get("CI.start"), stored_ci_hi=x.get("CI.end"),
                             rows_in_analysis=int(r.n_assess), rows_matched_by_our_formula=int(r.fixed_match)))
full = pd.DataFrame(rows)
# Shipped file: identifiers and derived flags only (no raw study rows: the licence of the underlying Cochrane data is unresolved).
keep = ["review", "group", "number", "assigned_type", "measure_matched", "rows_in_analysis", "rows_matched_by_our_formula"]
full[keep].drop_duplicates().to_csv(PAPER / "results" / "spotcheck_sample.csv", index=False)
# Raw rows for hand comparison are written only where the user asks, outside the release folder: set SPOTCHECK_RAW_OUT=<path>.
import os
if os.environ.get("SPOTCHECK_RAW_OUT"): full.to_csv(os.environ["SPOTCHECK_RAW_OUT"], index=False)
print(len(rows), "rows,", len(V[V.n_assess > 0].groupby("fixed_type")) * 10, "analyses")
