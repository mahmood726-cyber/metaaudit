"""Full and leave-one-out fits plus chance benchmarks for every analysis. Output: per-analysis summaries only.
Usage: python code/02_run.py <scratch folder> <job>   job = main | repeated | neg1..neg5 | pos"""
import sys, pickle, time
from pathlib import Path
from multiprocessing import Pool
import numpy as np
import pandas as pd
from engine import crit_tables, states, loo_states, benchmark, pooled, NM, MODEL_NAMES

PAPER = Path(__file__).resolve().parent.parent
SEED, SEED_NEG, SEED_POS = 20261214, 20261215, 20261216
TARGET, MAXDRAW = 1000, 20000
z, tt = crit_tables()


def synth(e, rng, shift):
    """One synthetic copy of an analysis from its fitted random-effects model (controls, protocol section 9)."""
    y, v = e["y"], e["v"]
    full = np.zeros(NM, np.int8)
    tau2, _ = states(y, v, z, tt, full)
    mu = pooled(y, v, tau2)[0]
    ys = rng.normal(mu, np.sqrt(v + tau2))
    if shift:
        j = rng.integers(len(y))
        ys[j] += 3.0 * np.sqrt(v[j] + tau2) * (1.0 if mu >= 0 else -1.0)
    return ys


def one(arg):
    i, e, job, plugin = arg
    y, v = e["y"], e["v"]
    if job.startswith("neg"):
        y = synth(e, np.random.default_rng([SEED_NEG, int(job[3:]), i]), False)
    elif job == "pos":
        y = synth(e, np.random.default_rng([SEED_POS, i]), True)
    k = len(y)
    full = np.zeros(NM, np.int8)
    tau2, conv = states(y, v, z, tt, full)
    mu = pooled(y, v, tau2)[0]
    loo, bad = loo_states(y, v, z, tt)
    big = int(np.argmin(v))
    w = 1.0 / (v + tau2)
    qw = pooled(y, v, tau2)[2]
    df = k - 1
    from scipy.stats import t as tdist, norm
    if tau2 > 0 and k > 2:
        p = 2 * tdist.sf(abs(mu) / np.sqrt(qw / df / w.sum()), df)
    else:
        p = 2 * norm.sf(abs(mu) * np.sqrt(w.sum()))
    row = dict(ma_id=e["ma_id"], review=e["review"], group=e["group"], number=e["number"], dtype=e["dtype"],
               measure=e["measure"], k=k, subgrouped=e["subgrouped"], reproduced=e["reproduced"],
               tau2=tau2, estimate=mu, p=p, max_weight_share=float(w.max() / w.sum()),
               converged=bool(conv), loo_nonconverged=int(bad))
    cc, draws = benchmark(y, v, z, tt, full, True, (SEED + i) % (2 ** 32), TARGET, MAXDRAW)
    cp = None
    if plugin:
        cp, _ = benchmark(y, v, z, tt, full, False, (SEED + 10_000_000 + i) % (2 ** 32), TARGET, MAXDRAW)
    for m, name in enumerate(MODEL_NAMES):
        s = int(full[m])
        col = loo[:, m]
        hit = (col != s) if s != 0 else (col != 0)
        row[f"{name}_state"] = s
        row[f"{name}_any"] = int(hit.any())
        row[f"{name}_largest"] = int(hit[big])
        row[f"{name}_ncrit"] = int(hit.sum())
        row[f"{name}_reverse"] = int(s != 0 and (col == -s).any())
        row[f"{name}_kept"] = int(cc[m, 0])
        row[f"{name}_E"] = cc[m, 1] / cc[m, 0] if cc[m, 0] else np.nan
        row[f"{name}_E_largest"] = cc[m, 2] / cc[m, 0] if cc[m, 0] else np.nan
        if cp is not None:
            row[f"{name}_plugin_kept"] = int(cp[m, 0])
            row[f"{name}_plugin_E"] = cp[m, 1] / cp[m, 0] if cp[m, 0] else np.nan
    row["draws"] = int(draws)
    return row


def main(scratch, job):
    d = pickle.load(open(Path(scratch) / "elig.pkl", "rb"))
    items = d["repeated"] if job == "repeated" else d["elig"]
    offset = 5_000_000 if job == "repeated" else 0
    plugin = job == "main"
    args = [(i + offset, e, job, plugin) for i, e in enumerate(items)]
    # large analyses first and spread across workers
    args.sort(key=lambda a: -len(a[1]["y"]))
    t0 = time.time()
    rows = []
    with Pool(8) as pool:
        for n, r in enumerate(pool.imap_unordered(one, args, chunksize=4), 1):
            rows.append(r)
            if n % 1000 == 0:
                print(job, n, len(args), round(time.time() - t0), "s", flush=True)
    out = pd.DataFrame(rows).sort_values("ma_id").reset_index(drop=True)
    name = "per_analysis_results.csv" if job == "main" else f"per_analysis_{job}.csv"
    out.to_csv(PAPER / "results" / name, index=False)
    print(job, "done", len(out), round(time.time() - t0), "s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
