"""Write supplement.md from the saved results. Usage: python 12_make_supplement.py"""
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT, RES = HERE.parent, HERE.parent / "results"


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def pct(x):
    return f"{100 * x:.1f}"


def ci(r):
    return f"{100 * r.est:.1f} ({100 * r.lo:.1f} to {100 * r.hi:.1f})"


def csv(name):
    return pd.read_csv(RES / name)


def detail(parts, x, post, pp):
    """Positive control and the results moved out of the article."""
    mech = json.loads((RES / "mechanism.json").read_text(encoding="utf-8"))
    pl = json.loads((RES / "sim_planted.json").read_text(encoding="utf-8"))
    sim = pd.read_csv(RES / "sim_summary.csv", keep_default_na=False, na_values=[""]).set_index("scenario")
    matched = pd.read_csv(RES / "sim_matched_summary.csv", keep_default_na=False, na_values=["", "NA"]).set_index("scenario")
    mcat = pd.read_csv(RES / "sim_matched_by_ctrl_sd.csv").set_index("cat")
    bc = pd.read_csv(RES / "sim_by_ctrl_sd.csv").set_index("cat")
    yard = csv("posthoc_yardsticks.csv").set_index("comparison")
    strata = csv("sum_strata.csv")
    het = csv("sum_heterogeneity.csv").iloc[0]
    y = lambda name: pct(yard.est[name])
    S = lambda var, level: pct(strata[(strata.stratum == var) & (strata.level.astype(str).str.upper() == level.upper()) & (strata.outcome == "sigx")].est.iloc[0])
    pts = lambda r: f"{100 * r['est']:.1f} points (95% interval {100 * r['lo']:.1f} to {100 * r['hi']:.1f})"
    names = {"RR": "Common RR, variation in log RR", "RD": "Common RD, variation in RD"}
    rows = [[names[r["truth"]], r["spread"], f"{r['n']:,}", pct(r["sigRR"]), pct(r["sigRD"]), pct(r["sigx"]), pct(r["one_of_any"]),
             "-" if r["spread"] == 0 else f"{100 * r['rise']:.1f} ({100 * r['rise_lo']:.1f} to {100 * r['rise_hi']:.1f})"] for r in pl["scenarios"]]
    parts += ["## Table S10. Planted between-study variation: positive control for the simulations (post hoc)",
              table(["Truth and planted variation", "SD of study effects", "Analyses", "RR significant, %", "RD significant, %", "One significant, one not, %",
                     "Share of those significant on either that are significant on one only, %", "Rise over no variation, points (95% interval)"], rows),
              f"Effects were the pooled estimates multiplied by 0.7, as in the matched run, plus a normally distributed study effect drawn afresh in each of {pl['reps']} replicates per analysis. "
              "Intervals resample reviews. Reading rule, written before the run: the benchmark responds to a planted variation if disagreement exceeds the value without variation by more than "
              f"{pl['rule_points']} points. No planted variation met it. The share of significant results that were significant on one measure only did rise, but planted variation also lowered the frequency of significance, so that share is not a like-for-like comparison. "
              f"The observed rate was {pct(pl['observed'])}%."]

    e = post["observed_minus_simulated"]
    a, b = e["RRconst"], e["RDconst"]
    parts += ["## Planned simulation and its weaknesses",
              f"In the planned run (Table S4a), verdicts differed in {pct(sim.sigx['RRconst'])}% of replicates under one common RR, {pct(sim.sigx['RDconst'])}% under one common RD and {pct(sim.sigx['null'])}% with no effect. "
              f"On the same analyses, observed minus simulated was {pts(a)} for the common RR and {pts(b)} for the common RD. "
              f"Two weaknesses were seen only after the results. Under a common RR, a study with no observed control events was given a treatment risk of zero, so it could never contribute. "
              f"And simulated results were more often significant (RR {pct(sim.sigRR['RRconst'])}% under a common RR) than observed ones ({pct(sim.sigRR['observed'])}%)."]

    low = pp["lowest_spread"]
    parts += ["## Spread of control-group risk",
              f"The plan expected disagreement to rise with the spread of control-group risk. It did not: observed rates were {S('ctrl_sd_cat', '<=0.05')}%, {S('ctrl_sd_cat', '0.05-0.10')}% and {S('ctrl_sd_cat', '>0.10')}% in the three groups. "
              "By the plan's reading rule, an observed rate above both constant-effect simulations counts as evidence of divergence driven by heterogeneity or baseline risk. "
              f"This happened in the group with the least spread, in the planned run ({pct(bc.observed['<=0.05'])}% against {pct(bc.RRconst['<=0.05'])}% and {pct(bc.RDconst['<=0.05'])}%) and in the matched run "
              f"({pct(mcat.observed['<=0.05'])}% against {pct(mcat.RRconst['<=0.05'])}% and {pct(mcat.RDconst['<=0.05'])}%). In the matched run the differences were {pts(low['RR'])} and {pts(low['RD'])}; "
              "both intervals include zero, so we do not regard this as clear evidence. Because the simulated rate barely responds to planted variation (Table S10), the reading rule carries little weight."]
    assert low["RR"]["lo"] < 0 < low["RR"]["hi"] and low["RD"]["lo"] < 0 < low["RD"]["hi"]

    gp = pp["i2_gap"]
    ci_ = lambda r: f"{100 * r['est']:.1f}%"
    parts += ["## Heterogeneity",
              f"The RD was more heterogeneous than the RR (median I\u00b2 {het.median_I2_RD:.1f}% against {het.median_I2_RR:.1f}%; RD I\u00b2 more than 5 points higher in {pct(het.share_RD_gt_RR_by5)}% of analyses and lower in {pct(het.share_RR_gt_RD_by5)}%). "
              f"Estimated between-study variance was zero in {pct(het.share_tau2_0_RR)}% of analyses for the RR and {pct(het.share_tau2_0_RD)}% for the RD. "
              f"Disagreement did not rise with the I\u00b2 of the RR (25% or less, {S('I2_cat', '<=25')}%; above 25% to 75%, {S('I2_cat', '25-75')}%; above 75%, {S('I2_cat', '>75')}%). "
              f"It did differ by the gap between the two I\u00b2 values (post hoc, Table S8): {ci_(gp['within_5'])} where they were within 5 points and {ci_(gp['higher_over_25'])} where that of the RD was higher by more than 25. "
              "This is an association; the simulations did not save I\u00b2, so we do not know how much of it chance alone would produce."]

    lr = pp["control_risk_at_most_0.10"]
    parts += ["## Why the RR of the commoner outcome agrees with the RD",
              "When events are rare, the log RR of the non-event, log((1 - p1)/(1 - p0)), is approximately -RD/(1 - p0), where p1 and p0 are the risks with treatment and control: it is close to a rescaled RD. "
              f"In the {lr['events']['n']:,} analyses with pooled control-group risk of 0.10 or less, the RR of non-events disagreed with the RD about significance in {pct(lr['non_events']['est'])}% "
              f"(median difference in absolute z {lr['non_events']['median_abs_z_difference']:.2f}), against {pct(lr['events']['est'])}% ({lr['events']['median_abs_z_difference']:.2f}) for the RR of events (post hoc)."]

    q7 = csv("sum_q7.csv").iloc[0]
    kap = csv("sum_kappa.csv").iloc[0]
    prim = csv("sum_primary.csv").set_index("measure")
    parts += ["## Other planned results",
              f"The two measures agreed on significance in {pct(kap.agreement)}% of analyses (kappa {kap.kappa:.2f}). The median ratio of the absolute z statistics (RD to RR) was {q7.median_abs_zRD_over_zRR:.2f}. "
              f"Among analyses with a significant RR, the RD interval included no difference in {pct(q7.share_rd_ci_includes_null)}%; among those with a significant RD, the RR interval included no difference in {pct(q7.share_rr_ci_includes_null_among_rd_sig)}%. "
              f"The importance rule labelled similar shares of analyses important on each scale (RR {pct(prim.est['rrimp'])}%, RD {pct(prim.est['rdimp'])}%) but not the same ones, largely by definition, since the RD equals the relative change multiplied by the baseline risk. "
              f"As planned negative controls, the RR of non-events differed from the RD in significance in {y('RR of non-events vs RD, REML random effects')}%, and the RR from the OR in {y('RR vs OR, REML random effects')}%."]

    cnt = {r.get("Var1"): r["Freq"] for r in mech["review_measure_counts"]}
    rate = {r["measure"]: r["rate"] for r in mech["sigx_by_review_measure"]}
    parts += ["## Other analytic choices",
              f"The stored effect measure of the review was the RR in {cnt['RR']:,} analyses, the OR in {cnt['OR']} and the RD in {cnt['RD']}; the RR and RD disagreed about significance in {pct(rate['RR'])}%, {pct(rate['OR'])}% and {pct(rate['RD'])}% of these (post hoc). "
              f"On the same analyses (Figure S1; the comparisons here other than RR against OR are post hoc), switching from the RR to the OR changed the significance verdict in {y('RR vs OR, REML random effects')}%, "
              f"and switching from REML to DerSimonian-Laird changed the RR verdict in {y('RR: REML vs DerSimonian-Laird')}%. Larger changes came from applying the Hartung-Knapp adjustment to the RR ({y('RR: REML without vs with Hartung-Knapp')}%), "
              f"from moving the RR from REML to Mantel-Haenszel fixed-effect pooling ({y('RR: REML random effects vs Mantel-Haenszel fixed effect')}%; {y('RD: REML random effects vs Mantel-Haenszel fixed effect')}% for the RD), "
              f"and from counting non-events instead of events in the RR ({y('RR of events vs RR of non-events, REML')}%).",
              "![Dot plot with 95% intervals of the share of analyses with differing significance verdicts for thirteen comparisons of analytic choices. RR against RD (orange) ranges from 0.5% under Mantel-Haenszel fixed effect to 13.3% under REML with Hartung-Knapp, with 10.9% for the primary analysis; other choices (blue) range from 2.4% to 17.1%.](figures/fig4_comparisons.png)",
              "**Figure S1.** Share of analyses in which the significance verdict differs between two analytic choices. Orange: RR against RD. Blue: other choices.",
              "![Two scatter plots of the z statistic of the risk difference against that of the risk ratio, with dashed lines at the 5% significance limits. Panel A, inverse-variance random effects: a broad cloud around the diagonal, with the analyses of differing verdicts (orange) clustered near the dashed lines. Panel B, Mantel-Haenszel fixed effect: points lie almost exactly on the diagonal, with few differing verdicts.](figures/fig3_zscores.png)",
              "**Figure S2.** Verdict on the RR plotted against verdict on the RD for every analysis. z is the estimate divided by its standard error; dashed lines mark the 5% significance limits; values beyond 8 are drawn at the edge.",
              "![Grouped bar chart of the percentage of analyses with differing significance verdicts, observed and simulated (one true risk ratio, one true risk difference, no effect), in three groups by standard deviation of control-group risk: 0.05 or less, above 0.05 to 0.10, above 0.10. Simulated bars for a common effect are within about 4 points of the observed bars; simulated bars with no effect are about 3 to 4%.](figures/fig2_simulation.png)",
              "**Figure S3.** Observed disagreement in significance and disagreement in the signal-matched simulations (post hoc), by spread of control-group risk, all 2,877 analyses."]


