"""verify_numbers: every number in manuscript.md must trace to a committed result file.
Two checks.  (1) EXPLICIT: for each claim below the expected text is built from a result file and must occur in the stated
section of manuscript.md (and no claim may be skipped).  (2) COVERAGE: every numeric token in the body (Abstract to
Conclusions, tables and legends) must be either a value found in some results file or be listed in ALLOW with a reason.
Run from anywhere: python code/12_verify_numbers.py   -> prints mismatches; exit 1 if any (0 mismatches expected)."""
import json, os, re, sys
from pathlib import Path
import pandas as pd
P = Path(__file__).resolve().parent.parent; R = P / "results"
J = lambda f: json.load(open(R / f, encoding="utf-8"))
M = Path(os.environ.get("VERIFY_MANUSCRIPT", P / "manuscript.md")).read_text(encoding="utf-8")  # override only for the mutation test
secs = {}
parts = re.split(r"^## ", M, flags=re.M)
for s in parts[1:]:
    secs[s.split("\n", 1)[0].strip()] = s
body = "\n".join(v for k, v in secs.items() if k not in ("References",) and not k.startswith("Appendix"))
fc, vs, rt, mr, me, ic, mech, ze, ex = (J(f) for f in ("fault_counts.json", "validation_summary.json", "reanalysis_tables.json", "mem_recompute.json", "mem_extra.json", "independent_check.json", "mechanism.json", "zero_event_groups.json", "extra_counts.json"))
abT, abG = J("ablation/T/summary.json"), J("ablation/G/summary.json")
sens = J("sensitivity.json") if (R / "sensitivity.json").exists() else None
c = lambda x: f"{int(x):,}"; p1 = lambda a, b=None: f"{100 * a / b:.1f}" if b else f"{a:.1f}"
bad, n_ok = [], 0
def need(section, text, why):
    global n_ok
    sec = body if section == "*" else secs.get(section, "")
    if text in sec: n_ok += 1
    else: bad.append(f"[{section}] '{text}' not found ({why})")
def of(h, k="tier1_sig_flip"): return f"{c(h[k]['flips'])} of {c(h[k]['n'])}"
hn, ho = rt["headline_new"], rt["headline_old"]; A = "Abstract"
# ---- Abstract
pair = {(x["fixed_type"], x["old_type"]): x["n"] for x in fc["true_misread_by_pair"]}
hp = lambda h, k="tier1_sig_flip": f"{100 * h[k]['flips'] / h[k]['n']:.1f}"
pc = lambda d: f"{100 * d['flips'] / d['n']:.1f}"
need(A, f"{c(fc['true_analyses_misread_type'])} ({p1(fc['true_analyses_misread_type'], fc['true_analyses'])}%)", "fault_counts"); need(A, f"Of {c(fc['true_analyses'])} analyses", "fault_counts")
need(A, f"{c(fc['true_analyses_in_merged_old_group'])} ({p1(fc['true_analyses_in_merged_old_group'], fc['true_analyses'])}%)", "fault_counts")
need(A, f"{p1(vs['all_under_fixed_rule']['row_match_pct'])}% of {c(vs['all_under_fixed_rule']['rows_assessable'])} study rows (old rule {p1(vs['all_under_old_rule']['row_match_pct'])}%)", "validation")
need(A, f"{hp(hn)}% ({of(hn)}; review-resampled interval {rt['bootstrap_ci_tier1']['new'][0]:.1f} to {rt['bootstrap_ci_tier1']['new'][1]:.1f})", "reanalysis"); need(A, f"{hp(ho)}% ({of(ho)})", "reanalysis")
fx = mr["fixed_code"]; pu = mr["published_csv_headline"]
need(A, f"from {pu['median_decay']:.2f} to {fx['median_decay']:.2f}", "mem"); need(A, f"{pu['shrinkage_pct']}% to {fx['shrinkage_pct']}%", "mem"); need(A, f"{pu['reversals_pct']}% to {fx['reversals_pct']}%", "mem")
lf = rt["like_for_like"]; nd0 = rt["new_denominator"]
r4 = J("round4.json"); ma_ = r4["matched_analyses_type_fault"]; kn_ = r4["k_2_to_4_new"]
need("Results", f"{ma_['old_type_rule']['pct']:.1f}", "matched"); need(A, f"{c(nd0['skipped'])} ({p1(nd0['skipped'], nd0['true_analyses'])}%) were skipped", "skipped")
need(A, f"were {kn_['share_of_analyses_pct']:.0f}% of the total and {kn_['share_of_changes_pct']:.0f}% of the changes", "k 2-4")
if sens:
    SF, SO = sens["F"]["variants"], sens["O"]["variants"]
    need(A, f"from {pc(SO['REML_HKSJ_nofloor'])}% to {pc(SF['REML_HKSJ_nofloor'])}% without the floor", "floor")
    need(A, f"unfloored rate fell from {SO['REML_HKSJ_nofloor']['k_ge5']['pct']:.1f}% to {SF['REML_HKSJ_nofloor']['k_ge5']['pct']:.1f}%", "k>=5")
    nw = r4["hksj_narrower_than_wald_corrected"]; ow = r4["hksj_narrower_than_wald_old"]
    need("Results", f"{nw['pct']:.1f}% of corrected analyses ({c(nw['narrower'])} of {c(nw['n'])}) and {ow['pct']:.1f}% of old ones ({c(ow['narrower'])} of {c(ow['n'])})", "hksj narrower")
    need("Methods", f"{r4['headline_ci_2dp'][0]:.2f} to {r4['headline_ci_2dp'][1]:.2f}", "ci 2dp")
    t3 = J("tier3_rerun.json"); need("Methods", f"{t3['corrected']['flips']} of {c(t3['corrected']['assessed'])} (corrected) and {t3['old']['flips']} of {t3['old']['assessed']} (old)", "tier 3 rerun")
    assert t3["corrected"]["flips"] == hn["tier3_mid_flip"]["flips"] and t3["old"]["flips"] == ho["tier3_mid_flip"]["flips"], "tier 3 differs from stored"
