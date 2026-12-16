"""Compare the first run (metafor default REML convergence) with the corrected run.
Usage: python 11_compare_runs.py  (writes results/compare_runs.json)"""
import json
from pathlib import Path

import pandas as pd

RES = Path(__file__).resolve().parent.parent / "results"
KEY = ["review", "group", "number"]


def main():
    old = pd.read_csv(RES / "v1_default_tolerance" / "primary_set.csv")
    new = pd.read_csv(RES / "primary_set.csv")
    m = old.merge(new, on=KEY, suffixes=("_old", "_new"))
    out = {"n_old": int(len(old)), "n_new": int(len(new)), "n_matched": int(len(m))}
    for measure in ("RR", "RD"):
        out[f"{measure}_verdicts_changed"] = int(((m[f"reml_{measure}_p_old"] < .05) != (m[f"reml_{measure}_p_new"] < .05)).sum())
        out[f"{measure}_max_abs_diff_est"] = float((m[f"reml_{measure}_est_old"] - m[f"reml_{measure}_est_new"]).abs().max())
    for tag in ("old", "new"):
        rr, rd = m[f"reml_RR_p_{tag}"] < .05, m[f"reml_RD_p_{tag}"] < .05
        out[f"sigx_{tag}_percent"] = float(100 * (rr != rd).mean())
    (RES / "compare_runs.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
