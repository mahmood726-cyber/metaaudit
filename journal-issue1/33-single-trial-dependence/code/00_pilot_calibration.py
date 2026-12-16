"""Design pilot on PURELY SYNTHETIC data (no Cochrane data are read), run before the protocol was fixed.
Which chance benchmark gives observed = expected when the random-effects model is exactly true?
Usage: python code/00_pilot_calibration.py"""
import json
import numpy as np
from engine import crit_tables, states, loo_states, benchmark, NM, MODEL_NAMES

SEED = 20261212
z, tt = crit_tables()
rng = np.random.default_rng(SEED)
N = 6000
obs = np.zeros(NM); n = np.zeros(NM); e1 = np.zeros(NM); e2 = np.zeros(NM); d1 = np.zeros(NM); d2 = np.zeros(NM)
for j in range(N):
    k = 3 + min(int(rng.geometric(0.18)) - 1, 40)
    v = np.exp(rng.normal(np.log(0.12), 1.0, k))
    tau2 = 0.0 if rng.random() < 0.45 else float(np.exp(rng.normal(np.log(0.05), 1.2)))
    mu = 0.0 if rng.random() < 0.4 else float(rng.normal(0, 0.45))
    y = rng.normal(mu, np.sqrt(v + tau2))
    full = np.zeros(NM, np.int8)
    states(y, v, z, tt, full)
    if not full.any():
        continue
    loo, _ = loo_states(y, v, z, tt)
    dep = (loo != full[None, :]).any(0)
    cc, _ = benchmark(y, v, z, tt, full, True, SEED + j, 200, 3000)
    cp, _ = benchmark(y, v, z, tt, full, False, SEED + 500000 + j, 200, 3000)
    for m in range(NM):
        if full[m] != 0 and cc[m, 0] > 0 and cp[m, 0] > 0:
            n[m] += 1; obs[m] += dep[m]
            e1[m] += cc[m, 1] / cc[m, 0]; e2[m] += cp[m, 1] / cp[m, 0]
res = {}
for m, name in enumerate(MODEL_NAMES):
    o = obs[m] / n[m]
    res[name] = dict(n_significant=int(n[m]), observed=round(float(o), 4),
                     expected_conditional=round(float(e1[m] / n[m]), 4), expected_plugin=round(float(e2[m] / n[m]), 4))
    print(name, res[name])
json.dump(dict(seed=SEED, synthetic_analyses=N, results=res), open("results/pilot_calibration.json", "w"), indent=1)