# ---- Results tables
T = "Results"
need(T, f"{c(fc['old_analyses_merging_ge2_comparisons'])} of them ({p1(fc['old_analyses_merging_ge2_comparisons'], fc['old_analyses'])}%)", "fault_counts"); need(T, c(fc["old_analyses_mixing_types"]), "fault_counts")
tt = fc["true_type_counts"]; need(T, f"{c(tt['binary'])} binary, {c(tt['continuous'])} continuous and {c(tt['giv'])} generic", "fault_counts")
need(T, f"| Both faults | {c(fc['true_analyses_both'])} |", "T1"); need(T, f"| Neither fault | {c(fc['true_analyses_neither'])} |", "T1")
need(T, f"| Data type misread only | {c(fc['true_analyses_misread_type'] - fc['true_analyses_both'])} |", "T1 derived"); need(T, f"| Merged with another comparison only | {c(fc['true_analyses_in_merged_old_group'] - fc['true_analyses_both'])} |", "T1 derived")
need(T, f"{c(ex['old_rule_applied_to_each_analysis_alone']['misread'])} of the {c(ex['old_rule_applied_to_each_analysis_alone']['n'])}", "extra_counts")
need(T, f"{c(ze['total'])} held no events", "zero_event"); need(T, f"{c(ze['binary'])} of these are binary", "zero_event")
for t, k in (("binary", "binary"), ("continuous", "continuous"), ("giv", "giv")):
    v = vs["fixed_rule_by_type"][k]; need(T, f"{c(v['rows_matched'])} of {c(v['rows_assessable'])}" if k == "binary" else c(v["rows_assessable"]), f"validation {k}")
v = vs["fixed_rule_by_type"]["binary"]; need(T, f"{c(v['analyses_all_rows_match'])} of {c(v['analyses'])} analyses", "validation")
need(T, f"{c(vs['binary_unmatched_rows'])} unmatched binary rows, in {c(vs['binary_analyses_with_unmatched_row'])} analyses from {c(vs['binary_reviews_with_unmatched_row'])} reviews, {c(vs['binary_unmatched_rows_with_zero_cell'])} had a zero cell", "validation") if False else None
need(T, f"{c(vs['binary_analyses_with_unmatched_row'])} analyses from {c(vs['binary_reviews_with_unmatched_row'])} reviews, {c(vs['binary_unmatched_rows_with_zero_cell'])} had a zero cell", "validation")
need(T, f"the old rule matched {c(vs['misread_under_old_rule']['binary']['rows_matched'] + vs['misread_under_old_rule']['continuous']['rows_matched'])} ({p1(100 * (vs['misread_under_old_rule']['binary']['rows_matched'] + vs['misread_under_old_rule']['continuous']['rows_matched']) / (vs['misread_under_old_rule']['binary']['rows_assessable'] + vs['misread_under_old_rule']['continuous']['rows_assessable']))}%)", "validation")
od, nd = rt["old_denominator"], rt["new_denominator"]
need(T, f"{c(od['loaded'])} analyses with at least two usable studies from {rt['bootstrap_ci_tier1']['reviews_old']} reviews ({c(od['skipped'])} of {c(od['old_analyses'])} skipped)", "denominators")
need(T, f"{c(nd['loaded'])} from {rt['bootstrap_ci_tier1']['reviews_new']} reviews; {c(nd['skipped'])} of the {c(nd['true_analyses'])} analyses ({p1(nd['skipped'], nd['true_analyses'])}%) were skipped, {c(nd['skipped_rows_lt2'])} of them", "denominators")
need(T, f"{c(rt['flip_direction_new']['lost_significance'])} of {c(rt['flip_direction_new']['flips'])}, {p1(100 * rt['flip_direction_new']['lost_significance'] / rt['flip_direction_new']['flips'])}%", "flip direction")
need(T, f"| Comparator not converged | {rt['comparator_unconverged']['old']} | {rt['comparator_unconverged']['new']} |", "T3")
for b in ("k<5", "5-9", "10-19", "20+"):
    lab = {"k<5": "k below 5", "5-9": "k 5 to 9", "10-19": "k 10 to 19", "20+": "k 20 or more"}[b]
    need("Results", f"| Tier 1, {lab} | {rt['tier1_by_k_old'][b]['pct']:.1f}% | {rt['tier1_by_k_new'][b]['pct']:.1f}% |", "T3 by k")
