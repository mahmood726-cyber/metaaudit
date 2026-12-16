"""Figures 1, S1 and S2, from results/results.json only. Usage: python code/05_figures.py"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PAPER = Path(__file__).resolve().parent.parent
r = json.load(open(PAPER / "results" / "results.json"))
FIG = PAPER / "figures"
FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.dpi": 300})
BLUE, ORANGE, GREY = "#0072B2", "#D55E00", "#7f7f7f"


def save(fig, name):
    fig.savefig(FIG / f"{name}.png", bbox_inches="tight")
    fig.savefig(FIG / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)


# Figure 1: observed dependence by stratum (benchmark values are in the supplement; they are not plotted here,
# because the comparison proved uninformative; changed after the panel review of 12 December 2026)
groups = [("All significant analyses", [("All", r["primary"])]),
          ("Number of studies", list(r["strata"]["studies"].items())),
          ("P value of the full analysis", list(r["strata"]["p_value"].items())),
          ("Weight of the largest study", list(r["strata"]["largest_weight"].items())),
          ("Data type", [({"binary": "Binary", "continuous": "Continuous", "giv": "Generic inverse variance"}[k], v)
                         for k, v in r["strata"]["data_type"].items()])]
rows = []
for title, items in groups:
    rows.append(("title", title, None))
    rows += [("row", lab, x) for lab, x in items]
fig, ax = plt.subplots(figsize=(7.0, 0.27 * len(rows) + 0.9))
labels = []
for i, (kind, lab, x) in enumerate(rows):
    labels.append(lab if kind == "title" else f"   {lab}  (n={x['n']:,})")
    if kind == "row":
        lo, hi = x["O_ci"]
        ax.plot([lo, hi], [i, i], color=BLUE, lw=1.3)
        ax.plot(x["O"], i, "o", color=BLUE, ms=4.5)
ax.set_yticks(range(len(rows)), labels)
for t, (kind, _, _) in zip(ax.get_yticklabels(), rows):
    if kind == "title":
        t.set_fontweight("bold")
ax.tick_params(axis="y", length=0)
ax.invert_yaxis()
ax.set_xlim(0, 100)
ax.set_xlabel("Significant analyses that depend on a single study (%)")
ax.grid(axis="x", color="#e5e5e5", lw=0.6)
ax.set_axisbelow(True)
save(fig, "figure1_observed")

# Figure S1: observed minus expected, primary, sensitivity analyses and controls
names = {"a_wald": "Wald interval", "b_hksj_always": "Hartung-Knapp always", "c_hksj_floored": "Hartung-Knapp, floored",
         "d_dl_wald": "DerSimonian-Laird, Wald", "e_fixed_effect": "Fixed effect", "f_alpha_0.01": "Significance level 0.01",
         "g_alpha_0.10": "Significance level 0.10", "h_no_subgroups": "Analyses without subgroups",
         "i_one_per_review": "One analysis per review", "j_k_5_or_more": "Five or more studies",
         "k_reviews_up_to_20_analyses": "Reviews with up to 20 analyses",
         "l_with_repeated_labels": "Repeated study labels included", "m_all_estimates_reproduced": "All stored estimates reproduced"}
items = [("Primary analysis", r["primary"], BLUE)]
items += [(names[k], v, BLUE) for k, v in r["sensitivity"].items()]
items += [("Plug-in benchmark (biased low)", r["plugin_benchmark"], GREY)]
items += [(f"Negative control {i}", r["controls"][f"neg{i}"], GREY) for i in range(1, 6)]
items += [("Positive control (planted outlier)", r["controls"]["pos"], ORANGE)]
fig, ax = plt.subplots(figsize=(7.0, 0.25 * len(items) + 0.9))
ax.axvspan(-3, 3, color="#eeeeee", zorder=0)
ax.axvline(0, color="black", lw=0.7)
for i, (lab, x, col) in enumerate(items):
    lo, hi = x["diff_ci"]
    ax.plot([lo, hi], [i, i], color=col, lw=1.4)
    ax.plot(x["diff"], i, "o", color=col, ms=4.5)
ax.set_yticks(range(len(items)), [a for a, _, _ in items])
ax.tick_params(axis="y", length=0)
ax.invert_yaxis()
ax.set_xlabel("Observed minus expected by chance (percentage points)")
save(fig, "figureS1_difference")

# Figure S2 (exploratory): calibration across tenths of the chance probability
c = r["exploratory_calibration"]
fig, ax = plt.subplots(figsize=(4.2, 4.0))
ax.plot([0, 100], [0, 100], color=GREY, lw=0.9, ls="--", label="Observed equals expected")
ax.plot([x["E"] for x in c], [x["O"] for x in c], "o-", color=BLUE, ms=4.5, label="Tenths of analyses")
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.set_aspect("equal")
ax.set_xlabel("Expected by chance (%)")
ax.set_ylabel("Observed (%)")
ax.legend(frameon=False, loc="upper left")
save(fig, "figureS2_calibration")
print("figures written")
