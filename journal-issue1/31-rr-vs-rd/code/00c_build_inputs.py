"""Build the two input tables of this study from the Pairwise70 data files. Run this first.

inputs/true_analyses_fault_flags.csv   one row per analysis (review file, comparison, analysis number) with its data type
inputs/validation_by_analysis.csv      for analyses with a stored study estimate, the effect measure that reproduces it

Both tables are derived from Cochrane review data and are not released; this script rebuilds them.
It first checks every data file against results/data_manifest.csv (name and SHA-256).
The reader is loader_fixed.py. Data type is judged from the values of an analysis, and rows are grouped by
comparison AND analysis number.
Usage: PAIRWISE70_DIR=<folder of .rda> python 00c_build_inputs.py [output folder, default ../inputs]
"""
import csv
import hashlib
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from loader_fixed import load_rda_file  # noqa: E402

TOL_REL, TOL_ABS = 1e-4, 1e-6


def num(d, c):
    if c not in d.columns:
        return np.full(len(d), np.nan)
    return pd.to_numeric(d[c], errors="coerce").to_numpy(float)


def candidates(d, typ):
    """measure name -> study estimates on the natural scale, for one data type."""
    with np.errstate(all="ignore"):
        if typ == "binary":
            a, n1 = num(d, "Experimental.cases"), num(d, "Experimental.N")
            cc, n2 = num(d, "Control.cases"), num(d, "Control.N")
            b, dd = n1 - a, n2 - cc
            zero = (a == 0) | (b == 0) | (cc == 0) | (dd == 0)
            both = ((a == 0) & (cc == 0)) | ((b == 0) & (dd == 0))
            k = np.where(zero, 0.5, 0.0)
            A, B, C, D = a + k, b + k, cc + k, dd + k
            return {"OR": np.where(both, np.nan, (A * D) / (B * C)),
                    "RR": np.where(both, np.nan, (A / (A + B)) / (C / (C + D))),
                    "RD": a / n1 - cc / n2,
                    "PetoOR": np.exp(num(d, "O.E") / num(d, "Variance"))}
        if typ == "continuous":
            m1, s1, n1 = num(d, "Experimental.mean"), num(d, "Experimental.SD"), num(d, "Experimental.N")
            m2, s2, n2 = num(d, "Control.mean"), num(d, "Control.SD"), num(d, "Control.N")
            sp = np.sqrt(((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / (n1 + n2 - 2))
            j = 1 - 3 / (4 * (n1 + n2 - 2) - 1)
            return {"MD": m1 - m2, "SMD": (m1 - m2) / sp * j}
        g = num(d, "GIV.Mean")
        return {"GIV": g, "expGIV": np.exp(g)}


def reproducing_measure(d, typ):
    """The candidate measure that reproduces the most stored study estimates (column Mean); None if none stored."""
    mean = num(d, "Mean")
    if not np.isfinite(mean).any():
        return None
    hits = {}
    with np.errstate(all="ignore"):   # non-finite values are excluded by ok
        for name, est in candidates(d, typ).items():
            ok = np.isfinite(est) & np.isfinite(mean)
            hits[name] = int((ok & (np.abs(est - mean) <= TOL_ABS + TOL_REL * np.abs(mean))).sum())
    return max(hits.items(), key=lambda kv: kv[1])[0]


def check_manifest(files):
    with open(HERE.parent / "results" / "data_manifest.csv", encoding="utf-8", newline="") as h:
        want = {r["file"]: r["sha256"] for r in csv.DictReader(h)}
    got = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
    bad = sorted(k for k in set(want) | set(got) if want.get(k) != got.get(k))
    if bad:
        sys.exit(f"{len(bad)} data files differ from results/data_manifest.csv, e.g. {bad[:3]}")


def main():
    data = os.environ.get("PAIRWISE70_DIR")
    if not data:
        sys.exit("set PAIRWISE70_DIR to the folder holding the Pairwise70 .rda files")
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "inputs"
    files = sorted(Path(data).glob("*.rda"))
    check_manifest(files)
    types, measures = [], []
    for f in files:
        review = load_rda_file(f)
        for g in review.analyses:
            key = dict(review=review.review_id, group=g.analysis_group, number=g.analysis_number)
            typ = g.data_type.value
            types.append(dict(key, ma_id=g.ma_id, k_rows=g.k, fixed_type=typ))
            measure = reproducing_measure(g.df, typ)
            if measure is not None:
                measures.append(dict(key, fixed_type=typ, fixed_measure=measure))
    out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(types).to_csv(out / "true_analyses_fault_flags.csv", index=False)
    pd.DataFrame(measures).to_csv(out / "validation_by_analysis.csv", index=False)
    n_bin = sum(t["fixed_type"] == "binary" for t in types)
    print(f"{len(files)} files, {len(types):,} analyses, {n_bin:,} binary, {len(measures):,} with a stored estimate")


if __name__ == "__main__":
    main()