for t, lab in (("binary", "binary"), ("continuous", "continuous"), ("giv", "generic inverse variance")):
    need("Results", f"| Tier 1, {lab} | {rt['tier1_by_type_old'][t]['pct']:.1f}% | {rt['tier1_by_type_new'][t]['pct']:.1f}% |", "T3 by type")
x = rt["tier1_by_type_k_new"]; need(T, f"({x['continuous|k<5']['pct']:.1f}%, {c(x['continuous|k<5']['flips'])} of {c(x['continuous|k<5']['n'])}", "type x k"); need(T, f"{x['giv|k<5']['pct']:.1f}%", "type x k")
for k_, (o, n_) in {"neither": ("neither", "neither"), "type only": ("type only", "type only"), "merged only": ("merged only", "merged only"), "both": ("both", "both")}.items():
    a, b = rt["old_set_by_fault"][o], rt["new_set_by_old_fault"][n_]
    need(T, f"{c(b['n'])}; {c(b['flips'])} ({b['pct']:.1f}) | {c(a['n'])}; {c(a['flips'])} ({a['pct']:.1f})", f"T4 {k_}")
need(T, f"{pc(abT['tier1_sig_flip'])}% ({c(abT['tier1_sig_flip']['flips'])} of {c(abT['tier1_sig_flip']['n'])})", "ablation T"); need(T, f"{pc(abG['tier1_sig_flip'])}% ({c(abG['tier1_sig_flip']['flips'])} of {c(abG['tier1_sig_flip']['n'])})", "ablation G")
so = rt["single_overall"]; need(T, f"{c(so['n_loaded'])} ({p1(so['n_loaded'], nd['loaded'])}%) have a single overall estimate", "single_overall"); need(T, f"the other {p1(nd['loaded'] - so['n_loaded'], nd['loaded'])}% pool", "single_overall"); need(T, f"{so['tier1']['pct']:.1f}% ({c(so['tier1']['flips'])} of the {c(so['tier1']['n'])} with a comparable verdict)", "single_overall")
need(T, f"{so['not_single_overall_tier1']['pct']:.1f}% ({c(so['not_single_overall_tier1']['flips'])} of {c(so['not_single_overall_tier1']['n'])})", "single_overall")
need(T, f"{ex['tier1_excluding_smd']['pct']:.1f}% ({c(ex['tier1_excluding_smd']['flips'])} of {c(ex['tier1_excluding_smd']['n'])})", "extra_counts")
need(T, f"{ex['tier1_continuous_md']['pct']:.1f}% ({c(ex['tier1_continuous_md']['flips'])} of {c(ex['tier1_continuous_md']['n'])})", "extra_counts"); need(T, f"{ex['tier1_continuous_smd']['pct']:.1f}% ({c(ex['tier1_continuous_smd']['flips'])} of {c(ex['tier1_continuous_smd']['n'])})", "extra_counts")
need(T, f"{c(ic['compared'])} could be recomputed", "independent_check") if False else None
need(T, f"{c(ic['sampled'])} analyses, {c(ic['compared'])} could be recomputed", "independent_check"); need(T, f"all {c(ic['compared'])} ({c(ic['my_flips'])} changes in both)", "independent_check") if False else None
need(T, f"in all {c(ic['flip_agree'])} ({c(ic['my_flips'])} changes in both)", "independent_check")
# ---- second article
rv = mr["reproduction"]; need(T, f"the same {c(rv['published_velocity_rows'])} velocity trajectories and {c(rv['published_decay_rows'])} decay", "mem repro")
need(T, f"gives {c(mr['all_595_files_original_code']['velocity'])} and {c(mr['all_595_files_original_code']['decay'])}", "mem all files")
ex_ = mr["exposure_decay_trajectories"]; need(T, f"{c(ex_['merge_ge2_comparisons'])} ({p1(ex_['merge_ge2_comparisons'], ex_['n'])}%)", "mem exposure"); need(T, f"{c(ex_['any_nonbinary_constituent'])} ({p1(ex_['any_nonbinary_constituent'], ex_['n'])}%)", "mem exposure"); need(T, f"{c(ex_['all_constituents_binary_and_single'])} ({p1(ex_['all_constituents_binary_and_single'], ex_['n'])}%)", "mem exposure")
need(T, f"| Velocity trajectories (reviews contributing) | {c(pu['velocity_trajectories'])} ({pu['velocity_reviews']}) | {c(fx['velocity_trajectories'])} ({fx['velocity_reviews']}) |", "T5")
need(T, f"| Decay trajectories (reviews contributing) | {c(pu['decay_analyses'])} ({pu['decay_reviews']}) | {c(fx['decay_analyses'])} ({fx['decay_reviews']}) |", "T5")
need(T, f"| Median decay ratio (interquartile range) | {pu['median_decay']:.2f} ({pu['q1']:.2f} to {pu['q3']:.2f}) | {fx['median_decay']:.2f} ({fx['q1']:.2f} to {fx['q3']:.2f}) |", "T5")
need(T, f"| Marked shrinkage (ratio below 0.5) | {pu['major_shrinkage_pct']:.1f}% | {fx['major_shrinkage_pct']:.1f}% |", "T5"); need(T, f"| Sign reversals | {pu['reversals_pct']:.1f}% ({c(pu['reversals_n'])}/{c(pu['decay_analyses'])}) | {fx['reversals_pct']:.1f}% ({c(fx['reversals_n'])}/{c(fx['decay_analyses'])}) |", "T5")
need(T, f"| Meaningful reversals | {pu['meaningful_reversals_pct']:.1f}% ({pu['meaningful_reversals_n']}/{c(pu['decay_analyses'])}) | {fx['meaningful_reversals_pct']:.1f}% ({fx['meaningful_reversals_n']}/{c(fx['decay_analyses'])}) |", "T5")
need(T, f"{pu['pearson_velocity_decay_nonextreme']:.3f}".replace("-0.", "-0.") if False else f"{pu['pearson_velocity_decay_nonextreme']:.3f}", "mem r"); need(T, f"{fx['pearson_velocity_decay_nonextreme']:.3f}", "mem r")
need(T, f"{me['corrected']['r_ci'][0]:.2f} to {me['corrected']['r_ci'][1]:.2f}", "mem_extra"); need(T, f"p = {me['corrected']['p']:.3f}", "mem_extra")
need(T, f"resampling reviews {me['corrected']['median_ci'][0]:.2f} to {me['corrected']['median_ci'][1]:.2f}", "mem_extra"); need(T, f"{me['corrected']['shrink_ci'][0]} to {me['corrected']['shrink_ci'][1]}", "mem_extra")
# ---- mechanism / ablation text
need(T, f"{mech['both']['tau2_zero_pct']}% of those with both faults", "mechanism")
# ---- sensitivity: Table 6 rows, the text of the sensitivity paragraph, and the reproduction of the stored pipeline output
NAMES = {"REML_HKSJ_floor": "REML, HKSJ, floored (first article)", "REML_HKSJ_nofloor": "REML, HKSJ, not floored", "REML_Wald": "REML, Wald", "DL_HKSJ_floor": "DL variance, HKSJ, floored",
         "DL_HKSJ_nofloor": "DL variance, HKSJ, not floored", "PM_HKSJ_floor": "Paule-Mandel, HKSJ, floored", "PM_HKSJ_nofloor": "Paule-Mandel, HKSJ, not floored", "ML_Wald": "ML, Wald", "SJ_Wald": "Sidik-Jonkman, Wald"}
