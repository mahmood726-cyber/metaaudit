"""verify_numbers: every number in manuscript.md and supplement.md must trace to a saved result file.
(1) EXPLICIT: each expected text is built from a result file and must occur in the stated section of the main text ("M:") or
supplement ("S:"); no claim is skipped.  (2) TABLES: the rows of Tables 3, 4, 5, S1 and S2 are rebuilt from result files; the
"Published" column of Table 6 is checked against results/published_articles.json (from 20_published_articles.py).
(3) COVERAGE: every numeric token in both documents must be a value found in a result file or be listed in ALLOW with a reason.
Run from anywhere: python code/12_verify_numbers.py  (exit 1 on any failure)."""
import json, os, re, sys
from pathlib import Path
import pandas as pd
P = Path(__file__).resolve().parent.parent; R = P / "results"
J = lambda f: json.load(open(R / f, encoding="utf-8"))
M = Path(os.environ.get("VERIFY_MANUSCRIPT", P / "manuscript.md")).read_text(encoding="utf-8")  # override only for the mutation test
S = Path(os.environ.get("VERIFY_SUPPLEMENT", P / "supplement.md")).read_text(encoding="utf-8")
secs = {}
for d, txt in (("M", M), ("S", S)):
    for level in ("##", "###"):
        for s in re.split(rf"^{level} ", txt, flags=re.M)[1:]:
            key = f"{d}:{s.split(chr(10), 1)[0].strip()}"
            secs[key] = secs.get(key, "") + re.split(r"^## ", s, flags=re.M)[0]
body = "\n".join([M.split("## References")[0], S])
fc, vs, rt, mr, me, ic, mech, ze, ex = (J(f) for f in ("fault_counts.json", "validation_summary.json", "reanalysis_tables.json", "mem_recompute.json", "mem_extra.json", "independent_check.json", "mechanism.json", "zero_event_groups.json", "extra_counts.json"))
abT, abG = J("ablation/T/summary.json"), J("ablation/G/summary.json")
sens, r4, t3, pubart = J("sensitivity.json"), J("round4.json"), J("tier3_rerun.json"), J("published_articles.json")
SF, SO = sens["F"]["variants"], sens["O"]["variants"]
c = lambda x: f"{int(x):,}"; p1 = lambda a, b: f"{100 * a / b:.1f}"
pc = lambda h: f"{100 * h['flips'] / h['n']:.1f}"
bad, n_ok = [], 0
def need(section, text, why):
    global n_ok
    if section not in secs: bad.append(f"no section {section} ({why})"); return
    if text in secs[section]: n_ok += 1
    else: bad.append(f"[{section}] '{text}' not found ({why})")
def check(cond, why):
    global n_ok
    if cond: n_ok += 1
    else: bad.append(why)
hn, ho = rt["headline_new"], rt["headline_old"]; od, nd = rt["old_denominator"], rt["new_denominator"]; boot = rt["bootstrap_ci_tier1"]
def hp(h, k="tier1_sig_flip"): return pc(h[k])
def of(h, k="tier1_sig_flip"): return f"{c(h[k]['flips'])}/{c(h[k]['n'])}"
tr = fc["true_analyses"]; pu, fx = mr["published_csv_headline"], mr["fixed_code"]
rows = sum(v["rows_assessable"] for v in vs["fixed_rule_by_type"].values()); matched = sum(v["rows_matched"] for v in vs["fixed_rule_by_type"].values())
R_, N_ = SF["REML_HKSJ_nofloor"], SO["REML_HKSJ_nofloor"]
# ---- abstract
A = "M:Abstract"
need(A, f"We re-read {c(fc['review_files'])} Cochrane review data files", "files")
need(A, f"Of {c(tr)} analyses, {c(fc['true_analyses_misread_type'])} ({p1(fc['true_analyses_misread_type'], tr)}%)", "faults")
need(A, f"{c(fc['true_analyses_in_merged_old_group'])} ({p1(fc['true_analyses_in_merged_old_group'], tr)}%) had been combined", "merged")
need(A, f"reproduced {p1(matched, rows)}% of {c(rows)} stored study results, against {vs['all_under_old_rule']['row_match_pct']:.1f}%", "validation")
need(A, f"in {hp(ho)}% of analyses; after correction this was {hp(hn)}% (95% interval {boot['new'][0]:.1f} to {boot['new'][1]:.1f})", "headline")
need(A, f"it was {pc(N_)}% before and {pc(R_)}% after", "floor")
need(A, f"from {pu['median_decay']:.2f} to {fx['median_decay']:.2f}, the share of effects that shrank from {pu['shrinkage_pct']}% to {fx['shrinkage_pct']}%, and the share that reversed direction from {pu['reversals_pct']}% to {fx['reversals_pct']}%", "second article")
check(len(M.split("## Abstract")[1].split("\n## ")[0].replace("**", "").split()) <= 350, "abstract over 350 words")
# ---- main Methods
need("M:Corpus and faults", f"{c(fc['review_files'])} files with {c(ex['distinct_review_ids'])} distinct Cochrane review identifiers", "ids")
need("M:Corpus and faults", f"there are {c(tr)}", "true analyses");
mc_ = {m["fixed_measure"]: m["n"] for m in vs["measure_counts_fixed"] if m["fixed_type"] == "binary"}; nb_ = vs["fixed_rule_by_type"]["binary"]["analyses"]
check(sum(mc_.values()) == nb_, "binary measure counts do not sum to binary analyses")
need("M:First article", f"the risk ratio in {c(mc_['RR'])} of the {c(nb_)} binary analyses ({p1(mc_['RR'], nb_)}%), the odds ratio in {c(mc_['OR'])} ({p1(mc_['OR'], nb_)}%), the risk difference in {c(mc_['RD'])} and the Peto odds ratio in {c(mc_['PetoOR'])}", "stored scale")
need("M:Abstract", "(6,305 before and 13,249 after)", "abstract denominators"); check(ho["tier1_sig_flip"]["n"] == 6305 and hn["tier1_sig_flip"]["n"] == 13249, "abstract denominators differ from result file")
need("M:Re-analysis of the first article", "0.5 is added to all four cells of a study when at least one cell is zero", "zero-cell rule"); need("M:Corpus and faults", "four reviews appear in two versions", "versions")
check(ex["reviews_with_two_versions"] == 4 and ex["files"] == fc["review_files"], "version counts")
for arm in ("F", "O"):
    for t_, rec in sens[arm]["reproduces_stored_pipeline_output"].items():
        check(max(rec["max_abs_diff_est"], rec["max_abs_diff_lo"], rec["max_abs_diff_hi"]) < 1e-9, f"reproduction {arm} {t_}")
