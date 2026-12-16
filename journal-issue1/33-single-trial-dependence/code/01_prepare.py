"""Load the corpus with the corrected loader and apply the protocol's eligibility rules (section 4).
Study-level data are written ONLY to the scratch folder given as argument, never into the paper folder.
Usage: PAIRWISE70_DIR=<rda folder> python code/01_prepare.py <scratch folder>"""
import sys, os, json, pickle, hashlib, collections, re
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PAPER = HERE.parent
# loader_fixed.py and results/true_analyses_fault_flags.csv are copies from the project's earlier loader study
# (added after the panel review of 12 December 2026 so that this folder runs on its own).
sys.path.insert(0, str(HERE))
from loader_fixed import load_rda_file  # noqa: E402

TABLE_SHA = "81b9d9d2c3076fbb4d09120d0e2f2e7303458bb4638e26aa6792656e72984a14"
TOL_REL, TOL_ABS = 1e-4, 1e-6
RATIO_BIN = {"OR", "RR", "PetoOR"}


def num(d, c):
    if c not in d.columns:
        return np.full(len(d), np.nan)
    return pd.to_numeric(d[c], errors="coerce").to_numpy(float)


def candidates(d, typ):
    """measure -> (yi, vi, natural-scale estimate used to match Cochrane's stored study 'Mean')."""
    c = {}
    with np.errstate(all="ignore"):
        if typ == "binary":
            a, n1 = num(d, "Experimental.cases"), num(d, "Experimental.N")
            cc, n2 = num(d, "Control.cases"), num(d, "Control.N")
            b, dd = n1 - a, n2 - cc
            zero = (a == 0) | (b == 0) | (cc == 0) | (dd == 0)
            k = np.where(zero, 0.5, 0.0)
            A, B, C, D = a + k, b + k, cc + k, dd + k
            lor, vor = np.log(A * D / (B * C)), 1 / A + 1 / B + 1 / C + 1 / D
            lrr = np.log((A / (A + B)) / (C / (C + D)))
            vrr = 1 / A - 1 / (A + B) + 1 / C - 1 / (C + D)
            both = ((a == 0) & (cc == 0)) | ((b == 0) & (dd == 0))  # not estimable as a ratio
            for y, v in ((lor, vor), (lrr, vrr)):
                y[both] = np.nan; v[both] = np.nan
            oe, var = num(d, "O.E"), num(d, "Variance")
            rd = a / n1 - cc / n2
            vrd = A * B / (A + B) ** 3 + C * D / (C + D) ** 3
            c["OR"] = (lor, vor, np.exp(lor))
            c["RR"] = (lrr, vrr, np.exp(lrr))
            c["PetoOR"] = (oe / var, 1 / var, np.exp(oe / var))
            c["RD"] = (rd, vrd, rd)
        elif typ == "continuous":
            m1, s1, n1 = num(d, "Experimental.mean"), num(d, "Experimental.SD"), num(d, "Experimental.N")
            m2, s2, n2 = num(d, "Control.mean"), num(d, "Control.SD"), num(d, "Control.N")
            ok = (s1 > 0) & (s2 > 0) & (n1 > 0) & (n2 > 0)
            md = np.where(ok, m1 - m2, np.nan)
            vmd = np.where(ok, s1 ** 2 / n1 + s2 ** 2 / n2, np.nan)
            sp = np.sqrt(((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / (n1 + n2 - 2))
            J = 1 - 3 / (4 * (n1 + n2 - 2) - 1)
            g = np.where(ok, md / sp * J, np.nan)
            vg = np.where(ok, (n1 + n2) / (n1 * n2) + g ** 2 / (2 * (n1 + n2)), np.nan)
            c["MD"] = (md, vmd, md)
            c["SMD"] = (g, vg, g)
        else:
            g, se = num(d, "GIV.Mean"), num(d, "GIV.SE")
            v = np.where(se > 0, se ** 2, np.nan)
            c["GIV"] = (g, v, g)
            c["expGIV"] = (g, v, np.exp(g))
    return c


def match(est, mean):
    ok = np.isfinite(est) & np.isfinite(mean)
    return ok & (np.abs(est - mean) <= TOL_ABS + TOL_REL * np.abs(mean))


def choose(d, typ):
    cand = candidates(d, typ)
    mean = num(d, "Mean")
    best, nbest = None, 0
    for name, (_, _, nat) in cand.items():
        n = int(match(nat, mean).sum())
        if n > nbest:
            best, nbest = name, n
    if best is None:
        best = {"binary": "OR", "continuous": "MD", "giv": "GIV"}[typ]
    return best, cand


def latest_versions(review_ids):
    best = {}
    for r in review_ids:
        m = re.match(r"(CD\d+)(?:_pub(\d+))?", r)
        cd, p = m.group(1), int(m.group(2) or 0)
        if cd not in best or p > best[cd][0]:
            best[cd] = (p, r)
    return {v[1] for v in best.values()}


def main(scratch):
    data = Path(os.environ["PAIRWISE70_DIR"])
    table_path = PAPER / "results" / "true_analyses_fault_flags.csv"
    assert hashlib.sha256(table_path.read_bytes()).hexdigest() == TABLE_SHA
    table = pd.read_csv(table_path)
    files = sorted(data.glob("*.rda"))
    latest = latest_versions([f.stem for f in files])
    cnt = collections.OrderedDict()
    excl = collections.Counter()
    seen = {}
    elig, repeated = [], []
    dois = {}
    for f in files:
        rv = load_rda_file(f)
        dois[rv.review_id] = rv.review_doi
        for g in rv.analyses:
            typ = g.data_type.value
            seen[g.ma_id] = (typ, len(g.df))
            if rv.review_id not in latest:
                excl["rule1_not_latest_version"] += 1
                continue
            d = g.df
            meas, cand = choose(d, typ)
            y, v, nat = cand[meas]
            ok = np.isfinite(y) & np.isfinite(v) & (v > 0)
            if ok.sum() < 3:
                excl["rule4_fewer_than_3_usable_studies"] += 1
                continue
            study = d["Study"].astype(str).str.strip().to_numpy()[ok]
            sub = d["Subgroup"].fillna("").astype(str).str.strip().to_numpy()[ok] if "Subgroup" in d.columns else np.array([""] * int(ok.sum()))
            mean = num(d, "Mean")[ok]
            rep = bool(match(nat[ok], mean).all())
            e = dict(ma_id=g.ma_id, review=rv.review_id, group=g.analysis_group, number=g.analysis_number,
                     dtype=typ, measure=meas, y=y[ok].astype(float), v=v[ok].astype(float),
                     subgrouped=bool((sub != "").any()), reproduced=rep,
                     n_rows_dropped=int((~ok).sum()), n_rows_reproduced=int(match(nat[ok], mean).sum()))
            if len(set(study)) < len(study):
                excl["rule5_repeated_study_label"] += 1
                repeated.append(e)
            else:
                elig.append(e)
    # the loader must reproduce the corrected analysis table exactly
    assert len(seen) == len(table), (len(seen), len(table))
    for r in table.itertuples():
        assert seen[r.ma_id] == (r.fixed_type, r.k_rows), (r.ma_id, seen[r.ma_id], r.fixed_type, r.k_rows)
    elig.sort(key=lambda e: e["ma_id"])
    repeated.sort(key=lambda e: e["ma_id"])
    cnt["review_files"] = len(files)
    cnt["distinct_reviews"] = len(latest)
    cnt["analyses_total"] = len(seen)
    cnt["analysis_list_matches_corrected_table"] = True
    for key in ("rule1_not_latest_version", "rule4_fewer_than_3_usable_studies", "rule5_repeated_study_label"):
        cnt["excluded_" + key] = excl[key]
    cnt["eligible_analyses"] = len(elig)
    cnt["eligible_reviews"] = len({e["review"] for e in elig})
    cnt["eligible_by_type"] = dict(collections.Counter(e["dtype"] for e in elig))
    cnt["eligible_by_measure"] = dict(collections.Counter(e["measure"] for e in elig))
    cnt["eligible_study_results"] = int(sum(len(e["y"]) for e in elig))
    cnt["eligible_study_results_matching_stored_estimate"] = int(sum(e["n_rows_reproduced"] for e in elig))
    cnt["eligible_analyses_all_estimates_reproduced"] = int(sum(e["reproduced"] for e in elig))
    cnt["largest_k"] = int(max(len(e["y"]) for e in elig))
    (PAPER / "results").mkdir(exist_ok=True)
    json.dump(cnt, open(PAPER / "results" / "eligibility_counts.json", "w"), indent=1)
    pickle.dump(dict(elig=elig, repeated=repeated, dois=dois), open(Path(scratch) / "elig.pkl", "wb"))
    print(json.dumps(cnt, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
