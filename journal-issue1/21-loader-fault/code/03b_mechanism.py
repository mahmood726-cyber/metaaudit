"""Why did type-misread analyses rarely flip in the old run?  Share with DL tau2 == 0 and median I2, by old fault class."""
import json, pandas as pd, numpy as np
from pathlib import Path
import sys; sys.path.insert(0, str(Path(__file__).parent)); from common import req
R = Path(__file__).parent.parent / "results"
fo = pd.read_csv(R / "old_flips_annotated.csv")
mo = pd.read_parquet(req("PIPELINE_OUT") / "old" / "method_results.parquet")
dl = mo[mo.method == "DL"].set_index("ma_id")
fo["tau2"] = fo.ma_id.map(dl.tau2); fo["i2"] = fo.ma_id.map(dl.i2); fo["est"] = fo.ma_id.map(dl.estimate)
out = {k: dict(n=len(g), tau2_zero_pct=round(100 * float((g.tau2 == 0).mean()), 1), median_abs_estimate=round(float(g.est.abs().median()), 4)) for k, g in fo.groupby("old_fault")}
json.dump(out, open(R / "mechanism.json", "w"), indent=1); print(out)