check(SF["REML_HKSJ_floor"]["flips"] == hn["tier1_sig_flip"]["flips"] and SO["REML_HKSJ_floor"]["flips"] == ho["tier1_sig_flip"]["flips"], "re-fit counts differ")
check(SF["REML_HKSJ_floor"]["direction_flips"] == hn["tier2_direction_flip"]["flips"] and SO["REML_HKSJ_floor"]["direction_flips"] == ho["tier2_direction_flip"]["flips"], "direction counts differ")
check(t3["corrected"]["flips"] == hn["tier3_mid_flip"]["flips"] and t3["old"]["flips"] == ho["tier3_mid_flip"]["flips"], "tier 3 differs from stored")
# ---- main Results
T = "M:Analyses touched by the faults"
need(T, f"{c(fc['old_analyses'])} groups from the {c(tr)} corrected", "groups"); need(T, f"{c(fc['old_analyses_merging_ge2_comparisons'])} ({p1(fc['old_analyses_merging_ge2_comparisons'], fc['old_analyses'])}%)", "merging"); need(T, f"{c(fc['old_analyses_mixing_types'])} combined different", "mixing")
tt = fc["true_type_counts"]; need(T, f"{c(tt['binary'])} binary, {c(tt['continuous'])} continuous and {c(tt['giv'])} generic", "types")
need(T, f"called {c((pd.read_csv(R / "old_analyses.csv").old_type == "binary").sum())} of the {c(fc['old_analyses'])} groups binary", "old binary")
need(T, f"| Both faults | {c(fc['true_analyses_both'])} |", "T1"); need(T, f"| Neither fault | {c(fc['true_analyses_neither'])} |", "T1")
need(T, f"| Data type misread only | {c(fc['true_analyses_misread_type'] - fc['true_analyses_both'])} |", "T1"); need(T, f"| Merged with another comparison only | {c(fc['true_analyses_in_merged_old_group'] - fc['true_analyses_both'])} |", "T1")
T = "M:Validation of the corrected rule"
need(T, f"{p1(matched, rows)}% of the {c(rows)} study rows", "validation"); need(T, f"{c(vs['binary_unmatched_rows'])} binary rows ({c(vs['binary_analyses_with_unmatched_row'])} analyses) did not", "unmatched")
T = "M:First article"
need(T, f"{c(od['loaded'])} analyses with at least two usable studies from {boot['reviews_old']} reviews", "old denom")
need(T, f"{c(nd['loaded'])} from {boot['reviews_new']} reviews; {c(nd['skipped'])} of the {c(tr)} ({p1(nd['skipped'], tr)}%) were skipped, {c(nd['skipped_rows_lt2'])} of them", "new denom")
need(T, f"{hp(hn)}% ({c(hn['tier1_sig_flip']['flips'])} of {c(hn['tier1_sig_flip']['n'])}; 95% interval {boot['new'][0]:.1f} to {boot['new'][1]:.1f}), against {hp(ho)}% ({c(ho['tier1_sig_flip']['flips'])} of {c(ho['tier1_sig_flip']['n'])}; {boot['old'][0]:.1f} to {boot['old'][1]:.1f})", "headline")
fd = rt["flip_direction_new"]; need(T, f"{c(fd['lost_significance'])} of {c(fd['flips'])}, {p1(fd['lost_significance'], fd['flips'])}%", "lost")
table3 = [f"| Reviews contributing | {boot['reviews_old']} | {boot['reviews_new']} |", f"| Analyses loaded (two or more studies) | {c(od['loaded'])} | {c(nd['loaded'])} |",
          f"| Significance verdict changed | {hp(ho)}% ({of(ho)}) | {hp(hn)}% ({of(hn)}) |",
          f"| Its 95% interval, resampling reviews | {boot['old'][0]:.1f} to {boot['old'][1]:.1f} | {boot['new'][0]:.1f} to {boot['new'][1]:.1f} |",
          f"| Direction of pooled effect changed | {hp(ho, 'tier2_direction_flip')}% ({of(ho, 'tier2_direction_flip')}) | {hp(hn, 'tier2_direction_flip')}% ({of(hn, 'tier2_direction_flip')}) |",
          f"| Difference above the minimal important difference | {hp(ho, 'tier3_mid_flip')}% ({of(ho, 'tier3_mid_flip')}) | {hp(hn, 'tier3_mid_flip')}% ({of(hn, 'tier3_mid_flip')}) |"]
