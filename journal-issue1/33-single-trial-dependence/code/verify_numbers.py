"""Check the manuscript and supplement against the result files. Exit 1 on any mismatch.

Three tests:
 1. every statement listed below, rebuilt from the result files, appears word for word;
 2. every row of Tables 1 and 2 is rebuilt from results.json and compared;
 3. every other number in both documents is either in a result file (at its printed precision) or in the
    short list of declared constants (protocol settings, software versions, dates, figures quoted from cited papers).
Test 3 catches a number with no source; only tests 1 and 2 catch a real number put in the wrong place.
Also: abstract length, protocol hash, no local paths or study-level columns in shippable files.
Usage: python code/verify_numbers.py"""
import json, re, sys, hashlib, csv
from pathlib import Path

PAPER = Path(__file__).resolve().parent.parent
R = PAPER / "results"
load = lambda n: json.load(open(R / n, encoding="utf-8"))
r, el, val, pil = load("results.json"), load("eligibility_counts.json"), load("validation_metafor.json"), load("pilot_calibration.json")
ph, ps, mf = load("posthoc.json"), load("planted_shifts.json"), load("data_manifest_summary.json")
dw = load("duplicates_weighting.json")
man = (PAPER / "manuscript.md").read_text(encoding="utf-8")
sup = (PAPER / "supplement.md").read_text(encoding="utf-8")
fail = []
M = "−"


def f(x, d=1):
    return f"{x:.{d}f}".replace("-", M)


def ci(c):
    return f"{f(c[0])} to {f(c[1])}"


def n(x):
    return f"{x:,}"


def need(text, doc=man, name="manuscript"):
    if text not in doc:
        fail.append(f"{name}: expected statement not found: {text}")


p, fl, dp, rc = r["primary"], r["flow"], r["exploratory_descriptive"], r["exploratory_room_for_chance"]
ad, lg, gain, ctl, ex = r["among_dependent"], r["largest_study_only"], r["nonsignificant_gain"], r["controls"], r["exploratory_controls"]
st, se = r["strata"], r["sensitivity"]
negd = [ctl[f"neg{i}"]["diff"] for i in range(1, 6)]
pc = pil["results"]["handbook"]
extreme = rc["n_E_0_to_5pct"] + rc["n_E_95_to_100pct"]

# 1. statements (abstract and text)
fx, sw, fe = ph["fixed_by_benchmark"], ph["interval_switch"], ph["first_eligible_per_review"]
held, k3 = sw["held_fixed"], sw["three_studies_tau2_positive"]
one = se["i_one_per_review"]
need(f"Of {n(el['eligible_analyses'])} eligible analyses from {el['eligible_reviews']} reviews, ")
a, o, cp, cc = dw["all_analyses"], dw["one_copy"], dw["copies"], dw["concentration"]
sh = st["largest_weight"]
need(f"2,187 from {fl['primary_reviews']} reviews were significant. Removing at least one study removed significance in {p['dependent']} ({f(p['O'])}%, 95% CI {ci(p['O_ci'])}).")
need(f"the proportion was {f(a['per_review']['pct'])}% ({ci(a['per_review']['ci'])}). Of the significant analyses, {cp['significant']} were exact copies within their review")
need(f"with one copy of each, the proportion was {o['primary']['dependent']} of {n(o['primary']['n'])} ({f(o['primary']['O'])}%, {ci(o['primary']['O_ci'])}; post hoc).")
need(f"Choosing one analysis per review before looking at significance gave {f(fe['pct'])}% (post hoc).")
need(f"Among all significant analyses, copies included, it was {f(st['studies']['3-4']['O'])}% with three or four studies and {f(st['studies']['20 or more']['O'])}% with 20 or more; {f(st['p_value']['0.01 to under 0.05']['O'])}% when p was 0.01 to under 0.05 and {f(st['p_value']['under 0.001']['O'])}% when p was under 0.001; and {f(sh['under 25%']['O'])}% when the largest study had under 25% of the weight and {f(sh['50% or more']['O'])}% when it had half or more.")
need(f"Of the eligible analyses, {n(cp['eligible'])} were exact copies of an earlier analysis in the same review ({cp['reviews_with_copies']} reviews had copies), leaving {n(cp['distinct'])} distinct ones. Among the significant analyses, {cp['significant']} ({f(100 * cp['significant'] / p['n'])}%) were copies, leaving {n(cp['significant_distinct'])}.")
need(f"ten reviews held {cc['top10_analyses']} ({f(cc['top10_pct_of_significant'])}%) of the significant analyses, one of them {cc['largest_review_analyses']}, and dependence was {f(cc['top10_dependent_pct'])}% in those ten and {f(cc['other_dependent_pct'])}% in the rest.")
need(f"{o['primary']['dependent']} of {n(o['primary']['n'])} were dependent ({f(o['primary']['O'])}%, {ci(o['primary']['O_ci'])}), and the average over reviews was {f(o['per_review']['pct'])}% ({ci(o['per_review']['ci'])}).")
moves = [abs(a["strata"][g][k]["O"] - o["strata"][g][k]["O"]) for g in a["strata"] for k in a["strata"][g]]
need(f"changed no stratum by more than {f(max(moves))} points")
for g in a["strata"]:
    for k in a["strata"][g]:
        if abs(a["strata"][g][k]["O"] - st[g][k]["O"]) > 1e-9:
            fail.append(f"stratum {g} {k} differs between scripts")
