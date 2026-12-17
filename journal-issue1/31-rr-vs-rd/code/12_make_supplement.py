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


def main():
    cmp_ = json.loads((RES / "compare_runs.json").read_text(encoding="utf-8"))
    py = json.loads((RES / "independent_python.json").read_text(encoding="utf-8"))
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
                  ["Heterogeneity by measure; RD against RR z statistics", "Planned", "Reported as planned, in the article."],
                  ["Human check of 40 analyses", "Planned, not awaited", "Not done. The rule for judging agreement was written on 17 December 2026, before any completed sheet was returned (code/HUMAN_CHECK.md)."],
                  ["Added after results (post hoc)", "-", "Inverse-variance fixed-effect pooling; comparisons between analytic choices other than the two planned negative controls (Table S5); paired observed minus simulated difference; signal-matched simulation; direction disagreement by significance; margin from the significance limit; after review of a draft, Mantel-Haenszel random effects, rarer against commoner outcome, difference in I-squared, and the lowest-spread difference (Table S8); after a further review, one copy of each set of exact copies (Table S9)."],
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
              ]),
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

    flags = pd.read_csv(ROOT / "inputs" / "true_analyses_fault_flags.csv")
    b = flags[flags.fixed_type == "binary"]
    parts += ["## The two data-reading faults",
              "An analysis is one combination of review file, comparison and analysis number. An earlier version of our data reader had two faults. "
              "First, it judged the type of data from which columns held any value, not from what they contained; unused columns often hold zero, so a continuous analysis could be read as binary data with no events. "
              "Second, it grouped rows by analysis number alone; numbering restarts in each comparison, so analyses from different comparisons were pooled. "
              f"The corrected reader, whose classification table is not released, finds {len(flags):,} analyses, of which {len(b):,} are binary. "
              f"Of these binary analyses, {int(b.merged_in_old.sum()):,} had been merged with another by the earlier reader and {int(b.type_misread_in_old.sum()):,} had been read as another data type."]

    # items of Table 1 of Murad and Wang, one by one
    items = [("Title", "Title", "Title"), ("Abstract", "Structured summary", "Abstract; no separate data-sources heading (in Methods)"),
             ("Introduction", "Rationale", "Introduction"), ("Introduction", "Objectives and hypothesis", "Introduction, last paragraph (questions; the plan states one expectation, Results)"),
             ("Methods", "Protocol", "Methods, Design; code/PLAN_public.txt; not registered"), ("Methods", "Eligibility criteria with rationale", "Methods, Data"),
             ("Methods", "Information sources and search date", "Methods, Data (fixed collection; dates of retrieval [OWNER TO CONFIRM]); Literature search"),
             ("Methods", "Full electronic search strategy", "No search was used to select data. Literature queries: code/00_novelty_queries.py"),
             ("Methods", "Study selection process", "Methods, Data; by program, no human reviewers"), ("Methods", "Data collection process", "Methods, Data and Verification"),
             ("Methods", "Data items, assumptions, imputations", "Methods, Data and Pooling (zero-cell correction)"),
             ("Methods", "Risk of bias in individual studies", "Not assessed; not used in the analysis"), ("Methods", "Summary measures", "Methods, Pooling and Outcomes"),
             ("Methods", "Synthesis, simulation, additional analyses", "Methods, Pooling, Simulation benchmark, Post hoc analyses"),
             ("Results", "Study selection with flow diagram and agreement", "Figure 1; no human agreement statistic (program comparison in Table S6)"),
             ("Results", "Study characteristics with citations", "Partly: summary in Results; reviews not listed or cited one by one (per-analysis files are not released)"),
             ("Results", "Risk of bias within studies", "Not assessed"), ("Results", "Results of individual studies", "Not reported one by one; per-analysis files and study counts are not released"),
             ("Results", "Synthesis with precision", "Results; Tables 1 and 2; fit of the simulation in Table S4b"), ("Results", "Additional analyses", "Tables S2, S3, S5, S8 and S9"),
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