table3 += [f"| Verdict changed, {lab} | {rt['tier1_by_k_old'][b]['pct']:.1f}% | {rt['tier1_by_k_new'][b]['pct']:.1f}% |" for b, lab in (("k<5", "fewer than 5 studies"), ("5-9", "5 to 9 studies"), ("10-19", "10 to 19 studies"), ("20+", "20 or more studies"))]
for row in table3: need(T, row, "Table 3")
need(T, f"{pc(abT['tier1_sig_flip'])}% ({c(abT['tier1_sig_flip']['flips'])} of {c(abT['tier1_sig_flip']['n'])})", "ablation T"); need(T, f"{pc(abG['tier1_sig_flip'])}% ({c(abG['tier1_sig_flip']['flips'])} of {c(abG['tier1_sig_flip']['n'])})", "ablation G")
need(T, f"REML with a Wald interval changes few verdicts ({pc(SF['REML_Wald'])}%)", "REML Wald"); need(T, f"from {pc(N_)}% to {pc(R_)}%", "unfloored")
need(T, f"gained significance in {N_['gained']} analyses and lost it in {N_['lost']}, and the floor removed nearly all the gains ({SO['REML_HKSJ_floor']['gained']} left)", "old gains")
need(T, f"were {R_['gained']} and {c(R_['lost'])} without the floor and {SF['REML_HKSJ_floor']['gained']} and {c(SF['REML_HKSJ_floor']['lost'])} with it", "new gains")
NAMES = {"REML_HKSJ_floor": "REML, HKSJ, floored (first article)", "REML_HKSJ_nofloor": "REML, HKSJ, not floored", "REML_Wald": "REML, Wald", "DL_HKSJ_floor": "DL variance, HKSJ, floored",
         "DL_HKSJ_nofloor": "DL variance, HKSJ, not floored", "PM_HKSJ_floor": "Paule-Mandel, HKSJ, floored", "PM_HKSJ_nofloor": "Paule-Mandel, HKSJ, not floored", "ML_Wald": "ML, Wald", "SJ_Wald": "Sidik-Jonkman, Wald"}
for v, nm in NAMES.items():
    o, f = SO[v], SF[v]
    row = f"| {nm} | {pc(o)} ({c(o['flips'])}/{c(o['n'])}) | {pc(f)} ({c(f['flips'])}/{c(f['n'])}) | {f['ci'][0]:.1f} to {f['ci'][1]:.1f} | {o['k_ge5']['pct']:.1f} | {f['k_ge5']['pct']:.1f} |"
    need("S:Estimators and intervals", row, f"Table S2 {v}")
    if v in ("REML_HKSJ_floor", "REML_HKSJ_nofloor", "REML_Wald", "DL_HKSJ_floor"): need(T, row, f"Table 4 {v}")
kk = SF["REML_HKSJ_floor"]["by_k"]; ko = SO["REML_HKSJ_floor"]["by_k"]; g5 = SF["REML_HKSJ_floor"]["k_ge5"]; g5o = SO["REML_HKSJ_floor"]["k_ge5"]
need(T, f"{kk['k=2']['pct']:.1f}%, {kk['k=3']['pct']:.1f}% and {kk['k=4']['pct']:.1f}% for 2, 3 and 4 studies (original run {ko['k=2']['pct']:.1f}%, {ko['k=3']['pct']:.1f}% and {ko['k=4']['pct']:.1f}%)", "by k")
need(T, f"{g5['pct']:.1f}% (95% interval {g5['ci'][0]:.1f} to {g5['ci'][1]:.1f}) for 5 or more (original run {g5o['pct']:.1f}%, {g5o['ci'][0]:.1f} to {g5o['ci'][1]:.1f})", "k>=5")
so = rt["single_overall"]; smd = ex["tier1_excluding_smd"]; rr_ = r4["binary_as_logRR"]
a_, b_, r_, u_ = rr_["all_binary_logRR_floored"], rr_["same_analyses_logOR_floored"], rr_["stored_RR_only_logRR_floored"], rr_["all_binary_logRR_unfloored"]
n_smd = int(pd.read_csv(R / "validation_by_analysis.csv").query("fixed_type == 'continuous' and fixed_measure == 'SMD'").shape[0])
need(T, f"In the {c(so['n_loaded'])} analyses with a single overall estimate the verdict changed in {so['tier1']['pct']:.1f}%", "single")
need(T, f"{c(n_smd)} continuous analyses", "smd n"); need(T, f"it changed in {smd['pct']:.1f}%", "smd")
need(T, f"gave {a_['pct']:.1f}% against {b_['pct']:.1f}%", "logRR")
T = "M:Second article"
rv = mr["reproduction"]; ex_ = mr["exposure_decay_trajectories"]; mp, mc = me["published"], me["corrected"]
need(T, f"({c(rv['published_velocity_rows'])} velocity and {c(rv['published_decay_rows'])} decay trajectories)", "repro")
need(T, f"{c(ex_['merge_ge2_comparisons'])} ({p1(ex_['merge_ge2_comparisons'], ex_['n'])}%) merged", "exposure"); need(T, f"{c(ex_['any_nonbinary_constituent'])} ({p1(ex_['any_nonbinary_constituent'], ex_['n'])}%) contained", "exposure"); need(T, f"{c(ex_['all_constituents_binary_and_single'])} ({p1(ex_['all_constituents_binary_and_single'], ex_['n'])}%) were free", "exposure")
need(T, f"{fx['median_decay']:.2f} (95% interval {mc['median_ci'][0]:.2f} to {mc['median_ci'][1]:.2f}) against {pu['median_decay']:.2f} ({mp['median_ci'][0]:.2f} to {mp['median_ci'][1]:.2f}), shrinkage {fx['shrinkage_pct']}% against {pu['shrinkage_pct']}%, and sign reversals {fx['reversals_pct']}% against {pu['reversals_pct']}%", "headline 2")
for row in (f"| Velocity trajectories | {c(pu['velocity_trajectories'])} (article: 501 reviews in title and abstract, {pu['velocity_reviews']} in its text) | {c(fx['velocity_trajectories'])} ({fx['velocity_reviews']} reviews) |",
            f"| Median studies per year | {pu['median_velocity']:.2f} | {fx['median_velocity']:.2f} |", f"| Median span, years | {pu['median_span_years']:.0f} | {fx['median_span_years']:.0f} |",
            f"| Decay trajectories (reviews) | {c(pu['decay_analyses'])} ({pu['decay_reviews']}) | {c(fx['decay_analyses'])} ({fx['decay_reviews']}) |",
            f"| Decay ratio at most 10 | {c(pu['nonextreme_n'])} | {c(fx['nonextreme_n'])} |",
            f"| Median decay ratio (interquartile range) | {pu['median_decay']:.2f} ({pu['q1']:.2f} to {pu['q3']:.2f}) | {fx['median_decay']:.2f} ({fx['q1']:.2f} to {fx['q3']:.2f}) |",
            f"| Shrinkage (ratio below 1) | {pu['shrinkage_pct']}% | {fx['shrinkage_pct']}% |",
            f"| Marked shrinkage (ratio below 0.5) | {pu['major_shrinkage_pct']:.1f}% | {fx['major_shrinkage_pct']:.1f}% |",
            f"| Sign reversals | {pu['reversals_pct']}% ({pu['reversals_n']}/{c(pu['decay_analyses'])}) | {fx['reversals_pct']}% ({fx['reversals_n']}/{c(fx['decay_analyses'])}) |",
            f"| Meaningful reversals | {pu['meaningful_reversals_pct']}% ({pu['meaningful_reversals_n']}/{c(pu['decay_analyses'])}) | {fx['meaningful_reversals_pct']}% ({fx['meaningful_reversals_n']}/{c(fx['decay_analyses'])}) |",
            f"| Correlation of velocity with decay ratio | -0.002 (article); {pu['pearson_velocity_decay_nonextreme']:.3f} (our figure from its files, n = {c(pu['n_velocity_decay_pairs'])}) | {fx['pearson_velocity_decay_nonextreme']:.3f} (n = {c(fx['n_velocity_decay_pairs'])}) |"):
    need(T, row, "Table 5")
