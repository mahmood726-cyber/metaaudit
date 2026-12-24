"""Check every number in manuscript.md (and the supplement) against the saved results.

1. Each CHECK is a phrase of the manuscript rebuilt from the result files; it must occur in the text.
2. Every number left in the text outside those phrases must be a listed design constant.
3. supplement.md must equal what 12_make_supplement.py writes from the results.
Exit code 1 on any mismatch. Usage: python verify_numbers.py
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT, RES = HERE.parent, HERE.parent / "results"


def read(name, **kw):
    return pd.read_csv(RES / name, **kw)


def js(name):
    return json.loads((RES / name).read_text(encoding="utf-8"))


def f(x):          # proportion -> percentage with one decimal
    return f"{100 * x + 0:.1f}"


def iv(r):
    return f"{f(r.lo)} to {f(r.hi)}"


def worked_rows(W):
    """Rows of Table 3 (invented example) from results/worked_example.json."""
    rows = []
    for i, st in enumerate(W["studies"]):
        rows.append(f"| {st['id']} | {st['events_treated']}/{st['n_treated']} | {st['events_control']}/{st['n_control']} | "
                    f"{W['study_RR'][i]:.2f} | {100 * W['study_RD'][i]:.0f} | {100 * W['weight_share_RR'][i]:.1f} | {100 * W['weight_share_RD'][i]:.1f} |")
    pooled = (f"| Pooled | | | {W['pooled_RR']:.2f} ({W['RR_lo']:.2f} to {W['RR_hi']:.2f}) | "
              f"{100 * W['pooled_RD']:.1f} ({100 * W['RD_lo']:.1f} to {100 * W['RD_hi']:.1f}) | 100 | 100 |")
    return rows, pooled


def planted_checks(add):
    pl = js("sim_planted.json")
    T = pl["scenarios"]
    top = max(r["rise"] for r in T)
    assert top < pl["rule_points"] / 100 and pl["reps"] == 40 and {r["spread"] for r in T} == {0, 0.1, 0.3, 0.5, 0.01, 0.03, 0.05}
    for truth in ("RR", "RD"):   # "made simulated results less often significant"
        g = [r for r in T if r["truth"] == truth]
        assert g[-1]["sigRR"] < g[0]["sigRR"] and g[-1]["sigRD"] < g[0]["sigRD"]
    add(f"raised it by at most {100 * top:.1f} points (post hoc)")
    add(f"planted between-study variation raised disagreement by at most {100 * top:.1f} points (Table S10)")
    add(f"compare these rates with the observed {f(pl['observed'])}%")
    add(f"disagreement rises by more than {pl['rule_points']} points")


def build_checks():
    P = read("primary_set.csv")
    prim = read("sum_primary.csv").set_index("measure")
    first = read("sum_first_per_review.csv").set_index("measure")
    rand = read("sum_random_one_per_review.csv").set_index("measure")
    macro = read("sum_macro.csv").set_index("measure").macro_mean
    elig = read("sum_eligibility.csv").iloc[0]
    q7 = read("sum_q7.csv").iloc[0]
    het = read("sum_heterogeneity.csv").iloc[0]
    ctrl = read("sum_ctrl_desc.csv").iloc[0]
    sens = read("sum_sensitivity.csv")
    strata = read("sum_strata.csv")
    sim = read("sim_summary.csv", keep_default_na=False, na_values=["", "NA"]).set_index("scenario")
    m = read("sim_matched_summary.csv", keep_default_na=False, na_values=["", "NA"]).set_index("scenario")
    mset, mcat = js("sim_matched.json"), read("sim_matched_by_ctrl_sd.csv").set_index("cat")
    kap = read("sum_kappa.csv").iloc[0]
    yard = read("posthoc_yardsticks.csv").set_index("comparison")
    direc = read("posthoc_direction.csv").set_index("method")
    post, mech, py = js("posthoc.json"), js("mechanism.json"), js("independent_python.json")
    y = lambda name: yard.loc[name]
    mh, fe = y("RR vs RD, Mantel-Haenszel fixed effect"), y("RR vs RD, inverse-variance fixed effect")
    dl, hk = y("RR vs RD, DerSimonian-Laird random effects"), y("RR vs RD, REML with Hartung-Knapp")
    S = lambda var, level, out: strata[(strata.stratum == var) & (strata.level.astype(str).str.upper() == level.upper()) & (strata.outcome == out)].est.iloc[0]
    n = int(elig.primary_converged)
    anysig = int(prim.num["sigany"])
    k = P.k_p1
    excess = post["observed_minus_simulated"]
    assert mech["attrition"]["primary"] == n == len(P) == py["n_eligible_python"]
    assert post["n_direction_discordant_any_significant"] == 0 and prim.num["opp"] == 0
    zshare = mech["share_discordant_with_one_z_within_0.5_of_1.96"]

    c = []
    add = c.append
    fac = mset["matched_factor"]
    rrm, rdm, mnull, rr1, rd1 = m.loc[f"RR_{fac}"], m.loc[f"RD_{fac}"], m.loc["null"], m.loc["RR_1.0"], m.loc["RD_1.0"]
    pp = js("posthoc_panel.json")
    rar, gp, mr = pp["rarity"], pp["i2_gap"], pp["mh_random"]
    pc = lambda r: f(r["est"])
    ci_ = lambda r: f"{f(r['lo'])} to {f(r['hi'])}"
    x = js("exact_copies.json")
    o1, sm = x["one_copy"], x["sim_one_copy"]
    rr7, rd7 = sm["scenarios"]["RR_0.7"], sm["scenarios"]["RD_0.7"]
    assert sm["best_factor"] == "0.7" and x["all"]["sigx"]["num"] == prim.num["sigx"] and x["analyses_all"] == n
    assert abs(x["sim_all"]["scenarios"]["RR_0.7"]["sigx"]["est"] - m.sigx["RR_0.7"]) < 1e-9
    assert abs(1 / o1["sigx"]["est"] - 10) < 0.5                                                  # "one in ten"
    assert pp["check_ivdl_verdicts_differing"] == 0 and pp["check_max_abs_diff_mh_fixed_vs_metafor"] < 1e-9
    assert mr["sig"]["n"] == mh.n and pp["mh_random_corrected"]["sig"]["n"] == n
    nc_ = y("RR of non-events vs RD, REML random effects")
    assert rar["event_rarer"]["events"]["num"] + rar["event_commoner"]["events"]["num"] == prim.num["sigx"]
    assert rar["event_rarer"]["non_events"]["num"] + rar["event_commoner"]["non_events"]["num"] == nc_.num
    five = [dl.est, fe.est, hk.est, prim.est["sigx"], mr["sig"]["est"]]
    pts2 = lambda r: f"{100 * r['est']:.1f}"

    add("in 2,877 re-pooled Cochrane analyses")
    # abstract
    add(f"We re-analysed {n:,} Cochrane meta-analyses")
    add(f"Significance verdicts differed in {f(prim.est['sigx'])}% of analyses (95% interval {iv(prim.loc['sigx'])}), and in {f(o1['sigx']['est'])}% without exact copies of analyses (post hoc).")
    add(f"Direction differed in {f(prim.est['dir'])}% ({iv(prim.loc['dir'])}), but in {f(first.est['dir'])}% when only the first analysis of each review was used, so that result is not stable.")
    add(f"The importance verdict differed in {f(prim.est['thr'])}% ({iv(prim.loc['thr'])}).")
    add(f"Five of six pooling methods gave significance disagreement of {f(min(five))}% to {f(max(five))}%; Mantel-Haenszel fixed-effect pooling gave {f(mh.est)}%.")
    add(f"Post hoc, disagreement was {pc(rar['recoded_to_rarer'])}% when the risk ratio always counted the rarer outcome and {pc(rar['recoded_to_commoner'])}% when it always counted the commoner one.")
    # introduction, methods
    add(f"{int(elig.binary_analyses):,} analyses were binary")
    add(f"It found the same {py['n_eligible_python']:,} analyses")
    assert max(py["re_RR_max_abs_diff_est"], py["re_RD_max_abs_diff_est"]) < 1e-7 and py["n_k_mismatch"] == 0
    assert not any(py[key] for key in ("re_RR_verdict_mismatch", "re_RD_verdict_mismatch", "mh_RR_verdict_mismatch", "mh_RD_verdict_mismatch"))
    add(f"used all {n:,} analyses with {mset['reps']} replicates")
    f2, f3, f4 = [v for v in mset["mean_significance_gap"] if v != "1.0"]
    add(f"multiplied by 1, {f2}, {f3} or {f4}")
    add(f"frequency of significance, {mset['matched_factor']}, was chosen after seeing the results.")
    # analyses
    add(f"Of {int(elig.binary_analyses):,} binary analyses, {int(elig.k_p1_ge3):,} had at least three informative studies and {n:,} of these")
    add(f"They came from {int(elig.reviews_cd)} reviews. The median number of studies was {k.median():.0f} (interquartile range {k.quantile(.25):.0f} to {k.quantile(.75):.0f}), "
        f"{int(elig.analyses_with_zero_cell):,} analyses had at least one zero cell, and the median control-group risk was {f(ctrl.median_ctrl_mean)}%.")
    # main results
    add(f"opposite signs in {int(prim.num['dir'])} analyses ({f(prim.est['dir'])}%)")
    add(f"Significance verdicts differed in {int(prim.num['sigx'])} analyses ({f(prim.est['sigx'])}%): the RR alone was significant in {int(prim.num['sig1only'])} and the RD alone in {int(prim.num['sig2only'])}.")
    add(f"Of {anysig:,} analyses significant on at least one measure, {f(prim.num['sigx'] / anysig)}% were significant on only one.")
    for label, key in [("Opposite direction", "dir"), ("One significant, one not", "sigx"), ("Different importance verdict", "thr")]:
        add(f"| {label} | {f(prim.est[key])} ({iv(prim.loc[key])}) | {int(prim.num[key])} | {f(first.est[key])} | "
            f"{f(rand['mean'][key])} ({f(rand['min'][key])} to {f(rand['max'][key])}) | {f(macro[key])} |")
    add(f"All {n:,} analyses")
    add(f"First analysis per review (n = {int(first.den['dir'])})")
    assert first.num["opp"] == 0 and rand["max"]["opp"] == 0 and macro["opp"] == 0 and direc.est["Mantel-Haenszel fixed effect"] == 0
    for key_ in ("dir", "sigx", "thr"):   # stability rule: only direction, first analysis per review, leaves the interval
        for value in (first.est[key_], rand["mean"][key_], macro[key_]):
            assert (prim.lo[key_] <= value <= prim.hi[key_]) != (key_ == "dir" and value == first.est["dir"])
    add(f"direction disagreement with the first analysis per review was {f(first.est['dir'])}%, outside {iv(prim.loc['dir'])}")
    iv_rows = sens[~sens.analysis.isin(["M-H fixed effect", "RD>=0.01, RR 0.9/1.11", "RD>=0.05, RR 0.8/1.25"])]
    sx = iv_rows[iv_rows.measure == "sigx"].est
    add(f"significance disagreement stayed between {f(sx.min())}% and {f(sx.max())}%")
    add(f"Of the {n:,} analyses, {x['analyses_removed']} (from {x['reviews_with_copies']} reviews) were exact copies of an earlier analysis in the same review (post hoc).")
    add(f"With one of each, {x['analyses_one_copy']:,} analyses remained, and significance differed in {f(o1['sigx']['est'])}% ({f(o1['sigx']['lo'])} to {f(o1['sigx']['hi'])}), direction in {f(o1['dir']['est'])}% and importance in {f(o1['thr']['est'])}%")
    # pooling
    add(f"Five of the six methods gave significance disagreement of {f(min(five))}% to {f(max(five))}%")
    add(f"differed in significance in {int(mh.num)} of {int(mh.n):,} analyses ({f(mh.est)}%)")
    add(f"Mantel-Haenszel random effects did not share this agreement ({pc(mr['sig'])}%), nor did inverse-variance weighting without between-study variance ({f(fe.est)}%).")
    add(f"| Mantel-Haenszel, fixed effect | {int(mh.n):,} | 0.0 | {f(mh.est)} ({iv(mh)}) |")
    add(f"| Mantel-Haenszel, DerSimonian-Laird random effects (post hoc) | {int(mr['sig']['n']):,} | {pc(mr['dir'])} | {pc(mr['sig'])} ({ci_(mr['sig'])}) |")
    add(f"| Inverse variance, fixed effect (post hoc) | {int(fe.n):,} | {f(direc.est['inverse-variance fixed effect'])} | {f(fe.est)} ({iv(fe)}) |")
    add(f"| Inverse variance, DerSimonian-Laird | {int(dl.n):,} | {f(direc.est['DerSimonian-Laird'])} | {f(dl.est)} ({iv(dl)}) |")
    add(f"| Inverse variance, REML (primary) | {n:,} | {f(prim.est['dir'])} | {f(prim.est['sigx'])} ({iv(prim.loc['sigx'])}) |")
    hkdir = sens[(sens.analysis == "HKSJ (knha, no floor)") & (sens.measure == "dir")].est.iloc[0]
    add(f"| Inverse variance, REML with Hartung-Knapp | {int(hk.n):,} | {f(hkdir)} | {f(hk.est)} ({iv(hk)}) |")
    add(f"with REML, disagreement was {f(prim.est['sigx'])}%.")
    add(f"larger heterogeneity on the RD scale (median I² {het.median_I2_RD:.1f}% against {het.median_I2_RR:.1f}% for the RR; Supplement)")
    # rarity and heterogeneity
    a_, b_ = rar["event_rarer"], rar["event_commoner"]
    add(f"Where the counted event was the rarer outcome ({a_['events']['n']:,} analyses), the RR of events disagreed with the RD in {pc(a_['events'])}% and the RR of non-events in {pc(a_['non_events'])}%. "
        f"Where it was the commoner outcome ({b_['events']['n']} analyses), the figures were {pc(b_['events'])}% and {pc(b_['non_events'])}%.")
    add(f"gave disagreement in {pc(rar['recoded_to_rarer'])}% (95% interval {ci_(rar['recoded_to_rarer'])}); counting the commoner outcome gave {pc(rar['recoded_to_commoner'])}% ({ci_(rar['recoded_to_commoner'])})")
    add(f"it was {pc(gp['within_5'])}% where their I² values (the share of variation between studies beyond chance) were within 5 points, and {pc(gp['higher_over_25'])}% where that of the RD was higher by more than 25 points.")
    # simulations
    assert (m.n == n).all() and mset["reps"] == 40 and mset["r_version"] == "4.6.0" and fac == "0.7"
    add(f"verdicts differed in {f(rr1.sigx)}% under one common RR and {f(rd1.sigx)}% under one common RD")
    add(f"With effects multiplied by {fac}, so that")
    add(f"the figures were {f(rrm.sigx)}% and {f(rdm.sigx)}%, and {f(mnull.sigx)}% with no effect (Monte Carlo standard error at most {100 * mset['max_mcse']:.2f} points).")
    assert mcat.observed["<=0.05"] > max(mcat.RRconst["<=0.05"], mcat.RDconst["<=0.05"])
    assert all(mcat.observed[c_] < min(mcat.RRconst[c_], mcat.RDconst[c_]) for c_ in ("0.05-0.10", ">0.10"))
    low = pp["lowest_spread"]
    assert low["RR"]["lo"] < 0 < low["RR"]["hi"] and low["RD"]["lo"] < 0 < low["RD"]["hi"]
    # limitations
    add(f"Only {n:,} of {int(elig.binary_analyses):,} binary analyses were eligible")
    add(f"in {100 * zshare:.0f}% of disagreements")
    s_all = sens[(sens.analysis == "S-all (no subgroup rule)") & (sens.measure == "sigx")].est.iloc[0]
    assert abs(s_all - prim.est["sigx"]) < 0.02                                                   # "changed little"
    assert abs(1 / prim.est["sigx"] - 9) < 0.5                                                    # "one in nine"
    # added 23 December 2026 (F items of REVIEW_fresh_22dec.md)
    zc, iim, W = js("z_share_check.json"), js("independent_mh_random.json"), js("worked_example.json")
    assert abs(zc["share"] - zshare) < 0.005 and zc["n_discordant"] == prim.num["sigx"]                    # recomputed from primary_set.csv
    assert iim["verdict_mismatch_RR"] == iim["verdict_mismatch_RD"] == 0 and iim["n_compared"] == mr["sig"]["n"]
    assert iim["sigx_python"] == mr["sig"]["num"] == iim["sigx_R"] and iim["dir_python"] == iim["dir_R"] == mr["dir"]["num"]
    assert max(iim["max_abs_diff_est_RR"], iim["max_abs_diff_est_RD"]) < 1e-9
    assert round(100 * prim.est["sigx"]) == 11 and round(100 * o1["sigx"]["est"]) == 10                 # "10 to 11%"
    assert abs(min(five) - 0.104) < 1e-3 and abs(max(five) - 0.133) < 1e-3
    add(f"In {100 * zshare:.0f}% of disagreements at least one z statistic was within 0.5 of the significance limit (post hoc). The measures were never both")
    add(f"{100 * zshare:.0f}% of disagreements at least one z statistic was within 0.5 of the significance limit (post hoc).")
    add(f"Simulations with a constant effect, calibrated post hoc, also produced disagreement ({f(rrm.sigx)}% and {f(rdm.sigx)}%; {f(mnull.sigx)}% with no effect)")
    add("10 to 11% of analyses (one in nine to one in ten) were significant on one measure only.")
    add("This depended on the counted outcome (about 9 points) and on the pooling method (up to 13 points).")
    add("10 to 11% of Cochrane analyses (one in nine, or one in ten without exact copies).")
    add(f"10 to 11% of inverse-variance random-effects meta-analyses (one in nine, or one in ten without exact copies)")
    add(f"This rate depended on the counted event ({pc(rar['recoded_to_rarer'])}% against {pc(rar['recoded_to_commoner'])}%) and on the pooling method ({f(mh.est)}% for Mantel-Haenszel fixed effect, {f(min(five))}% to {f(max(five))}% for five others)")
    A = mech["attrition"]
    assert A["usable_rows_lt3"] + A["k_p1_lt3_because_dz"] == int(elig.k_lt3) and A["multi_sub"] + A["dup_only"] == int(elig.not_single) and A["k_ge3"] - int(elig.not_single) == n
    add(f"Of {A['binary']:,} binary analyses, {int(elig.k_lt3):,} were excluded because fewer than three studies remained ({A['usable_rows_lt3']:,} had fewer than three studies with usable counts; {A['k_p1_lt3_because_dz']} fell below three")
    add(f"leaving {A['k_ge3']:,}. Of these, {int(elig.not_single):,} were excluded ({A['multi_sub']:,} with two or more subgroups, {A['dup_only']} with a study listed twice), leaving {n:,} analyses from {int(elig.reviews_cd)} reviews.")
    add(f"{A['binary']:,} binary analyses; {int(elig.k_lt3):,} excluded for fewer than three studies with usable counts and information on the risk ratio, leaving {A['k_ge3']:,}; {int(elig.not_single):,} excluded for two or more subgroups or a study listed twice, leaving {n:,} analysed.")
    rows, pooled = worked_rows(W)
    for r_ in rows + [pooled]:
        add(r_)
    assert W["RR_p"] < 0.05 < W["RD_p"]
    assert W["weight_share_RR"][3] < 0.005 and 0.4 < W["weight_share_RD"][3] < 0.6               # study D: "almost no weight ... about half"
    add("as we read it on 23 December 2026")
    add(f"In {100 * zshare:.0f}% of the disagreements at least one z statistic was within 0.5 of the limit (post hoc). The {f(prim.est['sigx'])}% therefore")
    add("a second implementation written by the same AI system from the same published algorithm reproduced them (Table S6)")
    add("Table 1 shows an invented example (not from any review) with four studies.")
    add("Here the RR is significant and the RD is not.")
    planted_checks(add)
    return c


# numbers that are design constants, settings, dates, bibliography of the text, or plain words
ALLOWED = set("""0 1 2 3 4 5 8 10 12 13 14 15 16 17 18 20 25 27 35 50 75 95 100 500 1,500 2,000 200 595 1.25 0.80 0.02 0.05 0.10 0.5 0.99 0.001 0.999
                 1e-10 1e-7 9 2026 64,929 125 235 2,071 9.6 5.0.1 4.6.0 1%
                 40 0.6 1,500 20261209 20261212 0.1 0.3 0.01 0.03""".split())
ALLOWED.add("2024")        # year REML became available in Review Manager (reference 20)
ALLOWED.update({"2.0.0", "591"})   # data package version; distinct review numbers among its 595 files


def main():
    text = (ROOT / "manuscript.md").read_text(encoding="utf-8")
    body = text.split("\n## References", 1)[0]
    checks = build_checks()
    failed = [c for c in checks if c not in body]
    rest = body.replace("SHA-256", " ")
    for c in sorted((c for c in checks if c in body), key=len, reverse=True):
        rest = rest.replace(c, " ")
    rest = re.sub(r"\[\d[\d,\s\-]*\]", " ", rest)                                    # citation brackets
    rest = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", rest)                                # image paths
    rest = re.sub(r"(Figure|Table|Tables) S?\d+( and S?\d+)?|P value|R²|I²|× n[12]|n[12]\b|S\d\b", " ", rest)
    numbers = re.findall(r"(?<![\w.,])(\d+e-\d+|\d+(?:\.\d+){2}|\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(?![\w]|[.,]\d)", rest)
    unexplained = sorted({x for x in numbers if x not in ALLOWED})

    before = (ROOT / "supplement.md").read_text(encoding="utf-8")
    subprocess.run([sys.executable, str(HERE / "12_make_supplement.py")], check=True, capture_output=True)
    supplement_same = before == (ROOT / "supplement.md").read_text(encoding="utf-8")
    strata, post = read("sum_strata.csv"), js("posthoc.json")
    pick = lambda var, level, out: f(strata[(strata.stratum == var) & (strata.level.astype(str).str.upper() == level) & (strata.outcome == out)].est.iloc[0])
    static = [f"Direction differed in {pick('sparse', 'FALSE', 'dir')}% of analyses with no zero cell", f"{pick('rare', 'TRUE', 'sigx')}% in that group"]
    failed += [s for s in static if s not in before]

    print(f"manuscript phrases checked: {len(checks)} (+{len(static)} in the supplement text)")
    print(f"phrases not found: {len(failed)}")
    for c in failed:
        print("  MISSING:", c)
    print(f"numbers not covered by a check or the constant list: {unexplained}")
    print(f"supplement.md identical to regeneration from results: {supplement_same}")
    mismatches = len(failed) + len(unexplained) + (not supplement_same)
    print(f"MISMATCHES: {mismatches}")
    (RES / "verify_numbers.json").write_text(json.dumps(
        {"phrases_checked": len(checks) + len(static), "phrases_missing": failed, "unexplained_numbers": unexplained,
         "supplement_matches": supplement_same, "mismatches": int(mismatches)}, indent=2), encoding="utf-8")
    sys.exit(1 if mismatches else 0)


if __name__ == "__main__":
    main()
