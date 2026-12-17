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
    # abstract
    add(f"We re-analysed {n:,} Cochrane meta-analyses")
    add(f"different directions in {f(prim.est['dir'])}% of analyses (95% interval {iv(prim.loc['dir'])})")
    add(f"Significance verdicts differed in {f(prim.est['sigx'])}% ({iv(prim.loc['sigx'])}); of {anysig:,} analyses significant on at least one measure, "
        f"{int(prim.num['sigx'])} ({f(prim.num['sigx'] / anysig)}%) were significant on only one.")
    add(f"Importance verdicts differed in {f(prim.est['thr'])}% ({iv(prim.loc['thr'])})")
    fac = mset["matched_factor"]
    rrm, rdm, mnull, rr1, rd1 = m.loc[f"RR_{fac}"], m.loc[f"RD_{fac}"], m.loc["null"], m.loc["RR_1.0"], m.loc["RD_1.0"]
    add(f"In post hoc simulations matched for how often results were significant, verdicts differed in {f(rrm.sigx)}% with one true risk ratio and {f(rdm.sigx)}% with one true risk difference.")
    pp = js("posthoc_panel.json")
    rar, gp, mr, low = pp["rarity"], pp["i2_gap"], pp["mh_random"], pp["lowest_spread"]
    pc = lambda r: f(r["est"])
    ci_ = lambda r: f"{f(r['lo'])} to {f(r['hi'])}"
    # exact copies (post hoc, 17 Dec 2026)
    x = js("exact_copies.json")
    o1, sm = x["one_copy"], x["sim_one_copy"]
    meth = x["methods"]
    other = [meth[k_]["sig"]["est"] for k_ in ("mh_random", "iv_fixed", "dl", "reml", "knha")]
    rr7, rd7 = sm["scenarios"]["RR_0.7"], sm["scenarios"]["RD_0.7"]
    assert sm["best_factor"] == "0.7" and x["all"]["sigx"]["num"] == prim.num["sigx"] and x["analyses_all"] == n
    assert abs(x["sim_all"]["scenarios"]["RR_0.7"]["sigx"]["est"] - m.sigx["RR_0.7"]) < 1e-9
    assert abs(1 / o1["sigx"]["est"] - 10) < 0.5
    assert rr7["observed_minus_simulated"]["hi"] < 0 and rd7["observed_minus_simulated"]["hi"] < 0
    pts2 = lambda r: f"{100 * r['est']:.1f}"
    add(f"Without exact copies of analyses (post hoc), verdicts differed in {f(o1['sigx']['est'])}%.")
    add(f"Of the {n:,} analyses, {x['analyses_removed']} (from {x['reviews_with_copies']} reviews) were exact copies of an earlier analysis in the same review. With one of each, {x['analyses_one_copy']:,} analyses remained.")
    add(f"differed in direction in {f(o1['dir']['est'])}% (95% interval {f(o1['dir']['lo'])} to {f(o1['dir']['hi'])}), in significance in {f(o1['sigx']['est'])}% ({f(o1['sigx']['lo'])} to {f(o1['sigx']['hi'])}; {o1['sigx']['num']:.0f} analyses, about one in ten) and in importance in {f(o1['thr']['est'])}% ({f(o1['thr']['lo'])} to {f(o1['thr']['hi'])})")
    add(f"With Mantel-Haenszel fixed-effect pooling significance differed in {f(meth['mh_fixed']['sig']['est'])}%, and with the other five pooling methods in {f(min(other))}% to {f(max(other))}%.")
    add(f"Disagreement was {f(x['rarity']['recoded_to_rarer']['est'])}% when the RR always counted the rarer outcome and {f(x['rarity']['recoded_to_commoner']['est'])}% when it always counted the commoner one.")
    add(f"On the same {x['analyses_one_copy']:,} analyses, the simulations at the matching factor of 0.7, which still matched best, gave {f(rr7['sigx']['est'])}% under one common RR and {f(rd7['sigx']['est'])}% under one common RD.")
    add(f"Observed minus simulated was {pts2(rr7['observed_minus_simulated'])} points (95% interval {100 * rr7['observed_minus_simulated']['lo']:.1f} to {100 * rr7['observed_minus_simulated']['hi']:.1f}) and {pts2(rd7['observed_minus_simulated'])} points ({100 * rd7['observed_minus_simulated']['lo']:.1f} to {100 * rd7['observed_minus_simulated']['hi']:.1f}).")
    add(f"which gave significance disagreement of {f(o1['sigx']['est'])}% rather than {f(prim.est['sigx'])}%")
    # internal consistency of the post hoc script with the earlier outputs
    assert pp["check_ivdl_verdicts_differing"] == 0 and pp["check_max_abs_diff_mh_fixed_vs_metafor"] < 1e-9
    assert mr["sig"]["n"] == mh.n and pp["mh_random_corrected"]["sig"]["n"] == n
    tab = {(r["gap"], str(r["disc"])): r["Freq"] for r in mech["sigx_by_I2_gap"]}
    for key_, name in [("lower_by_5_or_more", "RD lower by >5"), ("within_5", "within 5"), ("higher_5_to_25", "RD higher 5-25"), ("higher_over_25", "RD higher >25")]:
        assert gp[key_]["num"] == tab[(name, "TRUE")] and gp[key_]["n"] == tab[(name, "TRUE")] + tab[(name, "FALSE")]
    nc_ = y("RR of non-events vs RD, REML random effects")
    assert rar["event_rarer"]["events"]["num"] + rar["event_commoner"]["events"]["num"] == prim.num["sigx"]
    assert rar["event_rarer"]["non_events"]["num"] + rar["event_commoner"]["non_events"]["num"] == nc_.num
    # abstract
    add(f"Post hoc, disagreement was {pc(rar['recoded_to_rarer'])}% when the risk ratio always counted the rarer outcome and {pc(rar['recoded_to_commoner'])}% when it always counted the commoner one, as arithmetic largely predicts.")
    add(f"With Mantel-Haenszel fixed-effect pooling, where both measures share one numerator, it was {f(mh.est)}% ({iv(mh)}); with Mantel-Haenszel random-effects pooling, {pc(mr['sig'])}%.")
    # review measure
    cnt = {r.get("Var1"): r["Freq"] for r in mech["review_measure_counts"]}
    rate = {r["measure"]: r["rate"] for r in mech["sigx_by_review_measure"]}
    add(f"the RR in {cnt['RR']:,} analyses, the OR in {cnt['OR']} and the RD in {cnt['RD']}; the RR and RD disagreed about significance in {f(rate['RR'])}%, {f(rate['OR'])}% and {f(rate['RD'])}% of these (post hoc)")
    # rarity
    a_, b_ = rar["event_rarer"], rar["event_commoner"]
    add(f"Where it was the rarer outcome ({a_['events']['n']:,} analyses), the RR of events disagreed with the RD in {pc(a_['events'])}% and the RR of non-events in {pc(a_['non_events'])}%. "
        f"Where it was the commoner outcome ({b_['events']['n']} analyses), the figures were {pc(b_['events'])}% and {pc(b_['non_events'])}%.")
    add(f"gave disagreement in {pc(rar['recoded_to_rarer'])}% (95% interval {ci_(rar['recoded_to_rarer'])}); counting the commoner outcome gave {pc(rar['recoded_to_commoner'])}% ({ci_(rar['recoded_to_commoner'])})")
    # stability rule (plan C1-C3): only direction, first analysis per review, leaves the primary interval
    for key_ in ("dir", "sigx", "thr"):
        for value in (first.est[key_], rand["mean"][key_], macro[key_]):
            inside = prim.lo[key_] <= value <= prim.hi[key_]
            assert inside != (key_ == "dir" and value == first.est["dir"])
    add(f"Direction disagreement with the first analysis per review was {f(first.est['dir'])}%, outside {iv(prim.loc['dir'])}")
    # lowest spread
    bc = read("sim_by_ctrl_sd.csv").set_index("cat")
    add(f"in the planned run ({f(bc.observed['<=0.05'])}% against {f(bc.RRconst['<=0.05'])}% and {f(bc.RDconst['<=0.05'])}%)")
    assert bc.observed["<=0.05"] > max(bc.RRconst["<=0.05"], bc.RDconst["<=0.05"])
    pts_ = lambda r: f"{100 * r['est']:.1f} points"
    add(f"the differences were {pts_(low['RR'])} (95% interval {100 * low['RR']['lo']:.1f} to {100 * low['RR']['hi']:.1f}) and {pts_(low['RD'])} ({100 * low['RD']['lo']:.1f} to {100 * low['RD']['hi']:.1f})")
    assert low["RR"]["lo"] < 0 < low["RR"]["hi"] and low["RD"]["lo"] < 0 < low["RD"]["hi"]
    # I-squared gap
    add(f"It was {pc(gp['within_5'])}% (95% interval {ci_(gp['within_5'])}) in the {gp['within_5']['n']:,} analyses with I² values within 5 points of each other, "
        f"{pc(gp['higher_5_to_25'])}% ({ci_(gp['higher_5_to_25'])}) where the I² of the RD was higher by more than 5 and up to 25 points, "
        f"{pc(gp['higher_over_25'])}% ({ci_(gp['higher_over_25'])}) where it was higher by more than 25 points, and {pc(gp['lower_by_5_or_more'])}% ({ci_(gp['lower_by_5_or_more'])}) where it was lower by 5 points or more")
    add(f"disagreement ranged from {pc(gp['within_5'])}% where their I² values were close to {pc(gp['higher_over_25'])}% where the RD was far more heterogeneous")
    lr = pp["control_risk_at_most_0.10"]
    assert lr["events"]["n"] == lr["non_events"]["n"] == int((P.ctrl_mean <= 0.10).sum())
    add(f"In the {lr['events']['n']:,} analyses with pooled control-group risk of 0.10 or less, the RR of non-events disagreed with the RD about significance in {f(lr['non_events']['est'])}% "
        f"(median difference in absolute z {lr['non_events']['median_abs_z_difference']:.2f}), against {f(lr['events']['est'])}% ({lr['events']['median_abs_z_difference']:.2f}) for the RR of events (post hoc).")
    five = [dl.est, fe.est, hk.est, prim.est["sigx"], mr["sig"]["est"]]
    add(f"Five gave significance disagreement of {f(min(five))}% to {f(max(five))}%; only Mantel-Haenszel fixed effect differed.")
    add(f"Five of six pooling methods gave disagreement of {f(min(five))}% to {f(max(five))}%")
    add(f"usually agreed with the RD about significance (disagreement {pc(rar['recoded_to_commoner'])}%), whereas the RR of the rarer outcome often did not ({pc(rar['recoded_to_rarer'])}%)")
    # Mantel-Haenszel random effects
    add(f"significance differed in {int(mr['sig']['num'])} of {int(mr['sig']['n']):,} analyses ({pc(mr['sig'])}%) and direction in {pc(mr['dir'])}%")
    add(f"which then exists for all {n:,} analyses, significance differed in {pc(pp['mh_random_corrected']['sig'])}%")
    add(f"| Mantel-Haenszel, DerSimonian-Laird random effects (post hoc) | {int(mr['sig']['n']):,} | {pc(mr['dir'])} | {pc(mr['sig'])} ({ci_(mr['sig'])}) |")
    add(f"but not with Mantel-Haenszel random effects ({pc(mr['sig'])}%)")
    add(f"in our implementation the two measures then disagreed in {pc(mr['sig'])}%")
    add("in 2,877 re-pooled Cochrane analyses")
    # introduction and methods
    add(f"{int(elig.binary_analyses):,} analyses were binary")
    add(f"It found the same {py['n_eligible_python']:,} analyses")
    assert max(py["re_RR_max_abs_diff_est"], py["re_RD_max_abs_diff_est"]) < 1e-7 and py["n_k_mismatch"] == 0
    assert not any(py[key] for key in ("re_RR_verdict_mismatch", "re_RD_verdict_mismatch", "mh_RR_verdict_mismatch", "mh_RD_verdict_mismatch"))
    add(f"in {py['stored_rr_rows_reproduced']:,} of {py['stored_rr_rows_checked']:,} study rows")
    # results: analyses
    add(f"Of {int(elig.binary_analyses):,} binary analyses, {int(elig.k_p1_ge3):,} had at least three informative studies and {n:,} of these")
    add(f"They came from {int(elig.reviews_cd)} reviews. The median number of studies was {k.median():.0f} (interquartile range {k.quantile(.25):.0f} to {k.quantile(.75):.0f}), "
        f"{int(elig.analyses_with_zero_cell):,} analyses had at least one zero cell, and the median control-group risk was {f(ctrl.median_ctrl_mean)}%.")
    # results: main
    add(f"opposite signs in {int(prim.num['dir'])} analyses ({f(prim.est['dir'])}%)")
    add(f"Significance verdicts differed in {int(prim.num['sigx'])} analyses ({f(prim.est['sigx'])}%): the RR alone was significant in {int(prim.num['sig1only'])} and the RD alone in {int(prim.num['sig2only'])}.")
    add(f"included no difference in {f(q7.share_rd_ci_includes_null)}%")
    add(f"the RR interval included no difference in {f(q7.share_rr_ci_includes_null_among_rd_sig)}%")
    for label, key in [("Opposite direction", "dir"), ("One significant, one not", "sigx"), ("Different importance verdict", "thr")]:
        add(f"| {label} | {f(prim.est[key])} ({iv(prim.loc[key])}) | {int(prim.num[key])} | {f(first.est[key])} | "
            f"{f(rand['mean'][key])} ({f(rand['min'][key])} to {f(rand['max'][key])}) | {f(macro[key])} |")
    add(f"All {n:,} analyses")
    add(f"First analysis per review (n = {int(first.den['dir'])})")
    assert first.num["opp"] == 0 and rand["max"]["opp"] == 0 and macro["opp"] == 0
    add(f"(RR {f(prim.est['rrimp'])}%, RD {f(prim.est['rdimp'])}%)")
    # planned simulation
    a, b = excess["RRconst"], excess["RDconst"]
    add(f"verdicts differed in {f(sim.sigx['RRconst'])}% of replicates under one common RR, {f(sim.sigx['RDconst'])}% under one common RD and {f(sim.sigx['null'])}% with no effect (Monte Carlo standard error at most {100 * sim.mcse.max():.2f} points)")
    add(f"the observed rate was {f(-a['est'])} points lower than under a common RR (95% interval {f(-a['lo'])} lower to {f(a['hi'])} higher) and "
        f"{f(-b['est'])} points lower than under a common RD ({f(-b['lo'])} lower to {f(b['hi'])} higher)")
    add(f"(RR {f(sim.sigRR['RRconst'])}% under a common RR) than observed ones ({f(sim.sigRR['observed'])}%), and {int(sim.n['RRconst']):,} analyses could be simulated under a common RR against {int(sim.n['RDconst']):,} under a common RD")
    # post hoc matched simulation
    assert (m.n == n).all() and mset["reps"] == 40 and mset["r_version"] == "4.6.0" and fac == "0.7"
    add(f"verdicts differed in {f(rr1.sigx)}% under one common RR and {f(rd1.sigx)}% under one common RD")
    add(f"multiplied by {fac}, so that the frequency of significance approximately matched, the figures were {f(rrm.sigx)}% and {f(rdm.sigx)}%, and {f(mnull.sigx)}% with no effect (Monte Carlo standard error at most {100 * mset['max_mcse']:.2f} points)")
    pts = lambda r: f"{100 * r['diff']:.1f} points (95% interval {100 * r.diff_lo:.1f} to {100 * r.diff_hi:.1f})"
    add(f"Observed minus simulated was {pts(rrm)} and {100 * rdm['diff']:.1f} points ({100 * rdm.diff_lo:.1f} to {100 * rdm.diff_hi:.1f})")
    add(f"the share significant on only one was {f(m.one_of_any['observed'])}% observed and {f(rrm.one_of_any)}% and {f(rdm.one_of_any)}% in the two matched simulations")
    # "not above either constant-effect simulation on average": every factor, both truths
    assert all(m["diff"][f"{t}_{x}"] < 0 for t in ("RR", "RD") for x in ("1.0", "0.8", "0.7", "0.6"))
    add(f"observed rates were {f(S('ctrl_sd_cat', '<=0.05', 'sigx'))}%, {f(S('ctrl_sd_cat', '0.05-0.10', 'sigx'))}% and {f(S('ctrl_sd_cat', '>0.10', 'sigx'))}% in the three groups")
    add(f"in the matched run ({f(mcat.observed['<=0.05'])}% against {f(mcat.RRconst['<=0.05'])}% and {f(mcat.RDconst['<=0.05'])}%)")
    assert mcat.observed["<=0.05"] > max(mcat.RRconst["<=0.05"], mcat.RDconst["<=0.05"])
    assert all(mcat.observed[c_] < min(mcat.RRconst[c_], mcat.RDconst[c_]) for c_ in ("0.05-0.10", ">0.10"))
    add(f"by spread of control-group risk, all {n:,} analyses.")
    # planned results after Table 1
    assert abs(kap.agreement - (1 - prim.est["sigx"])) < 1e-9
    nc = y("RR of non-events vs RD, REML random effects")
    add(f"agreed on significance in {f(kap.agreement)}% of analyses (kappa {kap.kappa:.2f}). The median ratio of the absolute z statistics (RD to RR) was {q7.median_abs_zRD_over_zRR:.2f}.")
    add(f"differed from that of the RD in {int(nc.num)} analyses ({f(nc.est)}%, 95% interval {iv(nc)}), a planned negative control. The RR and OR differed in {f(y('RR vs OR, REML random effects').est)}%")
    add(f"RD I² more than 5 points higher in {f(het.share_RD_gt_RR_by5)}% of analyses and lower in {f(het.share_RR_gt_RD_by5)}%")
    add(f"zero in {f(het.share_tau2_0_RR)}% of analyses for the RR and {f(het.share_tau2_0_RD)}% for the RD")
    add(f"from {int(elig.binary_analyses):,} binary analyses to {n:,} analysed")
    add(f"(RR I² 25% or less, {f(S('I2_cat', '<=25', 'sigx'))}%; above 25% to 75%, {f(S('I2_cat', '25-75', 'sigx'))}%; above 75%, {f(S('I2_cat', '>75', 'sigx'))}%)")
    add(f"(median I² {het.median_I2_RD:.1f}% against {het.median_I2_RR:.1f}%")
    add(f"For all {n:,} analyses we drew {mset['reps']} replicates")
    f2, f3, f4 = [x for x in mset["mean_significance_gap"] if x != "1.0"]
    add(f"multiplied by 1, {f2}, {f3} or {f4}")
    add(f"This was {mset['matched_factor']}, chosen after seeing the results.")
    # pooling
    add(f"differed in {int(mh.num)} of {int(mh.n):,} analyses ({f(mh.est)}%); the other {post['n_mh_missing_RR']} had no Mantel-Haenszel fixed-effect RR")
    assert direc.est["Mantel-Haenszel fixed effect"] == 0
    add(f"disagreement was {f(fe.est)}% for significance and {f(direc.est['inverse-variance fixed effect'])}% for direction")
    add(f"| Mantel-Haenszel, fixed effect | {int(mh.n):,} | 0.0 | {f(mh.est)} ({iv(mh)}) |")
    add(f"| Inverse variance, fixed effect (post hoc) | {int(fe.n):,} | {f(direc.est['inverse-variance fixed effect'])} | {f(fe.est)} ({iv(fe)}) |")
    add(f"| Inverse variance, DerSimonian-Laird | {int(dl.n):,} | {f(direc.est['DerSimonian-Laird'])} | {f(dl.est)} ({iv(dl)}) |")
    add(f"| Inverse variance, REML (primary) | {n:,} | {f(prim.est['dir'])} | {f(prim.est['sigx'])} ({iv(prim.loc['sigx'])}) |")
    hkdir = sens[(sens.analysis == "HKSJ (knha, no floor)") & (sens.measure == "dir")].est.iloc[0]
    add(f"| Inverse variance, REML with Hartung-Knapp | {int(hk.n):,} | {f(hkdir)} | {f(hk.est)} ({iv(hk)}) |")
    # other choices
    add(f"from the RR to the OR changed the significance verdict in {f(y('RR vs OR, REML random effects').est)}%")
    add(f"changed the RR verdict in {f(y('RR: REML vs DerSimonian-Laird').est)}%")
    add(f"to the RR ({f(y('RR: REML without vs with Hartung-Knapp').est)}%), from moving the RR from REML to Mantel-Haenszel fixed-effect pooling "
        f"({f(y('RR: REML random effects vs Mantel-Haenszel fixed effect').est)}%; {f(y('RD: REML random effects vs Mantel-Haenszel fixed effect').est)}% for the RD)")
    add(f"non-events instead of events in the RR ({f(y('RR of events vs RR of non-events, REML').est)}%)")
    add(f"dot plot of twelve comparisons ranging from {f(yard.est.min())}% to {f(yard.est.max())}%")
    assert len(yard) == 12
    iv_rows = sens[~sens.analysis.isin(["M-H fixed effect", "RD>=0.01, RR 0.9/1.11", "RD>=0.05, RR 0.8/1.25"])]
    sx, dr = iv_rows[iv_rows.measure == "sigx"].est, iv_rows[iv_rows.measure == "dir"].est
    add(f"significance disagreement stayed between {f(sx.min())}% and {f(sx.max())}% and direction disagreement between {f(dr.min())}% and {f(dr.max())}%")
    add(f"20 or more studies ({f(S('k_cat', '>=20', 'sigx'))}%) or 20 or fewer events ({f(S('events_cat', '<=20', 'sigx'))}%")
    add(f"in {100 * zshare:.0f}% of disagreements")
    add(f"only {n:,} of {int(elig.binary_analyses):,} binary analyses were eligible")
    assert abs(1 / prim.est["sigx"] - 9) < 0.5 and 0.2 < prim.num["sigx"] / anysig < 0.3        # "one in nine", "one in four"
    assert 0.05 <= prim.est["sigx"] <= 0.15                                                       # planned label "modest"
    s_all = sens[(sens.analysis == "S-all (no subgroup rule)") & (sens.measure == "sigx")].est.iloc[0]
    assert abs(s_all - prim.est["sigx"]) < 0.02                                                   # "changed little"
    return c


# numbers that are design constants, settings, dates, bibliography of the text, or plain words
ALLOWED = set("""0 1 2 3 4 5 8 10 12 13 14 15 16 17 18 20 25 27 35 50 75 95 100 500 1,500 2,000 200 595 1.25 0.80 0.02 0.05 0.10 0.5 0.99 0.001 0.999
                 1e-10 1e-7 9 2026 64,929 125 235 2,071 9.6 5.0.1 4.6.0 1%
                 40 0.6 1,500 20261209 20261212""".split())
ALLOWED.add("2024")        # year REML became available in Review Manager (reference 20)
ALLOWED.update({"2.0.0", "591"})   # data package version; distinct review numbers among its 595 files


def main():
    text = (ROOT / "manuscript.md").read_text(encoding="utf-8")
    body = text.split("\n## References", 1)[0]
    checks = build_checks()
    failed = [c for c in checks if c not in body]
    rest = body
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
