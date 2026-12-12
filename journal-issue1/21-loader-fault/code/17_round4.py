"""Round 4 analyses answering the independent review R3 (all from committed results; no pooling except where noted).
(a) matched-unit comparisons: type fault on identical analyses (variant G vs corrected) and on identical merged groups (old vs variant T);
(b) mechanism test: tier-1 change among analyses with DerSimonian-Laird tau2 > 0 versus = 0, floored and unfloored, old and corrected;
(c) share of analyses and of changes at k = 2 to 4; (d) log risk ratio re-expression of binary analyses (when sens_RR.csv.gz exists).
Writes results/round4.json.  Usage: python 17_round4.py"""
import json
from pathlib import Path
import numpy as np, pandas as pd
P = Path(__file__).resolve().parent.parent; R = P / "results"; out = {}
def rate(f): f = pd.Series(f).astype(bool); return dict(n=int(len(f)), flips=int(f.sum()), pct=round(100 * float(f.mean()), 2))
def boot(rev, f, B=2000, seed=20261209):
    g = pd.DataFrame({"r": np.asarray(rev), "f": np.asarray(f).astype(int)}).groupby("r").f.agg(["sum", "count"]).to_numpy(); rng = np.random.default_rng(seed)
    i = rng.integers(0, len(g), (B, len(g))); s = g[i, 0].sum(1) / g[i, 1].sum(1); return [round(100 * float(np.percentile(s, 2.5)), 1), round(100 * float(np.percentile(s, 97.5)), 1)]
fn = pd.read_csv(R / "new_flips_annotated.csv"); fn = fn[fn.reason_code.isna()]
G = pd.read_parquet(R / "ablation/G/flips.parquet"); G = G[G.reason_code.fillna("") == ""]
T = pd.read_parquet(R / "ablation/T/flips.parquet"); T = T[T.reason_code.fillna("") == ""]; T["ma_id"] = T.ma_id.str.replace(r"__G\d+A", "__A", regex=True)   # variant T keeps the old grouping; map ids to the old ids
fo = pd.read_csv(R / "old_flips_annotated.csv"); fo = fo[fo.reason_code.isna()]
# (a1) identical analyses: corrected loader vs grouping fixed + old type rule (G)
ids = sorted(set(fn.ma_id) & set(G.ma_id)); a = fn.set_index("ma_id").loc[ids].tier1_sig_flip.astype(bool); b = G.set_index("ma_id").loc[ids].tier1_sig_flip.astype(bool)
rv = pd.Series(ids).str.split("__").str[0].to_numpy()
out["matched_analyses_type_fault"] = dict(units="same analyses (correct grouping); data type rule only differs", n=len(ids), corrected=rate(a), old_type_rule=rate(b), ci_corrected=boot(rv, a), ci_old_type_rule=boot(rv, b),
    verdict_differs=int((a != b).sum()))
# (a2) identical merged groups: old loader vs type fixed (T)
ids2 = sorted(set(fo.ma_id) & set(T.ma_id)); a2 = T.set_index("ma_id").loc[ids2].tier1_sig_flip.astype(bool); b2 = fo.set_index("ma_id").loc[ids2].tier1_sig_flip.astype(bool)
rv2 = pd.Series(ids2).str.split("__").str[0].to_numpy()
out["matched_merged_groups_type_fault"] = dict(units="same merged groups (old grouping); data type rule only differs", n=len(ids2), type_fixed=rate(a2), old=rate(b2), ci_type_fixed=boot(rv2, a2), ci_old=boot(rv2, b2), verdict_differs=int((a2 != b2).sum()))
# (c) k strata
for nm, f in (("new", fn), ("old", fo)):
    k = f.kbin == "k<5"; out[f"k_2_to_4_{nm}"] = dict(share_of_analyses_pct=round(100 * float(k.mean()), 1), share_of_changes_pct=round(100 * float(f.tier1_sig_flip[k].sum() / f.tier1_sig_flip.sum()), 1), n=int(k.sum()), flips=int(f.tier1_sig_flip[k].sum()), total_flips=int(f.tier1_sig_flip.sum()))