need(T, f"we obtain {mp['pearson_r']:.3f} for velocity", "r"); need(T, f"95% interval {mp['r_ci'][0]:.2f} to {mp['r_ci'][1]:.2f}", "r ci")
need(T, f"{mc['pearson_r']:.3f} ({mc['r_ci'][0]:.2f} to {mc['r_ci'][1]:.2f}", "r ci corrected"); need(T, f"and {fx['velocity_reviews']} contribute after correction", "reviews")
# ---- Table 6: published column against the public articles, corrected column against results
found = {v for a in pubart.values() for v, f in a["found_in"].items() if f}
check(all(f for a in pubart.values() for f in a["found_in"].values()), "a value attributed to the articles was not found in them")
check(pubart["cochrane-modern-re"]["found_in"]["514/6305"] == ["xml"], "514/6305 is described as XML only")
T = "M:Implications for the published articles"
for label, cell, key in (("First: significance verdict changes", "8.2%", "8.2%"), ("First: \"one in twelve\" analyses change verdict", "one in twelve", "one in twelve"), ("First: direction changes", "0.6%", "0.6%"),
                         ("First: clinically important changes", "3.9%", "3.9%"), ("Second: velocity trajectories", "3,651", "3,651"), ("Second: median span, years", "16", "16-year"), ("Second: median decay ratio", "0.66", "0.66"),
                         ("Second: shrinkage (ratio below 1)", "67.3%", "67.3%"), ("Second: marked shrinkage (ratio below 0.5)", "39.0%", "39.0%")):
    need(T, f"| {label} | {cell} |", "Table 6 published"); check(key in found, f"Table 6 value {key} not in the articles")
for key in ("6,386", "582", "approximately twice", "continuous small-k", "501 Cochrane reviews", "2,817", "3,062", "769 (25.1%)", "105 (3.4%)", "r=−0.002", "r=−0.19", "binary", "415 reviews"):
    check(key in found, f"value {key} not in the articles")
for row in (f"| {hp(hn)}% (95% interval {boot['new'][0]:.1f} to {boot['new'][1]:.1f}) |", f"| 0.6% | {hp(hn, 'tier2_direction_flip')}% ({c(hn['tier2_direction_flip']['flips'])} of {c(hn['tier2_direction_flip']['n'])}) |", f"| 3.9% | {hp(hn, 'tier3_mid_flip')}% ({c(hn['tier3_mid_flip']['flips'])} of {c(hn['tier3_mid_flip']['n'])}) |",
            f"| 6,386; 582 | {c(nd['loaded'])}; {boot['reviews_new']} |", f"| {rt['tier1_by_k_new']['k<5']['pct']:.1f}% with fewer than 5 studies, {rt['tier1_by_k_new']['20+']['pct']:.1f}% with 20 or more |",
            f"| {rt['tier1_by_type_k_new']['continuous|k<5']['pct']:.1f}% with fewer than five studies |", f"| 501 | {fx['velocity_reviews']} ({pu['velocity_reviews']} before correction) |",
            f"| 3,651 | {c(fx['velocity_trajectories'])} |", f"| 16 | {fx['median_span_years']:.0f} |", f"{c(ex_['any_nonbinary_constituent'])} of {c(ex_['n'])} old trajectories",
            f"| 2,817 of 3,062 | {c(fx['nonextreme_n'])} of {c(fx['decay_analyses'])} |", f"| 0.66 | {fx['median_decay']:.2f} |", f"| 67.3% | {fx['shrinkage_pct']}% |", f"| 39.0% | {fx['major_shrinkage_pct']:.1f}% |",
            f"| 25.1% | {fx['reversals_pct']}% |", f"| 3.4% | {fx['meaningful_reversals_pct']}% |", f"| r = -0.002 | {fx['pearson_velocity_decay_nonextreme']:.3f} |"):
    need(T, row, "Table 6")