if abs(a["primary"]["O"] - p["O"]) > 1e-9 or cp["significant"] + cp["significant_distinct"] != p["n"]:
    fail.append("copy analysis inconsistent with the main result")
if 41 + 55 != 96 or round(100 * 96 / 132) != 73:  # reference 7, Table 2: (55-14) + (70-15) of 132
    fail.append("reference 7 arithmetic")
need(f"The simulation expected {f(p['E'])}% ({ci(p['E_ci'])}), and the difference was {f(p['diff'])} percentage points ({ci(p['diff_ci'])})")
for label, key in (("Eligible analyses", None),):
    need(f"| {label} | {n(a['eligible'])} | {n(o['eligible'])} |", sup, "supplement")
need(f"| Significant analyses | {n(a['primary']['n'])} | {n(o['primary']['n'])} |", sup, "supplement")
need(f"| Dependent, % | {f(a['primary']['O'])} | {f(o['primary']['O'])} |", sup, "supplement")
need(f"| Averaged over reviews, % | {f(a['per_review']['pct'])} | {f(o['per_review']['pct'])} |", sup, "supplement")
for label, key in (("Primary difference", "primary"), ("Non-significant gaining significance, difference", "nonsignificant"), ("Largest study only, difference", "largest")):
    need(f"| {label} | {f(a[key]['diff'])} ({ci(a[key]['diff_ci'])}) | {f(o[key]['diff'])} ({ci(o[key]['diff_ci'])}) |", sup, "supplement")
need(f"Of {n(cp['eligible'] + cp['distinct'])} eligible analyses, {n(cp['analyses_with_a_copy'])} had at least one twin; keeping the first of each set removed {n(cp['eligible'])}.", sup, "supplement")
need(f"observed dependence in significant synthetic analyses was {f(100 * pc['observed'])}%, the first benchmark gave {f(100 * pc['expected_conditional'])}% and the plug-in benchmark {f(100 * pc['expected_plugin'])}%")
need(f"All {n(val['fits_compared'])} fits gave the same significance classification")
need(f"Of {n(el['analyses_total'])} analyses, {el['excluded_rule1_not_latest_version']} belonged to older review versions, {n(el['excluded_rule4_fewer_than_3_usable_studies'])} had fewer than three usable studies and {n(el['excluded_rule5_repeated_study_label'])} had a repeated study label. The remaining {n(el['eligible_analyses'])} came from {el['eligible_reviews']} reviews: {n(el['eligible_by_type']['binary'])} binary, {n(el['eligible_by_type']['continuous'])} continuous and {el['eligible_by_type']['giv']} generic inverse-variance analyses.")
need(f"Their {n(el['eligible_study_results'])} study results reproduced the stored estimate in {n(el['eligible_study_results_matching_stored_estimate'])} cases ({f(100 * el['eligible_study_results_matching_stored_estimate'] / el['eligible_study_results'])}%).")
need(f"{n(fl['significant'])} analyses ({f(100 * fl['significant'] / el['eligible_analyses'])}%) from {fl['primary_reviews']} reviews were significant. They held {n(fl['primary_set_studies'])} study results, with a median of {fl['median_k']:.0f} studies (interquartile range {fl['k_iqr'][0]:.0f} to {fl['k_iqr'][1]:.0f}).")
need(f"removed significance in {p['dependent']} of {n(p['n'])} analyses ({f(p['O'])}%, 95% CI {ci(p['O_ci'])}).")
need(f"Among the {ad['n']} dependent analyses, removing the largest-weight study was enough in {ad['largest_is_critical']} ({f(ad['largest_is_critical_pct'])}%), and in {ad['only_one_study_critical']} ({f(ad['only_one_study_critical_pct'])}%) only one study's removal mattered. The latter are {f(dp['exactly_one_critical_pct_of_significant'])}% of all significant analyses.")
need(f"In {sw['dependent_only_through_switch']} of the {sw['dependent']} dependent analyses")
need(f"{held['dependent']} of {n(held['n'])} ({f(held['pct'])}%, 95% CI {ci(held['ci'])}) were dependent: {sw['dependent_to_not']} analyses ceased to be classed as dependent and {sw['not_to_dependent']} became so (post hoc).")
need(f"Those {k3['n']} are all the significant three-study analyses")
need(f"all {k3['dependent_held_fixed']} were. For three or four studies the proportion was {f(sw['held_fixed_3_or_4_studies']['pct'])}%")
if not (k3["dependent"] == 0 and k3["dependent_held_fixed"] == k3["n"] == sw["not_to_dependent"]):
    fail.append("claim about three-study analyses is false")