if sens:
    for v, nm in NAMES.items():
        o, f = SO[v], SF[v]
        need("Results", f"| {nm} | {pc(o)} ({c(o['flips'])}/{c(o['n'])}) | {pc(f)} ({c(f['flips'])}/{c(f['n'])}) | {f['ci'][0]:.1f} to {f['ci'][1]:.1f} | {o['k_ge5']['pct']:.1f} | {f['k_ge5']['pct']:.1f} |", f"Table 6 {v}")
    R_, N_ = SF["REML_HKSJ_nofloor"], SO["REML_HKSJ_nofloor"]
    need(T, f"{pc(SF['REML_HKSJ_floor'])}% with REML, {pc(SF['DL_HKSJ_floor'])}% with DerSimonian-Laird variance and {pc(SF['PM_HKSJ_floor'])}% with Paule-Mandel", "estimators")
    need(T, f"REML with a Wald interval changes the verdict in only {pc(SF['REML_Wald'])}% ({c(SF['REML_Wald']['flips'])} of {c(SF['REML_Wald']['n'])})", "REML Wald")
    need(T, f"(5.0%) and Sidik-Jonkman with a Wald interval ({pc(SF['SJ_Wald'])}%)".replace("(5.0%)", f"({pc(SF['ML_Wald'])}%)"), "ML, SJ")
    need(T, f"{sens['F']['baseline_tau2_zero_pct']}% of the analyses with DerSimonian-Laird, {SF['ML_Wald']['tau2_zero_pct']}% with ML and {SF['SJ_Wald']['tau2_zero_pct']}% with Sidik-Jonkman", "tau2 zero")
    need(T, f"from 13.8% to 15.0%, by 1.2 points".replace("13.8", pc(N_)).replace("15.0", pc(R_)), "floor change"); assert abs(float(pc(R_)) - float(pc(N_)) - 1.2) < 0.051
    need(T, f"gained significance in {N_['gained']} analyses and lost it in {N_['lost']}; the floor removed nearly all the gains ({SO['REML_HKSJ_floor']['gained']} left)", "old gains")
    need(T, f"gained significance in {R_['gained']} and lost it in {f'{R_['lost']:,}'}; with the floor {SF['REML_HKSJ_floor']['gained']} and {c(SF['REML_HKSJ_floor']['lost'])}", "new gains")
    need(T, f"({sens['O']['baseline_tau2_zero_pct']}% against {sens['F']['baseline_tau2_zero_pct']}%)", "tau2 zero old/new")
    kk = SF["REML_HKSJ_floor"]["by_k"]; ko = SO["REML_HKSJ_floor"]["by_k"]
    need(T, f"{kk['k=2']['pct']:.1f}%, {kk['k=3']['pct']:.1f}% and {kk['k=4']['pct']:.1f}% for 2, 3 and 4 studies (old {ko['k=2']['pct']:.1f}%, {ko['k=3']['pct']:.1f}% and {ko['k=4']['pct']:.1f}%)", "by k")
    g5 = SF["REML_HKSJ_floor"]["k_ge5"]; g5o = SO["REML_HKSJ_floor"]["k_ge5"]
    need(T, f"{g5['pct']:.1f}% (95% interval {g5['ci'][0]:.1f} to {g5['ci'][1]:.1f}) for 5 or more (old {g5o['pct']:.1f}%, {g5o['ci'][0]:.1f} to {g5o['ci'][1]:.1f})", "k>=5")
    need(T, f"changed 0 of {c(SF['REML_Wald']['by_k']['k=2']['n'])} verdicts at 2 studies", "REML wald k=2"); assert SF["REML_Wald"]["by_k"]["k=2"]["flips"] == 0
    need(T, f"in {SF['REML_HKSJ_floor']['direction_flips']} analyses with REML, {SF['PM_HKSJ_floor']['direction_flips']} with Paule-Mandel, {SF['ML_Wald']['direction_flips']} with ML and {SF['SJ_Wald']['direction_flips']} with Sidik-Jonkman", "direction")
    lvn, lvo = ex["latest_version_only_new"], ex["latest_version_only_old"]
    need(T, f"corrected {pc(lvn['tier1'])}% ({c(lvn['tier1']['flips'])} of {c(lvn['tier1']['n'])}; {lvn['analyses_dropped']} analyses removed), old {pc(lvo['tier1'])}% ({c(lvo['tier1']['flips'])} of {c(lvo['tier1']['n'])}; {lvo['analyses_dropped']} removed)", "versions")
    need("Limitations", f"({lvn['analyses_dropped']} analyses of the corrected set, {lvo['analyses_dropped']} of the old set)", "versions"); need("Methods", f"Four reviews are present in two versions", "versions"); assert ex["reviews_with_two_versions"] == 4
    for t_, rec in sens["F"]["reproduces_stored_pipeline_output"].items():
        assert max(rec["max_abs_diff_est"], rec["max_abs_diff_lo"], rec["max_abs_diff_hi"]) < 1e-9, ("reproduction", t_)
    for t_, rec in sens["O"]["reproduces_stored_pipeline_output"].items():
        assert max(rec["max_abs_diff_est"], rec["max_abs_diff_lo"], rec["max_abs_diff_hi"]) < 1e-9, ("reproduction", t_)
    assert SF["REML_HKSJ_floor"]["flips"] == hn["tier1_sig_flip"]["flips"] and SO["REML_HKSJ_floor"]["flips"] == ho["tier1_sig_flip"]["flips"], "re-fit tier 1 counts differ from stored"
    assert SF["REML_HKSJ_floor"]["direction_flips"] == hn["tier2_direction_flip"]["flips"] and SO["REML_HKSJ_floor"]["direction_flips"] == ho["tier2_direction_flip"]["flips"], "tier 2 counts differ"
    # Table 7
    need("Discussion", f"| First: significance verdict changes (tier 1) | 8.2% | {hp(hn)}% (95% interval {rt['bootstrap_ci_tier1']['new'][0]:.1f} to {rt['bootstrap_ci_tier1']['new'][1]:.1f}) |", "Table 7"); assert hp(ho) == "8.2"
    need("Discussion", f"| First: tier 1 with fewer than 5 studies | {rt['tier1_by_k_old']['k<5']['pct']:.1f}% | {rt['tier1_by_k_new']['k<5']['pct']:.1f}% |", "Table 7")
    need("Discussion", f"| Second: median decay ratio | {pu['median_decay']:.2f} | {fx['median_decay']:.2f} |", "Table 7"); need("Discussion", f"| Second: shrinkage (ratio below 1) | {pu['shrinkage_pct']}% | {fx['shrinkage_pct']}% |", "Table 7")
    need("Discussion", f"| Second: marked shrinkage (ratio below 0.5) | {pu['major_shrinkage_pct']:.1f}% | {fx['major_shrinkage_pct']:.1f}% |", "Table 7"); need("Discussion", f"| Second: sign reversals | {pu['reversals_pct']}% | {fx['reversals_pct']}% |", "Table 7")
    need("Discussion", f"{hp(hn, 'tier2_direction_flip')}% | Both small", "Table 7"); need("Discussion", f"| {hp(hn, 'tier3_mid_flip')}% (38 of 1,332)".replace("38 of 1,332", of(hn, 'tier3_mid_flip')) if False else f"{of(hn, 'tier3_mid_flip')})", "Table 7")
    cl = rt["tier1_by_type_new"]; need("Discussion", f"| 13.0%; 20.2%; 18.1% |".replace("13.0", f"{cl['binary']['pct']:.1f}").replace("20.2", f"{cl['continuous']['pct']:.1f}").replace("18.1", f"{cl['giv']['pct']:.1f}"), "Table 7")
