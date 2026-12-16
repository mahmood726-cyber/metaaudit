"""All estimates in the paper, from the per-analysis summaries (protocol sections 6-10).
Usage: python code/04_analyze.py"""
import json
from pathlib import Path
import numpy as np
import pandas as pd

PAPER = Path(__file__).resolve().parent.parent
R = PAPER / "results"
MINKEPT, BOOT, SEED = 100, 2000, 20261213

main = pd.read_csv(R / "per_analysis_results.csv")
reviews = np.array(sorted(main.review.unique()))


def boot_counts(revs):
    rng = np.random.default_rng(SEED)
    return rng.multinomial(len(revs), np.full(len(revs), 1 / len(revs)), size=BOOT)


W = boot_counts(reviews)


def est(df, obs, exp):
    """O, E, O-E (percentage points), O/E with review-cluster bootstrap intervals."""
    n = len(df)
    if n == 0:
        return dict(n=0)
    g = df.assign(o=df[obs], e=df[exp], c=1).groupby("review")[["o", "e", "c"]].sum().reindex(reviews, fill_value=0)
    T = W @ g.to_numpy(float)
    T = T[T[:, 2] > 0]
    o, e = T[:, 0] / T[:, 2], T[:, 1] / T[:, 2]
    q = lambda x: [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]
    O, E = float(df[obs].mean()), float(df[exp].mean())
    return dict(n=int(n), reviews=int(df.review.nunique()), dependent=int(df[obs].sum()),
                O=100 * O, E=100 * E, diff=100 * (O - E), ratio=O / E if E > 0 else None,
                O_ci=[100 * x for x in q(o)], E_ci=[100 * x for x in q(e)],
                diff_ci=[100 * x for x in q(o - e)], ratio_ci=q(o / e) if (e > 0).all() else None)


def sigset(df, model):
    return df[(df[f"{model}_state"] != 0) & (df[f"{model}_kept"] >= MINKEPT)]


def prim(df, model="handbook"):
    return est(sigset(df, model), f"{model}_any", f"{model}_E")


def decide(x):
    lo, hi = x["diff_ci"]
    if lo > 3:
        return "more than chance"
    if hi < -3:
        return "less than chance"
    if lo >= -3 and hi <= 3:
        return "about as chance"
    return "inconclusive"


out = {}
S = sigset(main, "handbook")
allsig = main[main.handbook_state != 0]
out["flow"] = dict(eligible=int(len(main)), eligible_reviews=int(main.review.nunique()),
                   significant=int(len(allsig)), significant_dropped_few_draws=int(len(allsig) - len(S)),
                   primary_set=int(len(S)), primary_reviews=int(S.review.nunique()),
                   nonsignificant=int((main.handbook_state == 0).sum()),
                   full_fits_not_converged=int((~main.converged).sum()),
                   loo_fits_not_converged=int(main.loo_nonconverged.sum()),
                   primary_set_studies=int(S.k.sum()), median_k=float(S.k.median()),
                   k_iqr=[float(S.k.quantile(.25)), float(S.k.quantile(.75))],
                   tau2_zero=int((S.tau2 == 0).sum()), hksj_used=int(((S.tau2 > 0) & (S.k > 2)).sum()))
out["primary"] = prim(main)
out["primary"]["decision"] = decide(out["primary"])

P = S[S["handbook_plugin_kept"] >= MINKEPT]
out["plugin_benchmark"] = est(P, "handbook_any", "handbook_plugin_E")
out["largest_study_only"] = est(S, "handbook_largest", "handbook_E_largest")
D = S[S.handbook_any == 1]
out["among_dependent"] = dict(n=int(len(D)), largest_is_critical=int(D.handbook_largest.sum()),
                              largest_is_critical_pct=100 * float(D.handbook_largest.mean()),
                              only_one_study_critical=int((D.handbook_ncrit == 1).sum()),
                              only_one_study_critical_pct=100 * float((D.handbook_ncrit == 1).mean()),
                              reversals=int(S.handbook_reverse.sum()))

