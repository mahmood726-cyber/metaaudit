"""POST HOC (after the panel review of 12 December 2026): does observed minus expected respond to planted
discrepant studies? Same generator and seeds as the positive control in 02_run.py, with shifts of 3, 6 and 10
standard deviations, applied to a random study or to the largest-weight (smallest-variance) study.
Shift 3 on a random study is the pre-specified positive control and must reproduce it.
The script reads synthetic data built from fitted models; only summaries are written.
Usage: python code/11_planted_shifts.py <scratch folder>"""
import sys, json, pickle
from pathlib import Path
from multiprocessing import Pool
import numpy as np
import pandas as pd
from engine import crit_tables, states, loo_states, benchmark, pooled, NM

PAPER = Path(__file__).resolve().parent.parent
R = PAPER / "results"
SEED, SEED_POS, SEED_BOOT, BOOT = 20261214, 20261216, 20261213, 2000
z, tt = crit_tables()


def one(a):
    i, e, shift, target = a
    y, v = e["y"], e["v"]
    full = np.zeros(NM, np.int8)
    tau2, _ = states(y, v, z, tt, full)
    mu = pooled(y, v, tau2)[0]
    rng = np.random.default_rng([SEED_POS, i])
    ys = rng.normal(mu, np.sqrt(v + tau2))
    j = rng.integers(len(y)) if target == "random" else int(np.argmin(v))
    ys[j] += shift * np.sqrt(v[j] + tau2) * (1.0 if mu >= 0 else -1.0)
    states(ys, v, z, tt, full)
    if full[0] == 0:
        return None
    loo, _ = loo_states(ys, v, z, tt)
    c, _ = benchmark(ys, v, z, tt, full, True, (SEED + i) % (2 ** 32), 1000, 20000)
    if c[0, 0] < 100:
        return None
    return e["review"], int((loo[:, 0] != full[0]).any()), c[0, 1] / c[0, 0]


def main(scratch):
    elig = pickle.load(open(Path(scratch) / "elig.pkl", "rb"))["elig"]
    reviews = np.array(sorted({e["review"] for e in elig}))
    W = np.random.default_rng(SEED_BOOT).multinomial(len(reviews), np.full(len(reviews), 1 / len(reviews)), size=BOOT)
    rows = []
    with Pool(8) as pool:
        for target in ("random", "largest"):
            for shift in (3, 6, 10):
                res = [r for r in pool.map(one, [(i, e, shift, target) for i, e in enumerate(elig)], chunksize=4) if r]
                d = pd.DataFrame(res, columns=["review", "o", "e"])
                g = d.assign(c=1).groupby("review")[["o", "e", "c"]].sum().reindex(reviews, fill_value=0)
                T = W @ g.to_numpy(float)
                diff = (T[:, 0] - T[:, 1]) / T[:, 2]
                rows.append(dict(target=target, shift=shift, n=int(len(d)), O=100 * float(d.o.mean()),
                                 E=100 * float(d.e.mean()), diff=100 * float((d.o - d.e).mean()),
                                 diff_ci=[100 * float(np.percentile(diff, q)) for q in (2.5, 97.5)]))
                print(rows[-1], flush=True)
    pos = json.load(open(R / "results.json"))["controls"]["pos"]
    first = rows[0]
    assert first["n"] == pos["n"] and abs(first["diff"] - pos["diff"]) < 1e-6, (first, pos)
    diffs = [r["diff"] for r in rows]
    json.dump(dict(rows=rows, smallest_diff=min(diffs), largest_diff=max(diffs),
                   reproduces_positive_control=True), open(R / "planted_shifts.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