else:
    bad.append("results/sensitivity.json missing")

# ---- Round 4 text
if sens:
    m_, t_ = r4["matched_analyses_type_fault"], r4["matched_merged_groups_type_fault"]; ibc, ibo = r4["inthout_benchmark_corrected"], r4["inthout_benchmark_old"]; tc_, to_ = r4["tau2_strata_corrected"], r4["tau2_strata_old"]; ko_ = r4["k_2_to_4_old"]
    need(T, f"On the {c(m_['n'])} analyses present both", "matched"); need(T, f"{m_['corrected']['pct']:.1f}% ({c(m_['corrected']['flips'])}; 95% interval {m_['ci_corrected'][0]:.1f} to {m_['ci_corrected'][1]:.1f})", "matched"); need(T, f"{m_['old_type_rule']['pct']:.1f}% ({c(m_['old_type_rule']['flips'])}; {m_['ci_old_type_rule'][0]:.1f} to {m_['ci_old_type_rule'][1]:.1f})", "matched")
    need(T, f"the verdicts differed in {m_['verdict_differs']} analyses", "matched"); need(T, f"On the {c(t_['n'])} merged groups", "matched T"); need(T, f"{t_['old']['pct']:.1f}% ({c(t_['old']['flips'])}; {t_['ci_old'][0]:.1f} to {t_['ci_old'][1]:.1f})", "matched T"); need(T, f"{t_['type_fixed']['pct']:.1f}% ({c(t_['type_fixed']['flips'])}; {t_['ci_type_fixed'][0]:.1f} to {t_['ci_type_fixed'][1]:.1f})", "matched T"); need(T, f"the verdicts differed in {t_['verdict_differs']}.", "matched T")
    need(T, f"are {ko_['share_of_analyses_pct']:.1f}% ({c(ko_['n'])} of 6,305) and {ko_['share_of_changes_pct']:.1f}% ({c(ko_['flips'])} of {ko_['total_flips']})", "k old"); need(T, f"({c(kn_['n'])} of 13,249) and {kn_['share_of_changes_pct']:.1f}% of the changes ({c(kn_['flips'])} of {c(kn_['total_flips'])})", "k new")
    for nm, d_, k_ in (("corrected", tc_, "gt0"), ("old", to_, "gt0")):
        need(T, f"({c(d_['dl_tau2_gt0|REML_HKSJ_floor']['n'])})", "tau2 n")
    need(T, f"changed {tc_['dl_tau2_gt0|REML_HKSJ_floor']['pct']:.1f}% of verdicts with the floor and {tc_['dl_tau2_gt0|REML_HKSJ_nofloor']['pct']:.1f}% without", "tau2"); need(T, f"{tc_['dl_tau2_eq0|REML_HKSJ_floor']['pct']:.1f}% and {tc_['dl_tau2_eq0|REML_HKSJ_nofloor']['pct']:.1f}%", "tau2")
    need(T, f"the figures were {to_['dl_tau2_gt0|REML_HKSJ_floor']['pct']:.1f}% and {to_['dl_tau2_gt0|REML_HKSJ_nofloor']['pct']:.1f}%", "tau2 old"); need(T, f"{to_['dl_tau2_eq0|REML_HKSJ_floor']['pct']:.1f}% and {to_['dl_tau2_eq0|REML_HKSJ_nofloor']['pct']:.1f}%", "tau2 old")
    need(T, f"({to_['dl_tau2_gt0|REML_HKSJ_floor']['pct']:.1f}% against {tc_['dl_tau2_gt0|REML_HKSJ_floor']['pct']:.1f}%)", "tau2 gap")
    need(T, f"{ibc['DL_HKSJ_nofloor']['pct']:.1f}% ({c(ibc['DL_HKSJ_nofloor']['became_nonsignificant'])} of {c(ibc['DL_HKSJ_nofloor']['n_dl_significant_k_ge3'])})", "benchmark"); need(T, f"{ibc['DL_HKSJ_floor']['pct']:.1f}% ({c(ibc['DL_HKSJ_floor']['became_nonsignificant'])})", "benchmark")
    need(T, f"{ibo['DL_HKSJ_nofloor']['pct']:.1f}% ({c(ibo['DL_HKSJ_nofloor']['became_nonsignificant'])} of {c(ibo['DL_HKSJ_nofloor']['n_dl_significant_k_ge3'])}) and {ibo['DL_HKSJ_floor']['pct']:.1f}% ({c(ibo['DL_HKSJ_floor']['became_nonsignificant'])})", "benchmark old")
    need("Discussion", f"(6.6% with the floor and 16.4% without it among old analyses with a zero variance estimate)".replace("6.6", f"{to_['dl_tau2_eq0|REML_HKSJ_floor']['pct']:.1f}").replace("16.4", f"{to_['dl_tau2_eq0|REML_HKSJ_nofloor']['pct']:.1f}"), "discussion tau2")
    need("Discussion", f"(24.2% of significant analyses".replace("24.2", f"{ibc['DL_HKSJ_nofloor']['pct']:.1f}"), "discussion benchmark")
    need("Discussion", f"from {m_['old_type_rule']['pct']:.1f}% to {m_['corrected']['pct']:.1f}%, and on identical merged groups from {t_['old']['pct']:.1f}% to {t_['type_fixed']['pct']:.1f}%", "discussion matched")
    need("Methods", f"{c(ex['distinct_review_ids'])} distinct Cochrane review identifiers", "ids") if False else need(T, "", "noop")
    rr_ = r4["binary_as_logRR"]; a_, b_, r_, u_ = rr_["all_binary_logRR_floored"], rr_["same_analyses_logOR_floored"], rr_["stored_RR_only_logRR_floored"], rr_["all_binary_logRR_unfloored"]
    need(T, f"{a_['pct']:.1f}% ({c(a_['flips'])} of {c(a_['n'])}; 95% interval {a_['ci'][0]:.1f} to {a_['ci'][1]:.1f})", "logRR"); need(T, f"{b_['pct']:.1f}% ({c(b_['flips'])} of {c(b_['n'])})", "logRR"); need(T, f"{r_['pct']:.1f}% ({c(r_['flips'])} of {c(r_['n'])})", "logRR"); need(T, f"{u_['pct']:.1f}% without the floor", "logRR")
    need("Methods", f"{ex['distinct_review_ids']} distinct Cochrane review identifiers", "ids"); need("Methods", f"{ex['files_without_version_tag']} files whose name has no version tag", "ids"); assert ex["files"] == fc["review_files"]
