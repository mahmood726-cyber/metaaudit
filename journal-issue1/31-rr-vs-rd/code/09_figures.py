"""Figures 1-4 (file names follow the numbering in manuscript.md) from the saved results (per-analysis summaries only). Usage: python 09_figures.py"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
RES, FIG = HERE.parent / "results", HERE.parent / "figures"
FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.dpi": 600, "savefig.bbox": "tight"})
BLUE, ORANGE, GREY, GREEN = "#1f5a92", "#c2571a", "#8a8a8a", "#3a7d44"


def fig1():
    s = json.loads((RES / "mechanism.json").read_text(encoding="utf-8"))["attrition"]
    boxes = [("Binary analyses in the corpus", s["binary"]),
             ("At least 3 studies with usable counts and\ninformation on the risk ratio", s["k_ge3"]),
             ("Analysed: no subgroups and no study listed twice", s["primary"])]
    lost = [f"Excluded {s['binary'] - s['k_ge3']:,}\nfewer than 3 such studies",
            f"Excluded {s['k_ge3'] - s['primary']:,}\n{s['multi_sub']:,} with 2 or more subgroups\n{s['dup_only']:,} with a study listed twice"]
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    for y, (label, n) in zip([8.8, 5.0, 1.2], boxes):
        ax.text(3.0, y, f"{label}\nn = {n:,}", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.6", fc="white", ec=BLUE, lw=1.2))
    for y1, y2, text in [(8.0, 5.9, lost[0]), (4.1, 1.9, lost[1])]:
        ax.annotate("", xy=(3.0, y2), xytext=(3.0, y1), arrowprops=dict(arrowstyle="->", color="black"))
        mid = (y1 + y2) / 2
        ax.annotate("", xy=(6.0, mid), xytext=(3.0, mid), arrowprops=dict(arrowstyle="->", color=GREY))
        ax.text(6.15, mid, text, ha="left", va="center", color="#333333")
    fig.savefig(FIG / "fig1_flow.png"); plt.close(fig)


def signed_z(est, p):
    return np.sign(est) * norm.isf(p / 2)


def fig_scatter():
    d = pd.read_csv(RES / "primary_set.csv")
    panels = [("reml", "A. Random effects, inverse-variance (REML)"), ("mh", "B. Fixed effect, Mantel-Haenszel")]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.8), sharex=True, sharey=True)
    lim, z = 8, norm.isf(0.025)
    for ax, (tag, title) in zip(axes, panels):
        t = d.dropna(subset=[f"{tag}_RR_p", f"{tag}_RD_p"])
        x = signed_z(t[f"{tag}_RR_est"], t[f"{tag}_RR_p"]); y = signed_z(t[f"{tag}_RD_est"], t[f"{tag}_RD_p"])
        dis = (t[f"{tag}_RR_p"] < .05) != (t[f"{tag}_RD_p"] < .05)
        cx, cy = np.clip(x, -lim, lim), np.clip(y, -lim, lim)
        for v in (-z, z):
            ax.axvline(v, color=GREY, lw=0.6, ls="--"); ax.axhline(v, color=GREY, lw=0.6, ls="--")
        ax.scatter(cx[~dis], cy[~dis], s=4, c=BLUE, alpha=0.35, lw=0, label="same verdict", rasterized=True)
        ax.scatter(cx[dis], cy[dis], s=7, c=ORANGE, alpha=0.9, lw=0, label="one significant, one not", rasterized=True)
        ax.set_title(f"{title}\nverdicts differ in {dis.sum():,} of {len(t):,}", fontsize=8.5)
        ax.set_xlim(-lim - .3, lim + .3); ax.set_ylim(-lim - .3, lim + .3); ax.set_aspect("equal")
        ax.set_xlabel("z statistic, risk ratio")
    axes[0].set_ylabel("z statistic, risk difference")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=2, frameon=False, markerscale=2.5)
    fig.subplots_adjust(bottom=0.22, wspace=0.08)
    fig.savefig(FIG / "fig3_zscores.png"); plt.close(fig)


def fig_compare():
    y = pd.read_csv(RES / "posthoc_yardsticks.csv")
    order = list(y.comparison)
    fig, ax = plt.subplots(figsize=(7.0, 4.2))
    pos = np.arange(len(order))[::-1]
    for p, (_, r) in zip(pos, y.iterrows()):
        col = ORANGE if " vs RD" in r.comparison else BLUE
        ax.plot([100 * r.lo, 100 * r.hi], [p, p], color=col, lw=1.4)
        ax.plot(100 * r.est, p, "o", color=col, ms=5)
        ax.text(100 * r.hi + 0.3, p, f"{100 * r.est:.1f}%", va="center", fontsize=8)
    ax.set_yticks(pos); ax.set_yticklabels(order)
    ax.set_xlabel("Analyses in which one result is significant at 5% and the other is not (%)")
    ax.set_xlim(0, 100 * y.hi.max() + 2.5)
    fig.savefig(FIG / "fig4_comparisons.png"); plt.close(fig)


def fig_sim():
    d = pd.read_csv(RES / "sim_matched_by_ctrl_sd.csv")   # post hoc, signal-matched run (all analyses)
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    x = np.arange(len(d)); w = 0.2
    series = [("observed", "Observed", ORANGE), ("RRconst", "Simulated: one true risk ratio", BLUE),
              ("RDconst", "Simulated: one true risk difference", GREEN), ("null", "Simulated: no effect", GREY)]
    for i, (col, label, colour) in enumerate(series):
        bars = ax.bar(x + (i - 1.5) * w, 100 * d[col], w, label=label, color=colour)
        for b, v in zip(bars, d[col]):
            ax.text(b.get_x() + b.get_width() / 2, 100 * v + 0.15, f"{100 * v:.1f}", ha="center", fontsize=7)
    names = {"<=0.05": "0.05 or less", "0.05-0.10": "above 0.05 to 0.10", ">0.10": "above 0.10"}
    ax.set_xticks(x); ax.set_xticklabels([f"{names[c]}\n(n = {n})" for c, n in zip(d.cat, d.n_obs)])
    ax.set_xlabel("Standard deviation of control-group risk across the studies of an analysis")
    ax.set_ylabel("Significance verdicts differ (%)")
    ax.set_ylim(0, 100 * d[["observed", "RRconst", "RDconst", "null"]].to_numpy().max() * 1.45)
    ax.legend(frameon=False, ncol=2, fontsize=8, loc="upper center")
    fig.savefig(FIG / "fig2_simulation.png"); plt.close(fig)


for f in (fig1, fig_scatter, fig_compare, fig_sim):
    f()
print("figures written:", sorted(p.name for p in FIG.glob("*.png")))