obs = [v["O"] for v in se.values()]
need(f"Across the {len(se)} pre-specified sensitivity analyses the proportion over analyses ranged from {f(min(obs))}% (at least five studies) to {f(max(obs))}%")
if (min(obs), max(obs)) != (se["j_k_5_or_more"]["O"], one["O"]):
    fail.append("range labels wrong")
need(f"(median {dp['one_per_review_median_k']:.0f} studies)")
need(f"{fe['n']} of {fe['reviews']} were significant, and {fe['dependent']} of these ({f(fe['pct'])}%, 95% CI {ci(fe['ci'])}) were dependent (post hoc).")
need(f"the five negative controls averaged {f(ctl['negative_mean_diff'])} points, although they should have been near zero. Neither control was informative.")
need(f"gave {f(ctl['pos']['diff'])} points ({ci(ctl['pos']['diff_ci'])}). This point estimate meets the protocol's criterion (above zero), but the interval includes zero")
if not ctl["pos"]["diff"] < min(negd):
    fail.append("claim 'positive control below every negative control' is false")
need(f"exactly 0 or 1 in {n(fx['fixed'])} analyses ({f(fx['fixed_pct'])}%), and the observed outcome matched it in all of them")
if fx["fixed_and_observed_matches"] != fx["fixed"]:
    fail.append("fixed outcomes do not all match")
need(f"gave differences from {f(ps['smallest_diff'])} to {f(ps['largest_diff'])} points, of either sign")
if not ps["smallest_diff"] < 0 < ps["largest_diff"]:
    fail.append("shift differences are not of either sign")
need(f"Of {n(gain['n'])} non-significant analyses, {n(gain['dependent'])} ({f(gain['O'])}%) became significant, in either direction, when some study was removed, against {f(gain['E'])}% expected (difference {f(gain['diff'])}, {ci(gain['diff_ci'])}).", sup, "supplement")
need(f"removed significance in {f(lg['O'])}% of significant analyses, against {f(lg['E'])}% expected (difference {f(lg['diff'])}, {ci(lg['diff_ci'])}).", sup, "supplement")
need(f"gave a higher proportion ({f(se['h_no_subgroups']['O'])}%)")
need(f"Of the {mf['distinct_dois']} DOIs, {mf['files_doi_registered']} were registered")
if mf["files"] != mf["files_with_doi"] or mf["files"] != mf["files_doi_names_review"] or mf["files"] != el["review_files"]:
    fail.append("manifest counts inconsistent")
if fl["significant_dropped_few_draws"] or fl["loo_fits_not_converged"] or fl["full_fits_not_converged"] or p["n"] != fl["significant"]:
    fail.append("supplement claims about draws or convergence are false")
if ad["reversals"] != 0:
    fail.append("reversal claim false")