check(max(rt["tier1_by_type_k_new"], key=lambda k: rt["tier1_by_type_k_new"][k]["pct"]) == "continuous|k<5", "continuous small-k is not the largest cell")
need("M:Limitations", f"({ex['latest_version_only_new']['analyses_dropped']} analyses of the corrected set, {ex['latest_version_only_old']['analyses_dropped']} of the old set)", "versions")
need("M:Limitations", f"{p1(nd['loaded'] - so['n_loaded'], nd['loaded'])}% of analyses", "subgroups"); need("M:Limitations", f"{c(tr - vs['assessable_analyses'])} analyses have no stored estimate", "no estimate"); need("M:Limitations", f"{c(vs['binary_analyses_with_unmatched_row'])} binary analyses", "unmatched")
need("M:Discussion", f"{hp(hn)}% against the published {hp(ho)}% with its floor, and {pc(R_)}% against {pc(N_)}% without it", "discussion")
need("M:Conclusions", f"is {hp(hn)}% against the published {hp(ho)}%", "concl"); need("M:Conclusions", f"are {pc(N_)}% and {pc(R_)}%", "concl floor"); need("M:Conclusions", f"is {fx['median_decay']:.2f} rather than {pu['median_decay']:.2f}", "concl 2")
# ---- supplement
T = "S:Faults and validation"
al = ex["old_rule_applied_to_each_analysis_alone"]; need(T, f"{c(al['misread'])} of the {c(al['n'])}", "alone")
need(T, f"{c(ze['total'])} held no events", "zero"); need(T, f"{c(ze['binary'])} of these are binary", "zero"); need(T, f"{c(ze['continuous'] + ze['giv'])} are not ({c(ze['continuous'])} continuous and {c(ze['giv'])} generic", "zero")
vb_ = vs["fixed_rule_by_type"]["binary"]; need(T, f"{c(vb_['rows_matched'])} of {c(vb_['rows_assessable'])}", "binary rows"); need(T, f"{c(vb_['analyses_all_rows_match'])} of {c(vb_['analyses'])} analyses", "binary analyses")
need(T, f"{c(vs['binary_analyses_with_unmatched_row'])} analyses from {c(vs['binary_reviews_with_unmatched_row'])} reviews, {c(vs['binary_unmatched_rows_with_zero_cell'])} had a zero cell", "unmatched")
mo = vs["misread_under_old_rule"]; ma = mo["binary"]["rows_assessable"] + mo["continuous"]["rows_assessable"]; mm = mo["binary"]["rows_matched"] + mo["continuous"]["rows_matched"]
need(T, f"matched all {c(ma)} rows; the old rule matched {c(mm)} ({p1(mm, ma)}%)", "misread subset")
for t, lab in (("binary", "Binary"), ("continuous", "Continuous"), ("giv", "Generic inverse variance")):
    need(T, f"| {lab} | {rt['tier1_by_type_old'][t]['pct']:.1f}% | {rt['tier1_by_type_new'][t]['pct']:.1f}% |", "by type")
T = "S:Why the old figure was low"
for k_ in ("neither", "type only", "merged only", "both"):
    a, b = rt["old_set_by_fault"][k_], rt["new_set_by_old_fault"][k_]
    need(T, f"{c(b['n'])}; {c(b['flips'])} ({b['pct']:.1f}) | {c(a['n'])}; {c(a['flips'])} ({a['pct']:.1f})", f"Table S1 {k_}")
need(T, f"{mech['both']['tau2_zero_pct']}% of those with both faults", "mechanism")
T = "S:Each fault alone and matched units"
m_, t_ = r4["matched_analyses_type_fault"], r4["matched_merged_groups_type_fault"]
need(T, f"On the {c(m_['n'])} analyses present both", "matched"); need(T, f"{m_['corrected']['pct']:.1f}% ({c(m_['corrected']['flips'])}; 95% interval {m_['ci_corrected'][0]:.1f} to {m_['ci_corrected'][1]:.1f})", "matched"); need(T, f"{m_['old_type_rule']['pct']:.1f}% ({c(m_['old_type_rule']['flips'])}; {m_['ci_old_type_rule'][0]:.1f} to {m_['ci_old_type_rule'][1]:.1f})", "matched")
need(T, f"the verdicts differed in {m_['verdict_differs']} analyses", "matched"); need(T, f"On the {c(t_['n'])} merged groups", "matched T"); need(T, f"{t_['old']['pct']:.1f}% ({c(t_['old']['flips'])}; {t_['ci_old'][0]:.1f} to {t_['ci_old'][1]:.1f})", "matched T"); need(T, f"{t_['type_fixed']['pct']:.1f}% ({c(t_['type_fixed']['flips'])}; {t_['ci_type_fixed'][0]:.1f} to {t_['ci_type_fixed'][1]:.1f})", "matched T"); need(T, f"the verdicts differed in {t_['verdict_differs']}.", "matched T")
T = "S:Subgroup pooling and standardised mean differences"
need(T, f"{c(so['n_loaded'])} ({p1(so['n_loaded'], nd['loaded'])}%) have a single overall estimate", "single"); need(T, f"the other {p1(nd['loaded'] - so['n_loaded'], nd['loaded'])}% pool", "single"); need(T, f"{so['tier1']['pct']:.1f}% ({c(so['tier1']['flips'])} of the {c(so['tier1']['n'])} with a comparable verdict)", "single")
need(T, f"{so['not_single_overall_tier1']['pct']:.1f}% ({c(so['not_single_overall_tier1']['flips'])} of {c(so['not_single_overall_tier1']['n'])})", "single")
for k_ in ("tier1_excluding_smd", "tier1_continuous_md", "tier1_continuous_smd"):
    need(T, f"{ex[k_]['pct']:.1f}% ({c(ex[k_]['flips'])} of {c(ex[k_]['n'])})", k_)
