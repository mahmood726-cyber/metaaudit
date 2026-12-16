"""Compare the numba engine with R metafor on 500 random eligible analyses (protocol section 11), all leave-one-out fits.
Usage: python code/03_validate.py <scratch folder> <path to Rscript>"""
import sys, json, pickle, subprocess
from pathlib import Path
import numpy as np
import pandas as pd
from engine import crit_tables, states, loo_states, NM

PAPER = Path(__file__).resolve().parent.parent
scratch, rscript = Path(sys.argv[1]), sys.argv[2]
z, tt = crit_tables()
elig = pickle.load(open(scratch / "elig.pkl", "rb"))["elig"]
ids = sorted(np.random.default_rng(20261217).choice(len(elig), 500, replace=False).tolist())
models = {"handbook": 0, "wald": 1, "hksj": 2, "dl_wald": 4}
json.dump([dict(ma_id=elig[i]["ma_id"], yi=elig[i]["y"].tolist(), vi=elig[i]["v"].tolist()) for i in ids],
          open(scratch / "val_in.json", "w"), allow_nan=False, default=float)
subprocess.run([rscript, str(PAPER / "code" / "03_validate.R"), str(scratch / "val_in.json"), str(scratch / "val_out.csv")], check=True)
R = pd.read_csv(scratch / "val_out.csv")
mine = []
for i in ids:
    e = elig[i]
    full = np.zeros(NM, np.int8)
    tau2, _ = states(e["y"], e["v"], z, tt, full)
    loo, _ = loo_states(e["y"], e["v"], z, tt)
    for j in range(len(e["y"]) + 1):
        s = full if j == 0 else loo[j - 1]
        t2 = tau2
        if j:
            tmp = np.zeros(NM, np.int8)
            t2, _ = states(np.delete(e["y"], j - 1), np.delete(e["v"], j - 1), z, tt, tmp)
        mine.append(dict(ma_id=e["ma_id"], omit=j, tau2_py=t2, **{f"{n}_py": int(s[m]) for n, m in models.items()}))
M = pd.DataFrame(mine).merge(R, on=["ma_id", "omit"], how="outer", validate="1:1")
ok = M.dropna(subset=["tau2"])
out = dict(analyses=len(ids), fits_compared=int(len(ok)), fits_metafor_failed=int(len(M) - len(ok)),
           max_abs_tau2_difference=float((ok.tau2 - ok.tau2_py).abs().max()),
           max_rel_tau2_difference=float(((ok.tau2 - ok.tau2_py).abs() / (ok.tau2 + 1e-3)).max()))
for n in models:
    out[f"{n}_state_disagreements"] = int((ok[n] != ok[f"{n}_py"]).sum())
bad = ok[(ok[[n for n in models]].values != ok[[f"{n}_py" for n in models]].values).any(axis=1)]
out["disagreeing_fits"] = bad.drop(columns=[]).to_dict("records")[:40]
import platform
out["r_versions"] = open(str(scratch / "val_out.csv") + ".version").read().strip()
json.dump(out, open(PAPER / "results" / "validation_metafor.json", "w"), indent=1)
print(json.dumps(out, indent=1))