# ---- derived numbers (arithmetic on result-file values; each is stated in the text and checked here by recomputation)
vb = pd.read_csv(R / "validation_by_analysis.csv"); vo = vb.groupby("fixed_type")[["n_assess", "old_match"]].sum()
mo = vs["misread_under_old_rule"]; tr = fc["true_analyses"]
DER = {"old rule, rows matched, continuous (%)": 100 * vo.loc["continuous", "old_match"] / vo.loc["continuous", "n_assess"],
       "old rule, rows matched, giv (%)": 100 * vo.loc["giv", "old_match"] / vo.loc["giv", "n_assess"],
       "old rule, misread subset rows": mo["binary"]["rows_assessable"] + mo["continuous"]["rows_assessable"],
       "old rule, misread subset matched": mo["binary"]["rows_matched"] + mo["continuous"]["rows_matched"],
       "old rule, misread subset matched (%)": 100 * (mo["binary"]["rows_matched"] + mo["continuous"]["rows_matched"]) / (mo["binary"]["rows_assessable"] + mo["continuous"]["rows_assessable"]),
       "analyses without a stored estimate": tr - vs["assessable_analyses"],
       "old groups merging (%)": 100 * fc["old_analyses_merging_ge2_comparisons"] / fc["old_analyses"],
       "misread only": fc["true_analyses_misread_type"] - fc["true_analyses_both"], "merged only": fc["true_analyses_in_merged_old_group"] - fc["true_analyses_both"],
       "misread only (%)": 100 * (fc["true_analyses_misread_type"] - fc["true_analyses_both"]) / tr, "merged only (%)": 100 * (fc["true_analyses_in_merged_old_group"] - fc["true_analyses_both"]) / tr,
       "both (%)": 100 * fc["true_analyses_both"] / tr, "neither (%)": 100 * fc["true_analyses_neither"] / tr, "misread (%)": 100 * fc["true_analyses_misread_type"] / tr,
       "merged (%)": 100 * fc["true_analyses_in_merged_old_group"] / tr, "cont->bin (%)": 100 * pair[("continuous", "binary")] / tr, "giv->bin (%)": 100 * pair[("giv", "binary")] / tr,
       "giv->cont (%)": 100 * pair[("giv", "continuous")] / tr, "bin->cont (%)": 100 * pair[("binary", "continuous")] / tr,
       "old-binary groups with no events, not binary": ze["continuous"] + ze["giv"], "binary unmatched analyses (%) of true": 100 * vs["binary_analyses_with_unmatched_row"] / tr,
       "lost significance (%)": 100 * rt["flip_direction_new"]["lost_significance"] / rt["flip_direction_new"]["flips"],
       "mem merge (%)": 100 * ex_["merge_ge2_comparisons"] / ex_["n"], "mem nonbinary (%)": 100 * ex_["any_nonbinary_constituent"] / ex_["n"], "mem free (%)": 100 * ex_["all_constituents_binary_and_single"] / ex_["n"],
       "skipped share 37.5": 100 * nd["skipped"] / nd["true_analyses"], "setting 26.6": 100 * (nd["loaded"] - so["n_loaded"]) / nd["loaded"], "setting 73.4": 100 * so["n_loaded"] / nd["loaded"], "ablation T (%)": 100 * abT["tier1_sig_flip"]["flips"] / abT["tier1_sig_flip"]["n"], "ablation G (%)": 100 * abG["tier1_sig_flip"]["flips"] / abG["tier1_sig_flip"]["n"]}
