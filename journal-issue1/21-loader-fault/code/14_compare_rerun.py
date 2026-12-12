"""Compare results re-generated from raw inputs (in another directory) with the committed results.
Usage: python 14_compare_rerun.py <rerun_results_dir> <file> [<file> ...]   (committed = ../results)
JSON: exact equality after loading. CSV: same shape/columns and equal values (floats within 1e-9).  Exit 1 on any difference."""
import sys, json
from pathlib import Path
import pandas as pd, numpy as np
com = Path(__file__).resolve().parent.parent / "results"; new = Path(sys.argv[1]); bad = 0
for f in sys.argv[2:]:
    a, b = com / f, new / f
    if f.endswith(".json"):
        ok = json.load(open(a)) == json.load(open(b))
    else:
        x, y = pd.read_csv(a), pd.read_csv(b)
        ok = list(x.columns) == list(y.columns) and x.shape == y.shape
        if ok:
            for c in x.columns:
                if x[c].dtype.kind in "fc":
                    ok &= bool(np.allclose(x[c], y[c], rtol=1e-9, atol=1e-12, equal_nan=True))
                else:
                    ok &= bool((x[c].fillna("NA").astype(str) == y[c].fillna("NA").astype(str)).all())
    print(("SAME   " if ok else "DIFFER ") + f); bad += (not ok)
sys.exit(1 if bad else 0)
