"""Sheet for a later human check: 30 significant analyses (15 dependent, 15 not) with identifiers only.
The checker opens the review's forest plot, leaves each study out, and records the outcome before looking at results.
Usage: python code/06_human_sample.py <scratch folder>"""
import sys, pickle
from pathlib import Path
import pandas as pd

PAPER = Path(__file__).resolve().parent.parent
d = pd.read_csv(PAPER / "results" / "per_analysis_results.csv")
dois = pickle.load(open(Path(sys.argv[1]) / "elig.pkl", "rb"))["dois"]
s = d[(d.handbook_state != 0) & (d.handbook_kept >= 100) & (d.k <= 10)]
x = pd.concat([s[s.handbook_any == 1].sample(15, random_state=20261218), s[s.handbook_any == 0].sample(15, random_state=20261219)])
x = x.sample(frac=1, random_state=20261220)
x = pd.DataFrame(dict(review=x.review, review_doi=[dois.get(r) for r in x.review], comparison=x.group, outcome_number=x.number, studies=x.k))
for c in ("studies_match_forest_plot", "full_result_significant_yes_no", "any_single_removal_loses_significance_yes_no", "checker", "date"):
    x[c] = ""
x.to_csv(PAPER / "results" / "human_check_sheet.csv", index=False)
print(len(x), "rows")