T = "S:Estimators and intervals"
nw, ow = r4["hksj_narrower_than_wald_corrected"], r4["hksj_narrower_than_wald_old"]
need(T, f"{nw['pct']:.1f}% of corrected analyses ({c(nw['narrower'])} of {c(nw['n'])}) and {ow['pct']:.1f}% of old ones ({c(ow['narrower'])} of {c(ow['n'])})", "narrower")
need(T, f"{pc(SF['REML_HKSJ_floor'])}% with REML, {pc(SF['DL_HKSJ_floor'])}% with DerSimonian-Laird variance and {pc(SF['PM_HKSJ_floor'])}% with Paule-Mandel", "estimators")
need(T, f"({pc(SF['ML_Wald'])}%) and Sidik-Jonkman with a Wald interval ({pc(SF['SJ_Wald'])}%)", "ML SJ")
need(T, f"{sens['F']['baseline_tau2_zero_pct']}% of the analyses with DerSimonian-Laird, {SF['ML_Wald']['tau2_zero_pct']}% with ML and {SF['SJ_Wald']['tau2_zero_pct']}% with Sidik-Jonkman", "tau2 zero")
need(T, f"from {pc(N_)}% to {pc(R_)}%, by 1.2 points", "floor change"); check(abs(float(pc(R_)) - float(pc(N_)) - 1.2) < 0.051, "1.2 points")
need(T, f"({sens['O']['baseline_tau2_zero_pct']}% against {sens['F']['baseline_tau2_zero_pct']}%)", "tau2 old/new")
need(T, f"changed 0 of {c(SF['REML_Wald']['by_k']['k=2']['n'])} verdicts at 2 studies", "k=2"); check(SF["REML_Wald"]["by_k"]["k=2"]["flips"] == 0, "REML Wald k=2")
need(T, f"in {SF['REML_HKSJ_floor']['direction_flips']} analyses with REML, {SF['PM_HKSJ_floor']['direction_flips']} with Paule-Mandel, {SF['ML_Wald']['direction_flips']} with ML and {SF['SJ_Wald']['direction_flips']} with Sidik-Jonkman", "direction")
lvn, lvo = ex["latest_version_only_new"], ex["latest_version_only_old"]
need(T, f"corrected {pc(lvn['tier1'])}% ({c(lvn['tier1']['flips'])} of {c(lvn['tier1']['n'])}; {lvn['analyses_dropped']} analyses removed), old {pc(lvo['tier1'])}% ({c(lvo['tier1']['flips'])} of {c(lvo['tier1']['n'])}; {lvo['analyses_dropped']} removed)", "versions")
ko_, kn_ = r4["k_2_to_4_old"], r4["k_2_to_4_new"]
need(T, f"are {kn_['share_of_analyses_pct']:.1f}% of the corrected analyses ({c(kn_['n'])} of 13,249) and {kn_['share_of_changes_pct']:.1f}% of the changes ({c(kn_['flips'])} of {c(kn_['total_flips'])})", "k new")
need(T, f"{ko_['share_of_analyses_pct']:.1f}% ({c(ko_['n'])} of 6,305) and {ko_['share_of_changes_pct']:.1f}% ({c(ko_['flips'])} of {ko_['total_flips']})", "k old")
tc_, to_ = r4["tau2_strata_corrected"], r4["tau2_strata_old"]; T = "S:Whether zero between-study variance explains the low old rate"
for d_ in (tc_, to_):
    for s_ in ("gt0", "eq0"):
        need(T, f"({c(d_[f'dl_tau2_{s_}|REML_HKSJ_floor']['n'])})", "tau2 n")