strata = {}
kcat = pd.cut(S.k, [2, 4, 9, 19, 10 ** 6], labels=["3-4", "5-9", "10-19", "20 or more"])
wcat = pd.cut(S.max_weight_share, [0, .25, .5, 1.01], right=False, labels=["under 25%", "25% to under 50%", "50% or more"])
pcat = pd.cut(S.p, [-1, .001, .01, .05], right=False, labels=["under 0.001", "0.001 to under 0.01", "0.01 to under 0.05"])
for name, cat in (("studies", kcat), ("data_type", S.dtype_ if "dtype_" in S else S["dtype"]), ("largest_weight", wcat), ("p_value", pcat)):
    strata[name] = {str(level): est(S[cat == level], "handbook_any", "handbook_E")
                    for level in (cat.cat.categories if hasattr(cat, "cat") else sorted(cat.unique()))}
out["strata"] = strata

N = main[(main.handbook_state == 0) & (main.handbook_kept >= MINKEPT)]
out["nonsignificant_gain"] = est(N, "handbook_any", "handbook_E")
out["nonsignificant_gain"]["dropped_few_draws"] = int((main.handbook_state == 0).sum() - len(N))

sens = {}
for key, model in (("a_wald", "wald"), ("b_hksj_always", "hksj"), ("c_hksj_floored", "hksj_floor"),
                   ("d_dl_wald", "dl_wald"), ("e_fixed_effect", "fixed"), ("f_alpha_0.01", "handbook_p01"),
                   ("g_alpha_0.10", "handbook_p10")):
    sens[key] = prim(main, model)
    sens[key]["dropped_few_draws"] = int((main[f"{model}_state"] != 0).sum() - sens[key]["n"])
sens["h_no_subgroups"] = prim(main[~main.subgrouped])
one = S.sort_values(["review", "group", "number"]).groupby("review").head(1)
sens["i_one_per_review"] = est(one, "handbook_any", "handbook_E")
sens["j_k_5_or_more"] = prim(main[main.k >= 5])
size = main.review.map(main.review.value_counts())
sens["k_reviews_up_to_20_analyses"] = prim(main[size <= 20])
rep = pd.read_csv(R / "per_analysis_repeated.csv")
both = pd.concat([main, rep], ignore_index=True)
main_reviews = reviews
reviews = np.array(sorted(both.review.unique()))
W = boot_counts(reviews)
sens["l_with_repeated_labels"] = prim(both)
reviews = main_reviews
W = boot_counts(reviews)
sens["m_all_estimates_reproduced"] = prim(main[main.reproduced])
for v in sens.values():
    v["decision"] = decide(v)
out["sensitivity"] = sens
out["repeated_label_analyses"] = int(len(rep))

ctl = {}
for job in ["neg1", "neg2", "neg3", "neg4", "neg5", "pos"]:
    d = pd.read_csv(R / f"per_analysis_{job}.csv")
    ctl[job] = prim(d)
neg = [ctl[f"neg{i}"]["diff"] for i in range(1, 6)]
ctl["negative_mean_diff"] = float(np.mean(neg))
ctl["negative_range"] = [float(min(neg)), float(max(neg))]
ctl["negative_passes"] = bool(-3 <= ctl["negative_mean_diff"] <= 3)
ctl["positive_passes"] = bool(ctl["pos"]["diff"] > 0)
out["controls"] = ctl

# exploratory: observed dependence by tenth of the analysis-level chance probability
t = pd.qcut(S.handbook_E.rank(method="first"), 10, labels=False)
out["exploratory_calibration"] = [dict(tenth=int(i) + 1, n=int((t == i).sum()), E=100 * float(S.handbook_E[t == i].mean()),
                                       O=100 * float(S.handbook_any[t == i].mean())) for i in range(10)]
# exploratory: difference relative to the mean of the negative controls
out["exploratory_diff_minus_negative_control"] = out["primary"]["diff"] - ctl["negative_mean_diff"]