met = sum(v["decision"] == "about as chance" for v in se.values())
if (met, len(se)) != (12, 13) or se["d_dl_wald"]["decision"] != "inconclusive":
    fail.append(f"sensitivity decisions: {met} of {len(se)}")
need("Twelve of 13 sensitivity analyses", sup, "supplement")
need(f"tau-squared was zero in {fl['tau2_zero']} analyses, and the HKSJ interval was used in {n(fl['hksj_used'])}", sup, "supplement")
need(f"| Median number of studies | {dp['median_k_dependent']:.0f} | {dp['median_k_not_dependent']:.0f} |", sup, "supplement")
need(f"| Median weight of the largest study, % | {f(dp['median_max_weight_pct_dependent'])} | {f(dp['median_max_weight_pct_not_dependent'])} |", sup, "supplement")
need(f"in {dp['two_or_more_critical']} analyses", sup, "supplement")
need(f"| Observed | {f(gain['diff'])} | {f(lg['diff'])} |", sup, "supplement")
need(f"| Negative controls, mean (range) | {f(ex['negative_mean_gain_diff'])} ({ci(ex['negative_gain_range'])}) | {f(ex['negative_mean_largest_diff'])} ({ci(ex['negative_largest_range'])}) |", sup, "supplement")
need(f"| Positive control | {f(ex['pos']['gain']['diff'])} ({ci(ex['pos']['gain']['diff_ci'])}) | {f(ex['pos']['largest_study_only']['diff'])} |", sup, "supplement")
need(f"numbered {n(dp['negative_controls_significant_range'][0])} to {n(dp['negative_controls_significant_range'][1])}", sup, "supplement")
b = rc["positive_control_between"]
need(f"the {b['n']} analyses whose benchmark probability was between 5% and 95%, the difference was {f(b['diff'])} points ({ci(b['diff_ci'])}). Under the fixed-effect model the positive control gave {f(ex['pos']['fixed']['diff'])} points.", sup, "supplement")
need(f"Of {sw['dependent']} dependent analyses, {sw['dependent_only_through_switch']} ({f(sw['dependent_only_through_switch_pct'])}%)", sup, "supplement")
need(f"Holding the full analysis's method fixed, {held['dependent']} of {n(held['n'])} were dependent: {sw['dependent_to_not']} changed from dependent to not and {sw['not_to_dependent']} from not to dependent.", sup, "supplement")
need(f"There were {k3['n']} significant three-study analyses with tau-squared above zero; {k3['dependent']} were dependent under the primary rule and {k3['dependent_held_fixed']} with the method held fixed.", sup, "supplement")
for key in ("handbook", "wald", "hksj", "dl_wald"):
    if val[f"{key}_state_disagreements"]:
        fail.append(f"validation disagreement {key}")


# 2. table rows
def row(label, x):
    return f"| {label} | {n(x['n'])} | {f(x['O'])} | {f(x['E'])} | {f(x['diff'])} ({ci(x['diff_ci'])}) |"


t1 = [("All", p), ("3 or 4 studies", st["studies"]["3-4"]), ("5 to 9 studies", st["studies"]["5-9"]),
      ("10 to 19 studies", st["studies"]["10-19"]), ("20 or more studies", st["studies"]["20 or more"]),
      ("p under 0.001", st["p_value"]["under 0.001"]), ("p 0.001 to under 0.01", st["p_value"]["0.001 to under 0.01"]),
      ("p 0.01 to under 0.05", st["p_value"]["0.01 to under 0.05"]), ("Largest weight under 25%", st["largest_weight"]["under 25%"]),
      ("Largest weight 25% to under 50%", st["largest_weight"]["25% to under 50%"]),
      ("Largest weight 50% or more", st["largest_weight"]["50% or more"]), ("Binary data", st["data_type"]["binary"]),
      ("Continuous data", st["data_type"]["continuous"]), ("Generic inverse variance", st["data_type"]["giv"])]
labels = dict(a_wald="Wald interval", b_hksj_always="HKSJ always", c_hksj_floored="HKSJ with variance floor",
              d_dl_wald="DerSimonian-Laird, Wald", e_fixed_effect="Fixed effect", **{"f_alpha_0.01": "Significance level 0.01",
              "g_alpha_0.10": "Significance level 0.10"}, h_no_subgroups="Analyses without subgroups",
              i_one_per_review="One significant analysis per review", j_k_5_or_more="Five or more studies",
              k_reviews_up_to_20_analyses="Reviews with up to 20 eligible analyses",
              l_with_repeated_labels="Repeated study labels included", m_all_estimates_reproduced="All stored estimates reproduced")
