"""POST HOC analyses added after the panel review of 12 December 2026 (not in PROTOCOL.md):
 1. how many analyses the benchmark fixes (probability exactly 0 or 1 in all retained draws);
 2. how much the classification depends on the interval method switching inside leave-one-out;
 3. one analysis per review chosen before looking at significance.
Also checks that the refitted tau-squared, pooled estimate and classification equal the saved per-analysis values.
Usage: python code/10_posthoc.py <scratch folder>"""
import sys, json, pickle
from pathlib import Path
import numpy as np
import pandas as pd
from engine import crit_tables, states, loo_states, pooled, NM

PAPER = Path(__file__).resolve().parent.parent
R = PAPER / "results"
BOOT, SEED = 2000, 20261213
z, tt = crit_tables()
main = pd.read_csv(R / "per_analysis_results.csv")
reviews = np.array(sorted(main.review.unique()))
W = np.random.default_rng(SEED).multinomial(len(reviews), np.full(len(reviews), 1 / len(reviews)), size=BOOT)


def boot(df, col):
    """percentage of df with col == 1, review-cluster bootstrap (same resamples as 04_analyze.py)."""
    g = df.assign(o=df[col], c=1).groupby("review")[["o", "c"]].sum().reindex(reviews, fill_value=0)
    T = W @ g.to_numpy(float)
    T = T[T[:, 1] > 0]
    return dict(n=int(len(df)), dependent=int(df[col].sum()), pct=100 * float(df[col].mean()),
                ci=[100 * float(np.percentile(T[:, 0] / T[:, 1], q)) for q in (2.5, 97.5)])


S = main[(main.handbook_state != 0) & (main.handbook_kept >= 100)]
out = {}

# 1. analyses whose outcome the benchmark fixes
zero, one = S.handbook_E == 0, S.handbook_E == 1
fixed = zero | one
agree = S.handbook_any == S.handbook_E
rest = S[~fixed]
out["fixed_by_benchmark"] = dict(
    n=int(len(S)), probability_0=int(zero.sum()), probability_1=int(one.sum()), fixed=int(fixed.sum()),
    fixed_pct=100 * float(fixed.mean()), fixed_and_observed_matches=int((fixed & agree).sum()),
    not_fixed=int(len(rest)), not_fixed_observed_pct=100 * float(rest.handbook_any.mean()),
    not_fixed_expected_pct=100 * float(rest.handbook_E.mean()))

# 2. interval method switching
elig = {e["ma_id"]: e for e in pickle.load(open(Path(sys.argv[1]) / "elig.pkl", "rb"))["elig"]}
assert sorted(elig) == sorted(main.ma_id)
rows = []
for r in S.itertuples():
    y, v = elig[r.ma_id]["y"], elig[r.ma_id]["v"]
    k = len(y)
    full = np.zeros(NM, np.int8)
    tau2, _ = states(y, v, z, tt, full)
    loo, _ = loo_states(y, v, z, tt)
    assert k == r.k and full[0] == r.handbook_state and abs(tau2 - r.tau2) <= 1e-9 * (1 + r.tau2)
    assert abs(pooled(y, v, tau2)[0] - r.estimate) <= 1e-9 * (1 + abs(r.estimate))
    hk = tau2 > 0 and k > 2
    lost, switched, held = [], [], []
    for j in range(k):
        keep = np.arange(k) != j
        tmp = np.zeros(NM, np.int8)
        t2, _ = states(y[keep], v[keep], z, tt, tmp)
        assert tmp[0] == loo[j, 0]
        lost.append(bool(loo[j, 0] != full[0]))
        switched.append(bool((t2 > 0 and k - 1 > 2) != hk))
        # column 2 = Hartung-Knapp always, column 1 = Wald: the full analysis's method kept
        held.append(bool(loo[j, 2 if hk else 1] != full[0]))
    dep = any(lost)
    assert int(dep) == r.handbook_any
    rows.append(dict(ma_id=r.ma_id, review=r.review, k=k, tau2_positive=int(tau2 > 0), dep=int(dep), held=int(any(held)),
                     only_switch=int(dep and all(s for l, s in zip(lost, switched) if l))))
d = pd.DataFrame(rows)
k3 = d[(d.k == 3) & (d.tau2_positive == 1)]
out["interval_switch"] = dict(
    dependent=int(d.dep.sum()), dependent_only_through_switch=int(d.only_switch.sum()),
    dependent_only_through_switch_pct=100 * float(d.only_switch.sum() / d.dep.sum()),
    held_fixed=boot(d, "held"), held_fixed_3_or_4_studies=boot(d[d.k <= 4], "held"),
    dependent_to_not=int(((d.dep == 1) & (d.held == 0)).sum()), not_to_dependent=int(((d.dep == 0) & (d.held == 1)).sum()),
    three_studies_tau2_positive=dict(n=int(len(k3)), dependent=int(k3.dep.sum()), dependent_held_fixed=int(k3.held.sum())))

# 3. one analysis per review, chosen before looking at significance
first = main.sort_values(["review", "group", "number"]).groupby("review").head(1)
out["first_eligible_per_review"] = boot(first[first.handbook_state != 0], "handbook_any")
out["first_eligible_per_review"]["reviews"] = int(len(first))
json.dump(out, open(R / "posthoc.json", "w"), indent=1)
print(json.dumps(out, indent=1))