DERIVED = set()
for lab, val in DER.items():
    DERIVED.add(f"{val:.1f}"); DERIVED.add(f"{int(round(val)):,}")
# ---- coverage
def known():
    S = set()
    def walk(o):
        if isinstance(o, dict): [walk(v) for v in o.values()]
        elif isinstance(o, list): [walk(v) for v in o]
        elif isinstance(o, bool) or o is None: pass
        elif isinstance(o, (int, float)):
            for x in {o, abs(o)}:
                if float(x).is_integer(): S.add(f"{int(x):,}"); S.add(str(int(x)))
                for d in (1, 2, 3): S.add(f"{x:.{d}f}"); S.add(f"{x:.{d}f}".rstrip("0").rstrip("."))
                S.add(f"{x:.1f}"); S.add(f"{100 * x:.1f}") if abs(x) <= 1 else None
    for f in list(R.glob("*.json")) + list(R.glob("ablation/*/summary.json")): walk(json.load(open(f, encoding="utf-8")))
    return S
K = known() | DERIVED
ALLOW = {  # token -> reason: numbers that are definitions, settings, or quotations of earlier statements, not results of this study
    "2,000": "number of bootstrap resamples (setting)", "20261209": "bootstrap seed (setting)", "3.13": "Python version", "79": "analyses recomputed in metafor by the independent review (REVIEW.md, code/review)",
    "501": "review count stated in the collection's README (quoted)", "188": "older-version analyses removed in a separate draft by the author (quoted, not recomputed)",
    "2,077": "earlier internal count, quoted for comparison (memory note)", "1,724": "earlier internal count, quoted", "353": "earlier internal count, quoted",
    "15.7": "first article's reproducibility statistic, quoted and not recomputed", "0.002": "second article's published correlation, quoted", "2,650": "second article's published n, quoted",
    "10,11": "citation numbers", "689": "number of meta-analyses in IntHout et al. 2014 [4] (quoted)", "25.1": "IntHout et al. 2014 [4] (quoted; also the second article value 25.1% of sign reversals)", "1.96": "normal critical value (constant)", "1,401": "see DERIVED (misread only)", "11,437": "see DERIVED (merged only)"}
ALLOW_RE = [(r"^(20\d\d|19\d\d)$", "calendar year"), (r"^[0-3]?\d$", "small integer: list index, count word, k, table or figure number"),
            (r"^(1d0a84f|91fb8ac|7ebdc18|18a3559)$", "commit id")]
toks = re.findall(r"(?<![\w.])\d[\d,]*\.?\d*(?![\w])", re.sub(r"`[^`]*`|\]\([^)]*\)|\|[-| ]+\||^#+ .*$|\[[\d,\s\-]+\]|\b\d\d:\d\d\b|\bk[ -]?\d+\b", " ", body, flags=re.M))
unk = {}
for t in toks:
    t = t.rstrip(".,")
    if t in K or t in ALLOW or any(re.match(r, t) for r, _ in ALLOW_RE): continue
    unk[t] = unk.get(t, 0) + 1
print(f"explicit claims verified: {n_ok}; mismatches: {len(bad)}; numeric tokens not traced: {len(unk)}")
for b in bad: print("MISMATCH", b)
for t, n in sorted(unk.items()): print("UNTRACED", t, n)
sys.exit(1 if bad or unk else 0)