t2 = [(labels[k], v) for k, v in se.items()] + [("Plug-in benchmark (biased; comparison only)", r["plugin_benchmark"])]
t2 += [(f"Negative control {i}", ctl[f"neg{i}"]) for i in range(1, 6)] + [("Positive control", ctl["pos"])]
for label, x in t1 + t2:
    need(row(label, x), sup, "supplement")
keys = [None] + [(g, k) for g in ("studies", "p_value", "largest_weight", "data_type") for k in a["strata"][g]]
order = dict(zip(["All", "3 or 4 studies", "5 to 9 studies", "10 to 19 studies", "20 or more studies", "p under 0.001",
                  "p 0.001 to under 0.01", "p 0.01 to under 0.05", "Largest weight under 25%", "Largest weight 25% to under 50%",
                  "Largest weight 50% or more", "Binary data", "Continuous data", "Generic inverse variance"], keys))
for label, x in t1:  # main Table 1
    y = o["primary"] if order[label] is None else o["strata"][order[label][0]][order[label][1]]
    need(f"| {label} | {n(x['dependent'])}/{n(x['n'])} | {f(x['O'])} ({ci(x['O_ci'])}) | {n(y['dependent'])}/{n(y['n'])} | {f(y['O'])} ({ci(y['O_ci'])}) |")
need(f"| One copy of each analysis (post hoc) | {n(o['primary']['n'])} | {f(o['primary']['O'])} ({ci(o['primary']['O_ci'])}) |")
for k, x in se.items():  # main Table 2
    need(f"| {labels[k]} | {n(x['n'])} | {f(x['O'])} ({ci(x['O_ci'])}) |")
for label, x in (("Interval method held fixed (post hoc)", held), ("First eligible analysis per review (post hoc)", fe)):
    need(f"| {label} | {n(x['n'])} | {f(x['pct'])} ({ci(x['ci'])}) |")
for x in ps["rows"]:  # Table S1
    tag = " (positive control)" if x["target"] == "random" and x["shift"] == 3 else ""
    need(f"| {x['target']}{tag} | {x['shift']} | {n(x['n'])} | {f(x['O'])} | {f(x['E'])} | {f(x['diff'])} ({ci(x['diff_ci'])}) |", sup, "supplement")


# 3. every number has a source
def walk(o):
    if isinstance(o, dict):
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)
    elif isinstance(o, (int, float)) and not isinstance(o, bool):
        yield float(o)


values = []
for obj in (r, el, val, pil, ph, ps, mf, dw):
    values += list(walk(obj))
values += [100 * v for v in walk(pil)]
derived = [100 * el["eligible_study_results_matching_stored_estimate"] / el["eligible_study_results"],
           100 * fl["significant"] / el["eligible_analyses"], extreme, 100 * extreme / p["n"]]
derived += [100 * dw["copies"]["significant"] / p["n"], max(abs(dw["all_analyses"]["strata"][g][k]["O"] - dw["one_copy"]["strata"][g][k]["O"]) for g in dw["all_analyses"]["strata"] for k in dw["all_analyses"]["strata"][g])]
values += derived
# leave-one-out refit count (Methods): one refit per study of each eligible analysis, plus one full fit each
_pa = R / "per_analysis_results.csv"
if _pa.exists():
    _ks = [int(row["k"]) for row in csv.DictReader(open(_pa, encoding="utf-8"))]
    assert len(_ks) == el["eligible_analyses"] and sum(_ks) == el["eligible_study_results"], "refit count inconsistent"
    values += [sum(_ks), len(_ks) + sum(_ks)]
    need(f"giving {n(len(_ks))} full fits and {n(sum(_ks))} leave-one-out refits ({n(len(_ks) + sum(_ks))} fits in all)")