need(T, f"changed {tc_['dl_tau2_gt0|REML_HKSJ_floor']['pct']:.1f}% of verdicts with the floor and {tc_['dl_tau2_gt0|REML_HKSJ_nofloor']['pct']:.1f}% without", "tau2"); need(T, f"{tc_['dl_tau2_eq0|REML_HKSJ_floor']['pct']:.1f}% and {tc_['dl_tau2_eq0|REML_HKSJ_nofloor']['pct']:.1f}%", "tau2")
need(T, f"the figures were {to_['dl_tau2_gt0|REML_HKSJ_floor']['pct']:.1f}% and {to_['dl_tau2_gt0|REML_HKSJ_nofloor']['pct']:.1f}%", "tau2 old"); need(T, f"{to_['dl_tau2_eq0|REML_HKSJ_floor']['pct']:.1f}% and {to_['dl_tau2_eq0|REML_HKSJ_nofloor']['pct']:.1f}%", "tau2 old")
T = "S:Benchmark"; ibc, ibo = r4["inthout_benchmark_corrected"], r4["inthout_benchmark_old"]
need(T, f"{ibc['DL_HKSJ_nofloor']['pct']:.1f}% ({c(ibc['DL_HKSJ_nofloor']['became_nonsignificant'])} of {c(ibc['DL_HKSJ_nofloor']['n_dl_significant_k_ge3'])})", "benchmark"); need(T, f"{ibc['DL_HKSJ_floor']['pct']:.1f}% ({c(ibc['DL_HKSJ_floor']['became_nonsignificant'])})", "benchmark")
need(T, f"{ibo['DL_HKSJ_nofloor']['pct']:.1f}% ({c(ibo['DL_HKSJ_nofloor']['became_nonsignificant'])} of {c(ibo['DL_HKSJ_nofloor']['n_dl_significant_k_ge3'])}) and {ibo['DL_HKSJ_floor']['pct']:.1f}% ({c(ibo['DL_HKSJ_floor']['became_nonsignificant'])})", "benchmark old")
T = "S:Effect measure of binary analyses"
need(T, f"{a_['pct']:.1f}% ({c(a_['flips'])} of {c(a_['n'])}; 95% interval {a_['ci'][0]:.1f} to {a_['ci'][1]:.1f})", "logRR"); need(T, f"{b_['pct']:.1f}% ({c(b_['flips'])} of {c(b_['n'])})", "logRR"); need(T, f"{r_['pct']:.1f}% ({c(r_['flips'])} of {c(r_['n'])})", "logRR"); need(T, f"{u_['pct']:.1f}% without the floor", "logRR")
T = "S:Check of the stored results"
need(T, f"{c(ic['sampled'])} analyses, {c(ic['compared'])} could be recomputed", "independent"); need(T, f"in all {c(ic['flip_agree'])} ({c(ic['my_flips'])} changes in both)", "independent")
need("S:Comparators, matched units and benchmark", f"{t3['corrected']['flips']} of {c(t3['corrected']['assessed'])} (corrected) and {t3['old']['flips']} of {t3['old']['assessed']} (old)", "tier 3")
need("S:Comparators, matched units and benchmark", f"{r4['headline_ci_2dp'][0]:.2f} to {r4['headline_ci_2dp'][1]:.2f}", "ci 2dp")
# ---- added 22 December 2026: unmatched binary rows, exclusion analysis, cluster-bootstrap correlation (results/unmatched_binary.json, mem_cluster_r.json)
ub, cr = J("unmatched_binary.json"), J("mem_cluster_r.json")
check(ub["rows_unmatched_main"] == vs["binary_unmatched_rows"] and ub["analyses"] == vs["binary_analyses_with_unmatched_row"], "unmatched binary file disagrees with validation_summary")
resolved = ub["rows_matched_with_peto_added"] - (ub["rows_total"] - ub["rows_unmatched_main"])
check(resolved + ub["rows_still_unmatched"] == ub["rows_unmatched_main"], "unmatched rows do not reconcile")
need("M:Validation of the corrected rule", f"this reproduced {c(resolved)} of the {c(ub['rows_unmatched_main'])} rows, and in {c(ub['analyses_all_rows_match_with_peto_counts'])} of the {c(ub['analyses'])} analyses every row matches a Peto odds ratio", "peto")
need("M:Validation of the corrected rule", f"The remaining {c(ub['rows_still_unmatched'])} rows lie in {c(ub['analyses_with_row_still_unmatched'])} analyses, {c(ub['still_unmatched_with_zero_cell'])} of them with a zero cell", "peto remainder")
cw, ow_ = ub["corrected_without"], ub["old_without"]
need("M:Validation of the corrected rule", f"{cw['pct']:.1f}% ({c(cw['flips'])} of {c(cw['n'])}; {cw['ci'][0]:.1f} to {cw['ci'][1]:.1f}) of corrected analyses and {ow_['pct']:.1f}% ({c(ow_['flips'])} of {c(ow_['n'])}; {ow_['ci'][0]:.1f} to {ow_['ci'][1]:.1f}) of old ones, against {ub['corrected_all']['pct']:.1f}% and {ub['old_all']['pct']:.1f}% with them", "exclusion")
need("M:Limitations", f"{c(ub['analyses_with_row_still_unmatched'])} analyses remain unexplained", "limitations peto"); need("M:Limitations", f"{c(ub['rows_still_unmatched'])} rows in", "limitations peto")
S_ = "S:Binary rows that did not reproduce (post hoc, 22 December 2026)"
need(S_, f"{c(ub['analyses'])} binary analyses ({c(ub['reviews'])} reviews)", "S peto"); need(S_, f"{c(ub['rows_matched_with_peto_added'])} of the {c(ub['rows_total'])} rows of these {c(ub['analyses'])} analyses matched, against {c(ub['rows_total'] - ub['rows_unmatched_main'])} before: {c(resolved)} of the {c(ub['rows_unmatched_main'])} unmatched rows", "S peto")
need(S_, f"the other {c(ub['analyses_with_row_still_unmatched'])} analyses ({c(ub['rows_still_unmatched'])} rows still unmatched, {c(ub['still_unmatched_with_zero_cell'])} with a zero cell) matched best as a risk ratio ({ub['best_measure_counts']['RR']}) or an odds ratio ({ub['best_measure_counts']['OR']})", "S peto")
need(S_, f"Over all binary analyses {c(ub['binary_rows_matched_with_peto_added'])} of {c(ub['binary_rows_total'])} rows then match", "S peto")
need(S_, f"({c(ub['corrected_loaded_in_set'])} of the {c(ub['corrected_loaded_total'])} loaded corrected analyses; {c(ub['old_groups_in_set'])} of the {c(ub['old_groups_total'])} old merged groups", "S exclusion")
oa, ca, co = ub["old_all"], ub["corrected_all"], ub["corrected_only_these"]
need(S_, f"| Corrected | {ca['pct']:.1f} ({c(ca['flips'])}/{c(ca['n'])}) | {cw['pct']:.1f} ({c(cw['flips'])}/{c(cw['n'])}) | {cw['ci'][0]:.1f} to {cw['ci'][1]:.1f} | {co['pct']:.1f} ({c(co['flips'])}/{c(co['n'])}) |", "Table S4 corrected")
need(S_, f"| Old | {oa['pct']:.1f} ({c(oa['flips'])}/{c(oa['n'])}) | {ow_['pct']:.1f} ({c(ow_['flips'])}/{c(ow_['n'])}) | {ow_['ci'][0]:.1f} to {ow_['ci'][1]:.1f} | not computed |", "Table S4 old")
need(S_, f"({co['pct']:.1f}%, {c(co['flips'])} of {c(co['n'])}; {co['ci'][0]:.1f} to {co['ci'][1]:.1f})", "S only these")
check(ca["flips"] == hn["tier1_sig_flip"]["flips"] and oa["flips"] == ho["tier1_sig_flip"]["flips"], "exclusion table baselines differ from headline")
need("M:Second article", f"{cr['published']['cluster_ci'][0]:.3f} to {cr['published']['cluster_ci'][1]:.3f} for the published data and {cr['corrected']['cluster_ci'][0]:.3f} to {cr['corrected']['cluster_ci'][1]:.3f} for the corrected data", "cluster r")
check(cr["published"]["pearson_r"] == mp["pearson_r"] and cr["corrected"]["pearson_r"] == mc["pearson_r"] and cr["published"]["n"] == mp["n"] and cr["corrected"]["n"] == mc["n"], "cluster r rows differ from mem_extra")
need("M:Discussion", f"({kn_['share_of_changes_pct']:.1f}%, {c(kn_['flips'])} of {c(kn_['total_flips'])}; Supplement, Estimators and intervals)", "two thirds trace")
check(0.60 < kn_["share_of_changes_pct"] / 100 < 0.70, "two thirds claim not supported")
# ---- derived numbers (arithmetic on result-file values, recomputed here)
vb = pd.read_csv(R / "validation_by_analysis.csv"); vo = vb.groupby("fixed_type")[["n_assess", "old_match"]].sum()
fl = pd.read_csv(R / "true_analyses_fault_flags.csv"); pair = fl[fl.type_misread_in_old].groupby(["fixed_type", "old_type"]).size().to_dict()
DER = [100 * vo.loc["continuous", "old_match"] / vo.loc["continuous", "n_assess"], 100 * vo.loc["giv", "old_match"] / vo.loc["giv", "n_assess"],
       fc["true_analyses_misread_type"] - fc["true_analyses_both"], fc["true_analyses_in_merged_old_group"] - fc["true_analyses_both"]]
