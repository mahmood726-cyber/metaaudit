"""Binary analyses of the corrected loader re-expressed as log risk ratios (the stored measure of most binary analyses is RR),
with the same per-study 0.5 correction as the pipeline's log odds ratio.  Writes JSON for 10_sensitivity.R (light mode).
Usage (from the pipeline copy): python 16_export_logrr.py <scratch_dir> <out.json>   (env: PAIRWISE70_DIR, METAAUDIT_PKG)"""
import sys, json, shutil, os
import numpy as np
from pathlib import Path
here = Path(__file__).resolve().parent; scratch, out = Path(sys.argv[1]), Path(sys.argv[2])
d = scratch / "F" / "metaaudit"
if not d.exists():
    shutil.copytree(os.environ["METAAUDIT_PKG"], d, ignore=shutil.ignore_patterns("__pycache__"))
(d / "loader.py").write_text((here / "loader_fixed.py").read_text(encoding="utf-8"), encoding="utf-8")
sys.path.insert(0, "."); sys.path.insert(0, str(scratch / "F"))
import metaaudit.recompute as rc
def log_rr(e_cases, e_n, c_cases, c_n, cc=0.5):
    a = e_cases.astype(float); b = (e_n - e_cases).astype(float); c = c_cases.astype(float); dd = (c_n - c_cases).astype(float)
    z = (a == 0) | (b == 0) | (c == 0) | (dd == 0)
    a, b, c, dd = (np.where(z, x + cc, x) for x in (a, b, c, dd))
    return np.log((a / (a + b)) / (c / (c + dd))), 1 / a - 1 / (a + b) + 1 / c - 1 / (c + dd)
rc.compute_log_or = log_rr
from src.loaders import iter_mas_with_log
res = iter_mas_with_log(pairwise70_dir=Path(os.environ["PAIRWISE70_DIR"]), metaaudit_dir=scratch / "F" / "metaaudit")
rows = [dict(ma_id=m.ma_id, review=m.review_id, scale="logRR", yi=[s.yi for s in m.studies], vi=[s.vi for s in m.studies]) for m in res.mas if m.effect_scale == "logOR"]
json.dump(rows, open(out, "w")); print("binary MAs as logRR:", len(rows))