# exploratory (post hoc): why the positive control was flat, and the same quantities in the controls
ex = {}
for job in ["neg1", "neg2", "neg3", "neg4", "neg5", "pos"]:
    d = pd.read_csv(R / f"per_analysis_{job}.csv")
    ns = d[(d.handbook_state == 0) & (d.handbook_kept >= MINKEPT)]
    ex[job] = dict(gain=est(ns, "handbook_any", "handbook_E"), fixed=prim(d, "fixed"), dl_wald=prim(d, "dl_wald"))
    ex[job]["largest_study_only"] = est(sigset(d, "handbook"), "handbook_largest", "handbook_E_largest")
ng = [ex[f"neg{i}"]["gain"]["diff"] for i in range(1, 6)]
nl = [ex[f"neg{i}"]["largest_study_only"]["diff"] for i in range(1, 6)]
ex["negative_mean_gain_diff"], ex["negative_gain_range"] = float(np.mean(ng)), [float(min(ng)), float(max(ng))]
ex["negative_mean_largest_diff"], ex["negative_largest_range"] = float(np.mean(nl)), [float(min(nl)), float(max(nl))]
out["exploratory_controls"] = ex
out["exploratory_descriptive"] = dict(
    exactly_one_critical_pct_of_significant=100 * float((S.handbook_ncrit == 1).mean()),
    two_or_more_critical=int((S.handbook_ncrit >= 2).sum()),
    one_per_review_median_k=float(one.k.median()),
    median_k_dependent=float(S[S.handbook_any == 1].k.median()),
    median_k_not_dependent=float(S[S.handbook_any == 0].k.median()),
    median_max_weight_pct_dependent=100 * float(S[S.handbook_any == 1].max_weight_share.median()),
    median_max_weight_pct_not_dependent=100 * float(S[S.handbook_any == 0].max_weight_share.median()),
    negative_controls_significant_range=[int(min(ctl[f"neg{i}"]["n"] for i in range(1, 6))), int(max(ctl[f"neg{i}"]["n"] for i in range(1, 6)))],
    minimum_kept_draws_primary=int(S.handbook_kept.min()),
    primary_with_1000_kept=int((S.handbook_kept >= 1000).sum()))

# exploratory: how much room does the conditional benchmark leave to chance?
open_ = S[(S.handbook_E > 0.05) & (S.handbook_E < 0.95)]
out["exploratory_room_for_chance"] = dict(
    n_E_0_to_5pct=int((S.handbook_E <= 0.05).sum()), n_E_95_to_100pct=int((S.handbook_E >= 0.95).sum()),
    n_between=int(len(open_)), pct_between=100 * len(open_) / len(S),
    agreement_when_decided_pct=100 * float(((S.handbook_any == (S.handbook_E >= 0.5).astype(int))[(S.handbook_E <= 0.05) | (S.handbook_E >= 0.95)]).mean()),
    between=est(open_, "handbook_any", "handbook_E"))
dp = pd.read_csv(R / "per_analysis_pos.csv")
sp = sigset(dp, "handbook")
out["exploratory_room_for_chance"]["positive_control_between"] = est(sp[(sp.handbook_E > 0.05) & (sp.handbook_E < 0.95)], "handbook_any", "handbook_E")

json.dump(out, open(R / "results.json", "w"), indent=1)
print(json.dumps({k: out[k] for k in ("flow", "primary", "plugin_benchmark", "largest_study_only", "among_dependent")}, indent=1))
for k, v in out["sensitivity"].items():
    print(k, v["n"], round(v["O"], 2), round(v["E"], 2), round(v["diff"], 2), [round(x, 2) for x in v["diff_ci"]], v["decision"])
for k, v in out["strata"].items():
    for kk, x in v.items():
        print(k, kk, x["n"], round(x["O"], 1), round(x["E"], 1), round(x["diff"], 1), [round(a, 1) for a in x["diff_ci"]])
x = out["nonsignificant_gain"]
print("gain", x["n"], x["O"], x["E"], x["diff"], x["diff_ci"])
for k in ["neg1", "neg2", "neg3", "neg4", "neg5", "pos"]:
    v = ctl[k]
    print(k, v["n"], round(v["O"], 2), round(v["E"], 2), round(v["diff"], 2), [round(a, 2) for a in v["diff_ci"]])
