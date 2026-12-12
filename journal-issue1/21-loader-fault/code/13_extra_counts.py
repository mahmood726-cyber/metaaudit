"""Counts that were made in the independent review and are now reproducible from committed inputs:
(a) the old type rule applied to each true analysis on its own (no merging): how many it misreads;
(b) tier-1 change rate with the standardised-mean-difference analyses excluded / by stored measure;
(c) tier-1 change by review version duplication is NOT done here (see Limitations).
Writes results/extra_counts.json.  Needs the corpus (PAIRWISE70_DIR) for (a); (b) uses committed CSVs only."""
import json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from common import load_all, PAPER
import loader_old as OLD, loader_fixed as NEW
R = PAPER / "results"; out = {}
revs = load_all(); alone = {"n": 0, "misread": 0}
for rid, df in revs.items():
    for ng in NEW.split_by_analysis(df, rid):
        alone["n"] += 1; alone["misread"] += int(OLD.detect_data_type(ng.df).value != ng.data_type.value)
out["old_rule_applied_to_each_analysis_alone"] = alone
v = pd.read_csv(R / "validation_by_analysis.csv"); f = pd.read_csv(R / "new_flips_annotated.csv")
v["ma_id"] = v.review + "__G" + v.group.astype(int).astype(str) + "A" + v.number.astype(int).astype(str)
f = f[f.reason_code.isna()].merge(v[["ma_id", "fixed_measure"]], on="ma_id", how="left")
c = f[f.fixed_type == "continuous"]
def t1(d):
    s = d.tier1_sig_flip.astype(bool); return dict(n=int(len(d)), flips=int(s.sum()), pct=round(100 * float(s.mean()), 1))
smd = f.fixed_measure == "SMD"
out["tier1_all_analysed"] = t1(f); out["tier1_excluding_smd"] = t1(f[~smd])
out["tier1_continuous_md"] = t1(c[c.fixed_measure == "MD"]); out["tier1_continuous_smd"] = t1(c[c.fixed_measure == "SMD"])
out["n_smd_analyses_in_tier1_set"] = int(smd.sum())

# (c) four reviews are present in two versions: drop the older version of each and recompute the headline (new and old output sets)
import re
def latest_only(df):
    cd = df.review.str.extract(r"^(CD\d+)(?:_pub(\d+))?")[[0, 1]].fillna(0).astype({1: int}); d = df.assign(cd=cd[0], pub=cd[1])
    dup = d.groupby("cd").pub.transform("max"); return d[d.pub == dup], d[d.pub != dup]
fo_ = pd.read_csv(R / "old_flips_annotated.csv"); fo_ = fo_[fo_.reason_code.isna()]; fn_ = pd.read_csv(R / "new_flips_annotated.csv"); fn_ = fn_[fn_.reason_code.isna()]
for nm, d in (("new", fn_), ("old", fo_)):
    keep, drop = latest_only(d)
    out[f"latest_version_only_{nm}"] = dict(tier1=t1(keep), analyses_dropped=int(len(drop)), reviews_dropped=int(drop.review.nunique()))
allrev = pd.Series(sorted(revs)); cdp = allrev.str.extract(r"^(CD\d+)"); out["reviews_with_two_versions"] = int(cdp[0].duplicated(keep=False).groupby(cdp[0]).first().sum()) if False else int(cdp[0].value_counts().gt(1).sum())
json.dump(out, open(R / "extra_counts.json", "w"), indent=1); print(json.dumps(out))

out["distinct_review_ids"] = int(cdp[0].nunique()); out["files_without_version_tag"] = int((~allrev.str.contains("_pub")).sum()); out["files"] = int(len(allrev))
json.dump(out, open(R / "extra_counts.json", "w"), indent=1); print(json.dumps(out))