DER += [100 * x / tr for x in DER[2:4]] + [100 * fc["true_analyses_both"] / tr, 100 * fc["true_analyses_neither"] / tr]
DER += [100 * pair[k] / tr for k in (("continuous", "binary"), ("giv", "binary"), ("giv", "continuous"), ("binary", "continuous"))]
DER += [ze["continuous"] + ze["giv"], ma, mm, tr - vs["assessable_analyses"], 100 * fc["true_analyses_misread_type"] / tr, 100 * fc["true_analyses_in_merged_old_group"] / tr,
        100 * nd["skipped"] / tr, 100 * so["n_loaded"] / nd["loaded"], 100 * (nd["loaded"] - so["n_loaded"]) / nd["loaded"], 100 * fc["old_analyses_merging_ge2_comparisons"] / fc["old_analyses"],
        100 * ex_["merge_ge2_comparisons"] / ex_["n"], 100 * ex_["any_nonbinary_constituent"] / ex_["n"], 100 * fd["lost_significance"] / fd["flips"]]
DERIVED = {f"{v:.1f}" for v in DER} | {f"{int(round(v)):,}" for v in DER}
DERIVED |= {p1(mc_['RR'], nb_), p1(mc_['OR'], nb_)}
DERIVED |= {c(resolved), c(ub['rows_total'] - ub['rows_unmatched_main'])}   # 882 rows explained, 666 rows matched before the Peto check
# ---- coverage
def known():
    K_ = set()
    def walk(o):
        if isinstance(o, dict): [walk(v) for v in o.values()]
        elif isinstance(o, list): [walk(v) for v in o]
        elif isinstance(o, bool) or o is None: pass
        elif isinstance(o, (int, float)):
            for x in {o, abs(o)}:
                if float(x).is_integer(): K_.add(f"{int(x):,}"); K_.add(str(int(x)))
                for d in (1, 2, 3): K_.add(f"{x:.{d}f}"); K_.add(f"{x:.{d}f}".rstrip("0").rstrip("."))
                if abs(x) <= 1: K_.add(f"{100 * x:.1f}")
    for f in list(R.glob("*.json")) + list(R.glob("ablation/*/summary.json")): walk(json.load(open(f, encoding="utf-8")))
    return K_
K = known() | DERIVED
ALLOW = {  # numbers that are definitions, settings or quotations, not results of this study
    "2,000": "bootstrap resamples (setting)", "3.13": "Python version", "501": "review count in the collection's README and in the second article's title and abstract",
    "0.001": "second article's correlation (checked in published_articles.json)", "0.002": "second article's correlation (published_articles.json)", "0.19": "second article's correlation (published_articles.json)",
    "2,650": "second article's complete-case n (published_articles.json)", "2,817": "second article (published_articles.json)",
    "500": "Maassen et al. 2020, sampled effect sizes (quoted, ref 20)", "224": "Maassen et al. 2020, not reproduced (quoted, ref 20)", "521": "Lee et al. 2023, primary studies (quoted, ref 18)", "22.6": "Lee et al. 2023, percentage with errors (quoted, ref 18)", "689": "IntHout et al. 2014 (quoted)", "25.1": "IntHout et al. 2014 (quoted)", "1.96": "normal critical value", "12.7": "t critical value, 1 df"}
ALLOW_RE = [(r"^(20\d\d|19\d\d)$", "calendar year"), (r"^[0-3]?\d$", "small integer: list index, count word, k, table or figure number")]
toks = re.findall(r"(?<![\w.])\d[\d,]*\.?\d*(?![\w])", re.sub(r"`[^`]*`|\]\([^)]*\)|\|[-| ]+\||^#+ .*$|\[[\d,\s\-]+\]|\b\d\d:\d\d\b|\bk[ -]?\d+\b|https?://\S+", " ", body, flags=re.M))
unk = {}
for t in toks:
    t = t.rstrip(".,")
    if t in K or t in ALLOW or any(re.match(r, t) for r, _ in ALLOW_RE): continue
    unk[t] = unk.get(t, 0) + 1
print(f"explicit claims verified: {n_ok}; mismatches: {len(bad)}; numeric tokens not traced: {len(unk)}")
for b in bad: print("MISMATCH", b.encode("ascii", "replace").decode())
for t, n in sorted(unk.items()): print("UNTRACED", t, n)
sys.exit(1 if bad or unk else 0)
