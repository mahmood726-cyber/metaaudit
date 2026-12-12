"""Figures (PNG, 300 dpi) from results/*.json and results/*.csv. Colour-blind-safe palette (Okabe-Ito)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from common import req
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = Path(__file__).parent.parent / "results"; F = Path(__file__).parent.parent / "figures"; F.mkdir(exist_ok=True)
C = dict(blue="#0072B2", orange="#E69F00", green="#009E73", verm="#D55E00", grey="#999999", sky="#56B4E9")
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 100})
def wilson(f, n, z=1.96):
    p = f / n; d = 1 + z**2 / n; c = (p + z**2 / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / d
    return 100 * (c - h), 100 * (c + h)
fc = json.load(open(R / "fault_counts.json")); rt = json.load(open(R / "reanalysis_tables.json")); vs = json.load(open(R / "validation_summary.json"))

# Fig 1: fate of the 21,288 analyses under the old loader
A = pd.read_csv(R / "true_analyses_fault_flags.csv")
A["cls"] = np.select([A.merged_in_old & A.type_misread_in_old, A.merged_in_old, A.type_misread_in_old], ["Both faults", "Merged only", "Type misread only"], "Neither fault")
order = ["Neither fault", "Type misread only", "Merged only", "Both faults"]; cols = [C["grey"], C["orange"], C["sky"], C["verm"]]
cnt = A.cls.value_counts().reindex(order)
fig, ax = plt.subplots(1, 2, figsize=(7.5, 3.2), gridspec_kw=dict(width_ratios=[1.1, 1]))
ax[0].barh(order[::-1], cnt[::-1], color=cols[::-1])
for i, v in enumerate(cnt[::-1]): ax[0].text(v + 150, i, f"{v:,} ({100*v/len(A):.1f}%)", va="center", fontsize=8)
ax[0].set_xlim(0, 11500); ax[0].set_xlabel("Analyses (of 21,288)"); ax[0].set_title("A. Fault touching each analysis", fontsize=9, loc="left")
pair = A[A.type_misread_in_old].groupby(["fixed_type", "old_type"]).size()
lab = [f"{a} read as {b}" for (a, b) in pair.index]
ax[1].barh(lab, pair.values, color=C["blue"])
for i, v in enumerate(pair.values): ax[1].text(v + 80, i, f"{v:,}", va="center", fontsize=8)
ax[1].set_xlim(0, 7800); ax[1].set_xlabel("Analyses"); ax[1].set_title("B. Type misreads (old rule)", fontsize=9, loc="left")
fig.tight_layout(); fig.savefig(F / "figure1_faults.png", dpi=300); plt.close(fig)

# Fig 2: validation against Cochrane's own study estimates
fig, ax = plt.subplots(figsize=(5.2, 3.2)); types = ["binary", "continuous", "giv"]; w = .38
fx = [vs["fixed_rule_by_type"][t]["row_match_pct"] for t in types]
mis = vs["misread_under_old_rule"]; tot_old = vs["all_under_old_rule"]["row_match_pct"]
# old rule on all rows, by TRUE type: need per-type; read from csv
V = pd.read_csv(R / "validation_by_analysis.csv"); old = [100 * V[V.fixed_type == t].old_match.sum() / V[V.fixed_type == t].n_assess.sum() for t in types]
x = np.arange(3); ax.bar(x - w/2, old, w, color=C["verm"], label="Old rule"); ax.bar(x + w/2, fx, w, color=C["blue"], label="Fixed rule")
for i in range(3): ax.text(x[i] - w/2, old[i] + 1, f"{old[i]:.1f}", ha="center", fontsize=8); ax.text(x[i] + w/2, fx[i] + 1, f"{fx[i]:.1f}", ha="center", fontsize=8)
ax.set_xticks(x); ax.set_xticklabels(["Binary", "Continuous", "Generic inverse\nvariance"]); ax.set_ylim(0, 112); ax.set_ylabel("Study rows reproducing Cochrane's\nstored estimate (%)"); ax.legend(frameon=False, loc="lower right", fontsize=8)
ax.set_xlabel("True data type (by the fixed rule)"); fig.tight_layout(); fig.savefig(F / "figure2_validation.png", dpi=300); plt.close(fig)

# Fig 3: tier-1 flip rate original vs corrected run by data type and k
fig, ax = plt.subplots(1, 2, figsize=(7.5, 3.2), sharey=True)
def panel(a, keys, labels, old, new, title):
    x = np.arange(len(keys)); 
    for off, d, col, nm in ((-.19, old, C["verm"], "Original run (old loader)"), (.19, new, C["blue"], "Corrected")):
        p = [100 * d[k]["flips"] / d[k]["n"] for k in keys]; ci = np.array([wilson(d[k]["flips"], d[k]["n"]) for k in keys])
        a.bar(x + off, p, .36, color=col, label=nm); a.errorbar(x + off, p, yerr=[np.array(p) - ci[:, 0], ci[:, 1] - np.array(p)], fmt="none", ecolor="black", lw=.8, capsize=2)
    a.set_xticks(x); a.set_xticklabels(labels); a.set_title(title, fontsize=9, loc="left")
panel(ax[0], ["binary", "continuous", "giv"], ["Binary", "Continuous", "GIV"], rt["tier1_by_type_old"], rt["tier1_by_type_new"], "A. By data type")
panel(ax[1], ["k<5", "5-9", "10-19", "20+"], ["k<5", "5-9", "10-19", "20+"], rt["tier1_by_k_old"], rt["tier1_by_k_new"], "B. By number of studies")
ax[0].set_ylabel("Significance verdict changes (%)"); ax[1].legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig(F / "figure3_flip_rates.png", dpi=300); plt.close(fig)

# Fig 4: ablation (if available) + headline
ab = {}
for v in ("T", "G"):
    p = R / "ablation" / v / "summary.json"
    if p.exists(): ab[v] = json.load(open(p))["tier1_sig_flip"]
bars = [("Original run\n(both faults)", rt["headline_old"]["tier1_sig_flip"], C["verm"])]
if "T" in ab: bars.append(("Type rule\nfixed only", ab["T"], C["orange"]))
if "G" in ab: bars.append(("Grouping\nfixed only", ab["G"], C["sky"]))
bars.append(("Corrected\n(both fixed)", rt["headline_new"]["tier1_sig_flip"], C["blue"]))
fig, ax = plt.subplots(figsize=(5.2, 3.2))
for i, (l, d, c) in enumerate(bars):
    p = 100 * d["flips"] / d["n"]; lo, hi = wilson(d["flips"], d["n"]); ax.bar(i, p, color=c); ax.errorbar(i, p, yerr=[[p - lo], [hi - p]], fmt="none", ecolor="black", capsize=3, lw=.8)
    ax.text(i, hi + .6, f"{p:.1f}%\n({d['flips']:,}/{d['n']:,})", ha="center", fontsize=8)
ax.set_xticks(range(len(bars))); ax.set_xticklabels([b[0] for b in bars]); ax.set_ylim(0, 24); ax.set_ylabel("Significance verdict changes (%)")
fig.tight_layout(); fig.savefig(F / "figure4_ablation.png", dpi=300); plt.close(fig)

# Fig 5: MEM decay ratio distribution, original vs corrected
mp = R / "mem_decay_fixed.csv"
if mp.exists() and (R / "mem_recompute.json").exists():
    m = json.load(open(R / "mem_recompute.json")); 
    pub = pd.read_csv(req("MEM_DATA") / "mem_decay_full.csv"); fxd = pd.read_csv(mp)
    rev = set(pub.review.str.replace(".rds", ".rda", regex=False)); fxd = fxd[fxd.review.isin(rev)]
    fig, ax = plt.subplots(figsize=(5.2, 3.2))
    for d, col, nm in ((pub, C["verm"], "Original run"), (fxd, C["blue"], "Corrected")):
        v = np.sort(pd.to_numeric(d.decay_ratio, errors="coerce").dropna().to_numpy()); v = v[v <= 10]
        ax.plot(v, np.arange(1, len(v) + 1) / len(v), color=col, label=f"{nm} (n={len(v):,}; median {np.median(v):.2f})")
    ax.axvline(1, color=C["grey"], lw=.8, ls=":"); ax.set_xlim(0, 4); ax.set_xlabel("Decay ratio (|final| / |early| cumulative effect)"); ax.set_ylabel("Cumulative proportion"); ax.legend(frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout(); fig.savefig(F / "figure5_mem_decay.png", dpi=300); plt.close(fig)
print("figures written", sorted(p.name for p in F.glob("*.png")))
