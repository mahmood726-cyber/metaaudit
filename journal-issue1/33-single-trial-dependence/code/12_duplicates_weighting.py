"""POST HOC analyses added after the second panel review (PANEL_16dec.md; not in PROTOCOL.md):
 1. exact within-review copies (same study estimates and variances), and every comparison with one copy of each;
 2. the proportion averaged over reviews (each review counts once).
Usage: python code/12_duplicates_weighting.py <scratch folder>"""
import sys, json, pickle
from pathlib import Path
import numpy as np
import pandas as pd

PAPER = Path(__file__).resolve().parent.parent
R = PAPER / "results"
BOOT, SEED = 2000, 20261213
main = pd.read_csv(R / "per_analysis_results.csv")
reviews = np.array(sorted(main.review.unique()))
W = np.random.default_rng(SEED).multinomial(len(reviews), np.full(len(reviews), 1 / len(reviews)), size=BOOT)
elig = {e["ma_id"]: e for e in pickle.load(open(Path(sys.argv[1]) / "elig.pkl", "rb"))["elig"]}
assert sorted(elig) == sorted(main.ma_id)


def data_key(ma_id):
    e = elig[ma_id]
    return tuple(sorted(zip(e["y"].tolist(), e["v"].tolist())))


main["key"] = [data_key(i) for i in main.ma_id]
main = main.sort_values(["review", "group", "number"])
main["copy"] = main.duplicated(["review", "key"])  # second and later occurrences
size = main.groupby(["review", "key"]).ma_id.transform("size")


def ci(x):
    return [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]


def boot(df, obs, exp=None):
    """percentage (and observed minus expected) over analyses, review-cluster bootstrap as in 04_analyze.py."""
    g = df.assign(o=df[obs], e=df[exp] if exp else 0.0, c=1).groupby("review")[["o", "e", "c"]].sum()
    T = W @ g.reindex(reviews, fill_value=0).to_numpy(float)
    T = T[T[:, 2] > 0]
    out = dict(n=int(len(df)), reviews=int(df.review.nunique()), dependent=int(df[obs].sum()),
               O=100 * float(df[obs].mean()), O_ci=ci(100 * T[:, 0] / T[:, 2]))
    if exp:
        out.update(E=100 * float(df[exp].mean()), diff=100 * float((df[obs] - df[exp]).mean()),
                   diff_ci=ci(100 * (T[:, 0] - T[:, 1]) / T[:, 2]))
    return out


def per_review(df):
    """mean over reviews of each review's own proportion."""
    m = df.groupby("review").handbook_any.mean().reindex(reviews)
    v = m.fillna(0).to_numpy(float)
    has = m.notna().to_numpy(float)
    d = W @ has
    return dict(reviews=int(has.sum()), pct=100 * float(m.mean()), ci=ci(100 * (W @ v)[d > 0] / d[d > 0]))


def block(df):
    s = df[(df.handbook_state != 0) & (df.handbook_kept >= 100)]
    ns = df[(df.handbook_state == 0) & (df.handbook_kept >= 100)]
    kcat = pd.cut(s.k, [2, 4, 9, 19, 10 ** 6], labels=["3-4", "5-9", "10-19", "20 or more"])
    wcat = pd.cut(s.max_weight_share, [0, .25, .5, 1.01], right=False,
                  labels=["under 25%", "25% to under 50%", "50% or more"])
    pcat = pd.cut(s.p, [-1, .001, .01, .05], right=False,
                  labels=["under 0.001", "0.001 to under 0.01", "0.01 to under 0.05"])
    strata = {name: {str(l): boot(s[cat == l], "handbook_any", "handbook_E") for l in cat.cat.categories}
              for name, cat in (("studies", kcat), ("p_value", pcat), ("largest_weight", wcat))}
    strata["data_type"] = {str(l): boot(s[s["dtype"] == l], "handbook_any", "handbook_E")
                           for l in sorted(s["dtype"].unique())}
    return dict(eligible=int(len(df)), primary=boot(s, "handbook_any", "handbook_E"),
                largest=boot(s, "handbook_largest", "handbook_E_largest"),
                nonsignificant=boot(ns, "handbook_any", "handbook_E"), per_review=per_review(s), strata=strata)


S = main[(main.handbook_state != 0) & (main.handbook_kept >= 100)]
NS = main[main.handbook_state == 0]
per = S.groupby("review").size().sort_values(ascending=False)
top = S[S.review.isin(per.index[:10])]
first = main.groupby("review").head(1)
first = first[first.handbook_state != 0]
out = dict(
    copies=dict(eligible=int(main["copy"].sum()), distinct=int((~main["copy"]).sum()),
                significant=int(S["copy"].sum()), significant_distinct=int((~S["copy"]).sum()),
                nonsignificant=int(NS["copy"].sum()), analyses_with_a_copy=int((size > 1).sum()),
                reviews_with_copies=int(main[main["copy"]].review.nunique())),
    all_analyses=block(main), one_copy=block(main[~main["copy"]]),
    concentration=dict(top10_analyses=int(len(top)), top10_pct_of_significant=100 * len(top) / len(S),
                       largest_review_analyses=int(per.iloc[0]) if len(per) else 0,
                       top10_dependent_pct=100 * float(top.handbook_any.mean()),
                       other_dependent_pct=100 * float(S[~S.review.isin(per.index[:10])].handbook_any.mean()),
                       median_k_all_significant=float(S.k.median()),
                       median_k_first_eligible=float(first.k.median())))
json.dump(out, open(R / "duplicates_weighting.json", "w"), indent=1)
a, b = out["all_analyses"], out["one_copy"]
print(out["copies"], out["concentration"])
for n, x in (("all", a), ("one copy", b)):
    print(n, x["eligible"], {k: x[k] for k in ("primary", "largest", "nonsignificant", "per_review")})
for g in a["strata"]:
    for l in a["strata"][g]:
        print(g, l, round(a["strata"][g][l]["O"], 1), round(b["strata"][g][l]["O"], 1), b["strata"][g][l]["n"])