# (b) tau2 stratification (corrected 'F' and old 'O' refits)
for tag in "FO":
    S = pd.read_csv(R / "sensitivity" / f"sens_{tag}.csv.gz"); W = {c: S.pivot(index="ma_id", columns="variant", values=c) for c in ("lo", "hi", "tau2")}
    sig = lambda v: (W["lo"][v] > 0) | (W["hi"][v] < 0); res = {}
    for stratum, m in (("dl_tau2_gt0", W["tau2"]["DL_Wald"] > 0), ("dl_tau2_eq0", W["tau2"]["DL_Wald"] == 0)):
        for v in ("REML_HKSJ_floor", "REML_HKSJ_nofloor"):
            ok = m & W["lo"][v].notna(); res[f"{stratum}|{v}"] = rate((sig(v) != sig("DL_Wald"))[ok])
        res[f"{stratum}|n_analyses"] = int(m.sum())
    out[f"tau2_strata_{'corrected' if tag == 'F' else 'old'}"] = res
# (e) benchmark: share of DL-Wald-significant analyses (k >= 3) that are non-significant under HKSJ (IntHout 2014: 25.1% of 689, k >= 3, DL vs HKSJ)
for tag in "FO":
    S = pd.read_csv(R / "sensitivity" / f"sens_{tag}.csv.gz"); W = {c: S.pivot(index="ma_id", columns="variant", values=c) for c in ("lo", "hi", "k")}
    sig = lambda v: (W["lo"][v] > 0) | (W["hi"][v] < 0); res = {}
    for v in ("DL_HKSJ_floor", "DL_HKSJ_nofloor", "REML_HKSJ_floor", "REML_HKSJ_nofloor"):
        m = sig("DL_Wald") & (W["k"]["DL_Wald"] >= 3) & W["lo"][v].notna(); res[v] = dict(n_dl_significant_k_ge3=int(m.sum()), became_nonsignificant=int((~sig(v))[m].sum()), pct=round(100 * float((~sig(v))[m].mean()), 1))
    out[f"inthout_benchmark_{'corrected' if tag == 'F' else 'old'}"] = res
# (f) unfloored HKSJ standard error narrower than the Wald standard error at the same REML variance; headline interval to 2 decimals
for tag in "FO":
    S = pd.read_csv(R / "sensitivity" / f"sens_{tag}.csv.gz"); se = S.pivot(index="ma_id", columns="variant", values="se"); ok = se["REML_HKSJ_nofloor"].notna() & se["REML_Wald"].notna()
    out[f"hksj_narrower_than_wald_{'corrected' if tag == 'F' else 'old'}"] = dict(n=int(ok.sum()), narrower=int((se["REML_HKSJ_nofloor"] < se["REML_Wald"])[ok].sum()), pct=round(100 * float((se["REML_HKSJ_nofloor"] < se["REML_Wald"])[ok].mean()), 1))
def boot2(rev, f, B=2000, seed=20261209):
    g = pd.DataFrame({"r": np.asarray(rev), "f": np.asarray(f).astype(int)}).groupby("r").f.agg(["sum", "count"]).to_numpy(); rng = np.random.default_rng(seed)
    i = rng.integers(0, len(g), (B, len(g))); s = g[i, 0].sum(1) / g[i, 1].sum(1); return [round(100 * float(np.percentile(s, 2.5)), 2), round(100 * float(np.percentile(s, 97.5)), 2)]
out["headline_ci_2dp"] = boot2(fn.review, fn.tier1_sig_flip)
# (d) logRR
p = R / "sensitivity" / "sens_RR.csv.gz"
if p.exists():
    S = pd.read_csv(p); W = {c: S.pivot(index="ma_id", columns="variant", values=c) for c in ("lo", "hi")}
    sig = lambda v: (W["lo"][v] > 0) | (W["hi"][v] < 0); v = pd.read_csv(R / "validation_by_analysis.csv")
    v["ma_id"] = v.review + "__G" + v.group.astype(int).astype(str) + "A" + v.number.astype(int).astype(str); meas = v.set_index("ma_id").fixed_measure
    res = {}
    for fl, nm in (("REML_HKSJ_floor", "floored"), ("REML_HKSJ_nofloor", "unfloored")):
        ok = W["lo"][fl].notna(); f = (sig(fl) != sig("DL_Wald"))[ok]; res[f"all_binary_logRR_{nm}"] = rate(f); res[f"all_binary_logRR_{nm}"]["ci"] = boot(f.index.str.split("__").str[0], f)
        rr = f[meas.reindex(f.index) == "RR"]; res[f"stored_RR_only_logRR_{nm}"] = rate(rr)
        # same analyses, logOR as in the pipeline
        lo_ = fn.set_index("ma_id").tier1_sig_flip.astype(bool).reindex(f.index).dropna(); res[f"same_analyses_logOR_floored"] = rate(lo_) if nm == "floored" else res.get("same_analyses_logOR_floored")
    out["binary_as_logRR"] = res
json.dump(out, open(R / "round4.json", "w"), indent=1); print(json.dumps(out, indent=1))
