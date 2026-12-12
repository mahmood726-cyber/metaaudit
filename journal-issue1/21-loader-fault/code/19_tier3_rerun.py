"""Re-execute the tier 3 (minimal important difference) classification with the pipeline's own classifier and MID table, on the
re-fitted estimates of DL Wald and REML+HKSJ (results/sensitivity/sens_{F,O}.csv.gz).  Needs outcome codes: pass the JSON files
written by 10_sensitivity_export.py.  Run from the pipeline copy:  python 19_tier3_rerun.py <ma_F.json> <ma_O.json>
Writes results/tier3_rerun.json (counts compared with the stored outputs)."""
import sys, json, os
from pathlib import Path
import pandas as pd
from ruamel.yaml import YAML
sys.path.insert(0, ".")
from src.flip_classifier import classify_flip
from src.ma_types import MethodResult
R = Path(__file__).resolve().parent.parent / "results"; mid = YAML(typ="safe").load(open("data/mid_lookup.yaml", encoding="utf-8")); out = {}
for tag, jf in (("F", sys.argv[1]), ("O", sys.argv[2])):
    meta = {m["ma_id"]: (m["scale"], m["outcome_code"]) for m in json.load(open(jf))}
    S = pd.read_csv(R / "sensitivity" / f"sens_{tag}.csv.gz"); b = S[S.variant == "DL_Wald"].set_index("ma_id"); c = S[S.variant == "REML_HKSJ_floor"].set_index("ma_id")
    mk = lambda i, r, m: MethodResult(ma_id=i, method=m, estimate=float(r.est), se=float(r.se), ci_lo=float(r.lo), ci_hi=float(r.hi), tau2=float(r.tau2), i2=None, pi_lo=None, pi_hi=None, k_effective=int(r.k), converged=True, rhat=None, ess=None, reason_code="")
    n = f = 0
    for i in c.index:
        if i not in b.index: continue
        fr = classify_flip(mk(i, b.loc[i], "DL"), mk(i, c.loc[i], "REML_HKSJ_PI"), effect_scale=meta[i][0], outcome_code=meta[i][1], mid_table=mid)
        if fr.tier3_mid_flip is not None: n += 1; f += bool(fr.tier3_mid_flip)
    out["corrected" if tag == "F" else "old"] = dict(assessed=n, flips=f)
json.dump(out, open(R / "tier3_rerun.json", "w"), indent=1); print(out)