def main():
    cmp_ = json.loads((RES / "compare_runs.json").read_text(encoding="utf-8"))
    py = json.loads((RES / "independent_python.json").read_text(encoding="utf-8"))
    imh = json.loads((RES / "independent_mh_random.json").read_text(encoding="utf-8"))
    post = json.loads((RES / "posthoc.json").read_text(encoding="utf-8"))
    parts = ["# Supplement", "Risk ratio or risk difference? A meta-epidemiological study of how often statistical significance depends on the measure in 2,877 re-pooled Cochrane analyses."]

    parts += ["## Table S1. Deviations from the written plan and additions to it",
              table(["Item", "Plan", "What was done"], [
                  ["REML convergence", "metafor REML; check against own REML to 1e-6",
                   f"The check failed at the software's default threshold. All analyses were fitted with a 1e-10 threshold started from a grid search; relative to the default, {cmp_['RD_verdicts_changed']} RD and {cmp_['RR_verdicts_changed']} RR verdicts changed; primary disagreement {cmp_['sigx_old_percent']:.1f}% to {cmp_['sigx_new_percent']:.1f}%."],
                  ["Own-code check", "Random 300 analyses", "Replaced by a second program over every eligible analysis (Table S6)."],
                  ["Simulation clipping", "Treated risk at most 0.99 (common RR); 0.001 to 0.999 (common RD)",
                   "An initial run clipped to 0 and 1 and was incomplete. The reported results use the planned limits."],
                  ["Threshold sensitivity", "RD 0.01 or 0.05; RR 0.90 to 1.11", "Run as two combinations (RD 0.01 with RR 0.90 to 1.11; RD 0.05 with RR 0.80 to 1.25), not all crossings."],
                  ["Simulation benchmark", "1,500 analyses, 100 replicates, pooled estimate as truth",
                   "Run as planned (Table S4a). Post hoc: all 2,877 analyses, 40 replicates, smoothed control risks, effects also multiplied by 0.8, 0.7 and 0.6 (Table S4b). The planned run could not give an event to a study with no control events under a common RR."],
                  ["Negative control: RR of non-events against RD", "Planned", "Reported as planned (Table S5)."],
                  ["Heterogeneity by measure; RD against RR z statistics", "Planned", "Reported as planned, in this supplement."],
                  ["Human check of 40 analyses", "Planned, not awaited", "Not done. The rule for judging agreement was written on 17 December 2026, before any completed sheet existed, and is released with the code."],
                  ["Added after results (post hoc)", "-", "Inverse-variance fixed-effect pooling; comparisons between analytic choices other than the two planned negative controls (Table S5); paired observed minus simulated difference; signal-matched simulation; direction disagreement by significance; margin from the significance limit; after review of a draft, Mantel-Haenszel random effects, rarer against commoner outcome, difference in I-squared, and the lowest-spread difference (Table S8); later, one copy of each set of exact copies (Table S9) and planted between-study variation as a positive control for the simulations (Table S10)."],
                  ["Expectation not met", "Disagreement would rise with spread of control risk and with heterogeneity", "It did not (Table S3)."],
                  ["Expectation not met", "Direction agreement near 100% outside sparse data; otherwise investigate a data fault",
                   "Direction differed in 4.2% of analyses with no zero cell. Investigated: the second program reproduces it, and it is absent under Mantel-Haenszel fixed-effect pooling, so it comes from inverse-variance weighting."],
                  ["Expectation not met", "Large disagreement when all control risks are below 0.02", "8.7% in that group."],
              ])]

    names = {"dir": "Opposite direction", "sigx": "One significant, one not", "thr": "Importance verdicts differ"}
    sens = csv("sum_sensitivity.csv")
    labels = {"primary": "Primary", "HKSJ (knha, no floor)": "Hartung-Knapp, no floor", "DL tau2": "DerSimonian-Laird",
              "M-H fixed effect": "Mantel-Haenszel fixed effect", "S-all (no subgroup rule)": "All analyses, no subgroup or duplicate rule",
              "S-dz (RD keeps double-zero studies)": "RD keeps double-zero studies", "S-nocc (no correction, all 4 cells>0)": "Only studies without zero cells",
              "k>=10": "At least 10 studies", "RD>=0.01, RR 0.9/1.11": "Importance: RD 0.01, RR 0.90 to 1.11",
              "RD>=0.05, RR 0.8/1.25": "Importance: RD 0.05, RR 0.80 to 1.25", "alpha=0.01": "1% significance level",
              "latest version per CD only": "Latest version of each review"}
    rows = []
    for key, label in labels.items():
        s = sens[sens.analysis == key].set_index("measure")
        rows.append([label, int(s.n.iloc[0])] + [ci(s.loc[m]) for m in names])
    parts += ["## Table S2. Planned sensitivity analyses (percentage, 95% interval from 500 review resamples)",
              table(["Analysis", "n"] + list(names.values()), rows),
              "Intervals can differ in the last digit between tables because each script draws its own resamples. This applies to the primary row here (500 resamples), in Table S5 (2,000) and in Tables 1 and 2 of the article (2,000), and to the Mantel-Haenszel fixed-effect row here compared with Table 2 and Table S5."]

    strata = csv("sum_strata.csv")
    snames = {"ctrl_sd_cat": "Spread (SD) of control risk", "ctrl_mean_cat": "Mean control risk", "k_cat": "Number of studies",
              "I2_cat": "I-squared of the RR, %", "rare": "All control risks below 0.02", "sparse": "Any zero cell", "events_cat": "Total events"}
    order = {"ctrl_sd_cat": ["<=0.05", "0.05-0.10", ">0.10"], "ctrl_mean_cat": ["<=0.05", "0.05-0.20", ">0.20"],
             "k_cat": ["3-4", "5-9", "10-19", ">=20"], "I2_cat": ["<=25", "25-75", ">75"], "rare": ["FALSE", "TRUE"],
             "sparse": ["FALSE", "TRUE"], "events_cat": ["<=20", "21-100", "101-500", ">500"]}
    level_names = {"FALSE": "no", "TRUE": "yes"}
    rows = []
    for var, label in snames.items():
        for level in order[var]:
            s = strata[(strata.stratum == var) & (strata.level.astype(str).str.upper() == level.upper())].set_index("outcome")
            rows.append([label, level_names.get(level, level), int(s.n.iloc[0])] + [ci(s.loc[m]) for m in names])
    parts += ["## Table S3. Primary outcomes by subgroup (percentage, 95% interval)",
              table(["Characteristic", "Level", "n"] + list(names.values()), rows),
              "Ranges such as 0.05-0.10 include the upper limit and exclude the lower."]

    sim = pd.read_csv(RES / "sim_summary.csv", keep_default_na=False, na_values=[""])   # "null" is a scenario name
    slabels = {"observed": "Observed", "RRconst": "One common RR", "RDconst": "One common RD", "null": "No effect"}
    parts += ["## Table S4a. Planned simulation benchmark, 1,500 sampled analyses (means over analyses)",
              table(["Data", "Analyses", "Opposite direction, %", "One significant, one not, %", "Importance differs, %", "RR significant, %", "RD significant, %"],
                    [[slabels[r.scenario], r.n, pct(r.dir), pct(r.sigx), pct(r.thr), pct(r.sigRR), pct(r.sigRD)] for r in sim.itertuples()]),
              f"Each analysis had up to 100 replicates (median {post['sim_replicates_median']:.0f}); replicates with fewer than three informative studies were discarded, and analyses with none left were dropped from that scenario."]

    matched = pd.read_csv(RES / "sim_matched_summary.csv", keep_default_na=False, na_values=["", "NA"])
    rows = []
    for r in matched.itertuples():
        if r.scenario in ("observed", "null"):
            truth, factor = slabels[r.scenario], "-"
        else:
            truth, factor = {"RR": "One common RR", "RD": "One common RD"}[r.scenario[:2]], r.scenario[3:]
        diff = "-" if r.scenario == "observed" else f"{100 * r.diff:.1f} ({100 * r.diff_lo:.1f} to {100 * r.diff_hi:.1f})"
        rows.append([truth, factor, r.n, pct(r.sigRR), pct(r.sigRD), pct(r.dir), pct(r.thr), pct(r.sigx), pct(r.one_of_any), diff])
    parts += ["## Table S4b. Post hoc simulation on all 2,877 analyses (means over analyses)",
              table(["Data", "Effect multiplied by", "Analyses", "RR significant, %", "RD significant, %", "Opposite direction, %", "Importance differs, %", "One significant, one not, %",
                     "Share of those significant on either that are significant on one only, %", "Observed minus simulated, points (95% interval)"], rows),
              "40 replicates per analysis. Control-group risk set to (events + 0.5)/(participants + 1). The factor 0.7 matches the observed frequency of significance best."]

    yard = csv("posthoc_yardsticks.csv")
    planned = ["RR vs RD, Mantel-Haenszel fixed effect", "RR vs RD, DerSimonian-Laird random effects", "RR vs RD, REML random effects (primary)",
               "RR vs RD, REML with Hartung-Knapp", "RR vs OR, REML random effects", "RR of non-events vs RD, REML random effects"]
    assert set(planned) <= set(yard.comparison)
    direc = csv("posthoc_direction.csv")
    parts += ["## Table S5. Planned and post hoc comparisons on the same analyses",
              table(["Comparison", "Status", "Analyses", "Verdicts differ, % (95% interval)", "Number"],
                    [[r.comparison, "planned" if r.comparison in planned else "post hoc", r.n, ci(r), r.num] for r in yard.itertuples()]),
              table(["RR against RD, pooling method", "Analyses", "Opposite direction, % (95% interval)"],
                    [[r.method, r.n, ci(r)] for r in direc.itertuples()])]

    parts += ["## Table S6. Second implementation (Python) against the main analysis (R, metafor)",
              table(["Check", "Result"], [
                  ["Eligible analyses, both programs", f"{py['n_eligible_python']:,} and {py['n_eligible_metafor']:,}"],
                  ["Analyses with a different number of studies", py["n_k_mismatch"]],
                  ["Largest difference, random-effects log RR", f"{py['re_RR_max_abs_diff_est']:.1e}"],
                  ["Largest difference, random-effects RD", f"{py['re_RD_max_abs_diff_est']:.1e}"],
                  ["Significance verdicts that differ, random effects (RR, RD)", f"{py['re_RR_verdict_mismatch']}, {py['re_RD_verdict_mismatch']}"],
                  ["Significance verdicts that differ, Mantel-Haenszel fixed effect (RR, RD)", f"{py['mh_RR_verdict_mismatch']}, {py['mh_RD_verdict_mismatch']}"],
                  ["Stored study RRs reproduced from counts", f"{py['stored_rr_rows_reproduced']:,} of {py['stored_rr_rows_checked']:,}"],
                  ["Mantel-Haenszel random effects (post hoc, code/17): analyses compared", f"{imh['n_compared']:,}"],
                  ["Mantel-Haenszel random effects: largest difference in estimate, RR (log), RD", f"{imh['max_abs_diff_est_RR']:.1e}, {imh['max_abs_diff_est_RD']:.1e}"],
                  ["Mantel-Haenszel random effects: significance verdicts that differ (RR, RD)", f"{imh['verdict_mismatch_RR']}, {imh['verdict_mismatch_RD']}"],
                  ["Mantel-Haenszel random effects: analyses with one significant, one not (Python, R)", f"{imh['sigx_python']}, {imh['sigx_R']}"],
                  ["Mantel-Haenszel random effects: analyses with opposite direction (Python, R)", f"{imh['dir_python']}, {imh['dir_R']}"],
              ]),
              "The Mantel-Haenszel random-effects rows compare a second implementation, written in Python by the same AI system from the same published algorithm (Review Manager statistical algorithms, reference 19) and run on the raw files, with the R implementation in code/14_posthoc_panel.R. Agreement shows that the two programs compute the same specification; it does not show that Review Manager gives the same numbers.",
              f"With a 0.5 correction also applied inside the Mantel-Haenszel fixed-effect pooled estimate (which then exists for all {py['mh_python']['n']:,} analyses), disagreement was {pct(py['mh_python']['sigx'])}%."]

    pp = json.loads((RES / "posthoc_panel.json").read_text(encoding="utf-8"))
    j = lambda r: f"{100 * r['est']:.1f} ({100 * r['lo']:.1f} to {100 * r['hi']:.1f})"
    rows = [["Counted event rarer (control risk 0.5 or less): RR of events vs RD", pp["rarity"]["event_rarer"]["events"]["n"], j(pp["rarity"]["event_rarer"]["events"])],
            ["Counted event rarer: RR of non-events vs RD", pp["rarity"]["event_rarer"]["non_events"]["n"], j(pp["rarity"]["event_rarer"]["non_events"])],
            ["Counted event commoner: RR of events vs RD", pp["rarity"]["event_commoner"]["events"]["n"], j(pp["rarity"]["event_commoner"]["events"])],
            ["Counted event commoner: RR of non-events vs RD", pp["rarity"]["event_commoner"]["non_events"]["n"], j(pp["rarity"]["event_commoner"]["non_events"])],
            ["All analyses, RR of the rarer outcome vs RD", pp["rarity"]["recoded_to_rarer"]["n"], j(pp["rarity"]["recoded_to_rarer"])],
            ["All analyses, RR of the commoner outcome vs RD", pp["rarity"]["recoded_to_commoner"]["n"], j(pp["rarity"]["recoded_to_commoner"])]]
    gaps = {"lower_by_5_or_more": "I-squared of RD lower by 5 points or more", "within_5": "within 5 points", "higher_5_to_25": "RD higher by more than 5, up to 25", "higher_over_25": "RD higher by more than 25"}
    rows += [[label, pp["i2_gap"][k]["n"], j(pp["i2_gap"][k])] for k, label in gaps.items()]
    rows += [["Mantel-Haenszel random effects", pp["mh_random"]["sig"]["n"], j(pp["mh_random"]["sig"])],
             ["Mantel-Haenszel random effects, zero cells also corrected in the Mantel-Haenszel estimate", pp["mh_random_corrected"]["sig"]["n"], j(pp["mh_random_corrected"]["sig"])]]
    parts += ["## Table S8. Post hoc analyses added after review of a draft",
              table(["Group or method", "Analyses", "One significant, one not, % (95% interval)"], rows)]

    parts += ["## How analyses were identified",
              "An analysis is one combination of review file, comparison and analysis number; numbering restarts in each comparison, so both are needed. "
              "The data type was judged from the values in an analysis, not from which columns were filled, because unused columns often hold zero. "
              "The reader and the script that builds the analysis table (code/loader_fixed.py and code/00c_build_inputs.py) are released; the table itself is not. "
              "The script first checks every data file against a released manifest (results/data_manifest.csv: file name, review DOI and SHA-256 value). "
              "The data are those of Pairwise70 version 2.0.0, public commit c9115b3acde1a0c4df2834de3b57ce1f74322f85."]

    # items of Table 1 of Murad and Wang, one by one
    items = [("Title", "Title", "Title"), ("Abstract", "Structured summary", "Abstract; no separate data-sources heading (in Methods)"),
             ("Introduction", "Rationale", "Introduction"), ("Introduction", "Objectives and hypothesis", "Introduction, last paragraph (questions; the plan states one expectation, Results)"),
             ("Methods", "Protocol", "Methods, Design and plan; the written plan is released with the code; not registered"), ("Methods", "Eligibility criteria with rationale", "Methods, Data"),
             ("Methods", "Information sources and search date", "Methods, Data (fixed collection; dates of retrieval [OWNER TO CONFIRM]); Literature search"),
             ("Methods", "Full electronic search strategy", "No search was used to select data. The literature queries are released with the code"),
             ("Methods", "Study selection process", "Methods, Data; by program, no human reviewers"), ("Methods", "Data collection process", "Methods, Data; Checks and use of artificial intelligence"),
             ("Methods", "Data items, assumptions, imputations", "Methods, Data; Pooling and outcomes (zero-cell correction)"),
             ("Methods", "Risk of bias in individual studies", "Not assessed; not used in the analysis"), ("Methods", "Summary measures", "Methods, Pooling and outcomes"),
             ("Methods", "Synthesis, simulation, additional analyses", "Methods, Pooling and outcomes; Simulations"),
             ("Results", "Study selection with flow diagram and agreement", "Figure 1; no human agreement statistic (program comparison in Table S6)"),
             ("Results", "Study characteristics with citations", "Partly: summary in Results; reviews not listed or cited one by one (per-analysis files are not released)"),
             ("Results", "Risk of bias within studies", "Not assessed"), ("Results", "Results of individual studies", "Not reported one by one; per-analysis files and study counts are not released"),
             ("Results", "Synthesis with precision", "Results; Tables 1 and 2; fit of the simulation in Table S4b"), ("Results", "Additional analyses", "Tables S2, S3, S5, S8, S9 and S10"),
             ("Discussion", "Summary of evidence and certainty", "Main findings; Relation to earlier work; Limitations"), ("Discussion", "Limitations", "Limitations"),
             ("Discussion", "Conclusions and implications", "Implications; Conclusions"), ("Funding", "Funding and role of funders", "Declarations [OWNER TO CONFIRM]")]
    parts += ["## Table S7. Reporting items for meta-epidemiological research (Murad and Wang, 2017, Table 1; item wording shortened)",
              table(["Section", "Item", "Where reported, or why not"], items),
              "Simulation reporting (aims, data-generating mechanisms, performance measure, methods, Monte Carlo error, software, seeds) is in Methods, Results and Tables S4a and S4b.",
              "Reference: Murad MH, Wang Z. Guidelines for reporting meta-epidemiological methodology research. Evid Based Med. 2017;22(4):139-142. PMID: 28701372. doi: 10.1136/ebmed-2017-110713"]
    parts[-8:] = parts[-4:] + parts[-8:-4]          # Table S7 before Table S8 and the fault description

    x = json.loads((RES / "exact_copies.json").read_text(encoding="utf-8"))
    a, b = x["all"], x["one_copy"]
    num = lambda v: f"{v:,}"
    diff = lambda r: f"{100 * r['est']:.1f} ({100 * r['lo']:.1f} to {100 * r['hi']:.1f})"
    rows = [["Analyses", num(x["analyses_all"]), num(x["analyses_one_copy"])],
            ["Reviews", num(a["reviews"]), num(b["reviews"])],
            ["Opposite direction, %", j(a["dir"]), j(b["dir"])],
            ["One significant, one not, %", j(a["sigx"]), j(b["sigx"])],
            ["Importance verdicts differ, %", j(a["thr"]), j(b["thr"])],
            ["Share of those significant on either that are significant on one only, %", f"{100 * a['one_only_share']:.1f}", f"{100 * b['one_only_share']:.1f}"]]
    for k, label in (("mh_fixed", "Mantel-Haenszel fixed effect"), ("mh_random", "Mantel-Haenszel random effects"), ("iv_fixed", "Inverse-variance fixed effect"),
                     ("dl", "DerSimonian-Laird"), ("knha", "REML with Hartung-Knapp")):
        rows.append([f"One significant, one not, {label}, %", j(x["methods_all"][k]["sig"]), j(x["methods"][k]["sig"])])
    for sc, label in (("null", "No effect"), ("RR_1.0", "One common RR"), ("RD_1.0", "One common RD"), ("RR_0.7", "One common RR, factor 0.7"), ("RD_0.7", "One common RD, factor 0.7")):
        p, q = x["sim_all"]["scenarios"][sc], x["sim_one_copy"]["scenarios"][sc]
        rows.append([f"Simulated, {label}: one significant, one not, %", j(p["sigx"]), j(q["sigx"])])
        rows.append([f"Observed minus simulated, {label}, points", diff(p["observed_minus_simulated"]), diff(q["observed_minus_simulated"])])
    parts[-2:-2] = ["## Table S9. All analyses against one copy of each set of exact copies (post hoc; 95% intervals)",
                    table(["Quantity", "All analyses", "One copy of each"], rows),
                    f"An exact copy has identical two-by-two counts in every informative study as an earlier analysis of the same review (any version). {num(x['analyses_in_a_set_with_copies'])} analyses belonged to a set with at least one copy; {num(x['analyses_removed'])} were removed. Mantel-Haenszel rows use the analyses with a defined estimate. Simulations were not re-run."]

    detail(parts, x, post, pp)


    parts += ["## Table S11. Simulation studies reported by aims, data-generating mechanisms, estimands, methods and performance measures (Morris, White and Crowther, 2019)",
              table(["Element", "Planned run (Table S4a)", "Post hoc runs (Tables S4b and S10)"], [
                  ["Aims", "How often the RR and RD verdicts differ when the true effect is the same in every study, compared with the observed rate", "The same, with effects scaled so that the frequency of significance matched the data; whether the simulations respond to planted between-study variation (positive control)"],
                  ["Data-generating mechanisms", "1,500 sampled analyses; observed study sizes; binomial counts; control-group risks from the data; one common RR or RD equal to the pooled estimate; no effect", "All 2,877 analyses; control-group risks smoothed as (events + 0.5)/(participants + 1); common log RR or RD equal to the pooled estimate multiplied by 1, 0.8, 0.7 or 0.6; no effect; planted normal study effects (SD 0.1, 0.3, 0.5 on the log RR; 0.01, 0.03, 0.05 on the RD)"],
                  ["Estimands", "Proportion of simulated analyses with differing significance verdicts, and with opposite directions", "The same; and observed minus simulated proportion"],
                  ["Methods evaluated", "Inverse-variance REML random effects for both measures (own implementation)", "The same"],
                  ["Performance measures", "Proportion with differing verdicts; Monte Carlo standard error", "The same; rise in disagreement with planted variation against a rule of 1.5 points written before the run"],
                  ["Replicates and seeds", "100 replicates per analysis; seeds set in code/03_sim.R", "40 replicates per analysis; seeds set in code/03c_sim_matched.R and code/16_sim_planted.R"],
                  ["Software", "R 4.6.0", "R 4.6.0"],
                  ["Limits", "Found flawed (more often significant than the observed data; no event could be given to a study with no control events under a common RR)", "Estimated effects are taken as truth; the factor 0.7 was chosen after seeing results; the positive control failed, so the simulations cannot show whether effects varied"],
              ]),
              "Reference: Morris TP, White IR, Crowther MJ. Using simulation studies to evaluate statistical methods. Stat Med. 2019;38(11):2074-2102. PMID: 30652356. doi: 10.1002/sim.8086"]

    parts += ["## Literature search",
              "This was a targeted search, not a systematic review. On 9 December 2026: 30 PubMed queries and 5 queries each of Crossref and OpenAlex "
              "(one Crossref query was refused), plus web searches. On 12 December 2026: further PubMed queries and one Consensus query. "
              "Embase and Google Scholar were not searched. Journal articles cited were retrieved from PubMed (reference 16, a software paper "
              "without a PubMed record, was resolved by its DOI); references 19 and 20 are online Cochrane documents. Some of the earlier studies were read only as abstracts, so a relevant result "
              "inside a full text may have been missed."]
    (ROOT / "supplement.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    print("supplement.md written")


if __name__ == "__main__":
    main()