values += [-v for v in values]
CONSTANTS = {  # protocol settings, versions, dates, rounded words, and numbers quoted from cited papers
    "0", "0.001", "0.01", "0.04", "0.05", "0.10", "0.5", "1", "1.0", "1.5", "2", "3", "4", "5", "6", "8", "9", "10", "11", "12", "13",
    "14", "15", "18", "19", "20", "25", "30", "50", "60", "75", "81", "95", "100", "167", "403", "500", "595", "591",
    "906", "1,000", "21", "98", "96", "132", "73", "1,011", "2024", "2025",  # 1,011: ref 11; 2024, 2025: public data documentation
    "501",  # 501: quoted from the public documentation of the data collection
    "43", "41363177", "163", "47", "92", "28", "71", "358", "11.5", "30",  # refs 8 and 13, abstracts
     "16", "2,000", "6,000", "3,758", "29", "21", "4.6.0", "5.0.1", "1e-10", "2026", "2017", "2015", "18:11:58"}


def body(doc):
    doc = doc.split("## References")[0]
    doc = re.sub(r"10\.\d{4,}/\S+|public commit c9115b3", " ", doc)
    doc = re.sub(r"`[^`]*`", " ", doc)
    doc = re.sub(r"\[\d+(?:[–,-] ?\d+)*\]", " ", doc)  # citation numbers
    doc = re.sub(r"2607\.23174|A 2026 preprint|2026-12-12T18:11:58Z|12 and 17 December|12 December 2026|16 December 2026|17 December 2026|version 2\.0\.0|Claude Sonnet 5\.5|18:11:58|R 4\.6\.0|metafor 5\.0\.1|SHA-256", " ", doc)
    doc = re.sub(r"^#+ S\d+\.|\bS\d+\b|\bD\d\b|^\d+\. |Figure S?\d|Tables? S?\d(?: to S?\d| and S?\d)?", " ", doc, flags=re.M)
    return doc


checked = 0
for name, doc in (("manuscript", man), ("supplement", sup)):
    for m in re.finditer(r"(?<![\w.])(−?\d{1,3}(?:,\d{3})+|−?\d+(?:\.\d+)?)(?![\w]|\.\d)", body(doc)):
        tok = m.group(1)
        checked += 1
        if tok.lstrip(M) in CONSTANTS:
            continue
        num = float(tok.replace(",", "").replace(M, "-"))
        dec = len(tok.split(".")[1]) if "." in tok else 0
        if not any(abs(round(v, dec) - num) < 10 ** -(dec + 3) or abs(round(-v, dec) - num) < 10 ** -(dec + 3) for v in values):
            fail.append(f"{name}: number with no source: {tok} ...{body(doc)[max(0, m.start() - 60):m.end() + 20]!r}")

# other checks
abstract = man.split("## Abstract")[1].split("**Keywords:**")[0]
words = len([w for w in abstract.replace("**", "").split() if re.search(r"\w", w)])
if words > 350:
    fail.append(f"abstract has {words} words")
recorded = (PAPER / "PROTOCOL.sha256").read_text().split()[0]
if hashlib.sha256((PAPER / "PROTOCOL.md").read_bytes()).hexdigest() != recorded:
    fail.append("PROTOCOL.md does not match its recorded hash")
banned = re.compile(r"[A-Za-z]:[\\/](?:Users|Projects)|/c/(?:Users|Projects)|/home/\w")
shipped = [q for q in PAPER.rglob("*") if q.is_file() and "__pycache__" not in q.parts
           and q.suffix in {".md", ".py", ".R", ".json", ".csv", ".log", ".sha256"} and q.name != "verify_numbers.py"
           and not q.name.startswith(("PANEL_", "manuscript_pre_panel", "supplement_pre_panel"))]  # internal, not shipped
for q in shipped:
    if banned.search(q.read_text(encoding="utf-8", errors="replace")):
        fail.append(f"local path in {q.relative_to(PAPER)}")
if "@" in man or "@" in sup:
    fail.append("e-mail character in manuscript or supplement")
for q in R.glob("*.csv"):
    head = next(csv.reader(open(q, encoding="utf-8")))
    if {"Study", "y", "v", "yi", "vi", "Experimental.cases"} & set(head):
        fail.append(f"study-level columns in {q.name}")

print(f"statements and table rows checked; {checked} number tokens scanned; abstract {words} words; {len(shipped)} shippable files")
print(f"MISMATCHES: {len(fail)}")
for x in fail:
    print(" -", x)
sys.exit(1 if fail else 0)
