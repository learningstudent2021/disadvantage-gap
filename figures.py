"""Charts for the README and case study, in the portfolio's dark theme."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import sys
sys.path.insert(0, str(Path(__file__).parent))
from analyze import comparable_schools, LATEST_FINAL

ROOT = Path(__file__).resolve().parent
FIG = ROOT
FIG.mkdir(parents=True, exist_ok=True)
SURFACE, TEXT, MUTED, GRID = "#110f1f", "#ece9f7", "#a19dbb", "#2b2548"
C1, C2 = "#9d6bff", "#16a8c2"          # violet, cyan (validated pair on the dark surface)
plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "text.color": TEXT, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": GRID, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "font.size": 11, "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.titlepad": 14, "legend.frameon": False,
})
pct = lambda v: f"{v * 100:.0f}%"
f = json.loads((ROOT / "findings.json").read_text())
s = pd.read_csv(ROOT / "schools.csv")


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG / name, dpi=150)
    plt.close(fig)


def pctfmt(ax, top=1):
    ax.set_ylim(0, top)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v * 100:.0f}%")


# 1. national gap over time
nat = f["national"]
yrs = list(nat)
gap = [nat[y]["gap_a8"] for y in yrs]
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.axvspan(0.6, 2.4, color=GRID, alpha=0.6, lw=0)
ax.text(1.5, 16.25, "grades set by teachers\n(COVID years)", ha="center", va="top", color=MUTED, fontsize=9)
ax.plot(range(len(yrs)), gap, color=C1, lw=2, marker="o", ms=8, markeredgecolor=SURFACE, markeredgewidth=2, zorder=3)
for i, v in enumerate(gap):
    ax.text(i, v + 0.12, f"{v:.1f}", ha="center", va="bottom", color=TEXT, fontsize=10)
ax.set_xticks(range(len(yrs)), [y.replace("20", "", 1) if False else y[2:] for y in yrs])
ax.set_ylim(12.5, 16.5)
ax.set_title("The gap is wider than before the pandemic")
ax.set_ylabel("Attainment 8 points behind other pupils")
ax.set_xlabel("School year (2025/26 provisional)")
save(fig, "p4_national_trend.png")

# 2. regions: disadvantaged vs other pupils
r = pd.DataFrame(f["regions"]).T.sort_values("a8_dis")
fig, ax = plt.subplots(figsize=(8, 4.6))
yy = np.arange(len(r))
ax.hlines(yy, r.a8_dis, r.a8_non, color=MUTED, lw=2, zorder=1)
ax.scatter(r.a8_dis, yy, s=90, color=C1, zorder=3, label="Disadvantaged", edgecolor=SURFACE, linewidth=2)
ax.scatter(r.a8_non, yy, s=90, color=C2, zorder=3, label="All other pupils", edgecolor=SURFACE, linewidth=2)
for i, (d, n, gp) in enumerate(zip(r.a8_dis, r.a8_non, r.gap_a8)):
    ax.text(d - 0.6, i, f"{d:.1f}", ha="right", va="center", color=TEXT, fontsize=9.5)
    ax.text(n + 0.6, i, f"{n:.1f}", ha="left", va="center", color=TEXT, fontsize=9.5)
ax.set_yticks(yy, r.index); ax.grid(axis="y", visible=False)
ax.set_xlim(27, 60)
ax.set_xlabel(f"Average Attainment 8 score, {LATEST_FINAL}")
ax.set_title("Disadvantaged pupils do far better in London")
ax.set_ylim(-0.6, len(r) + 0.5)
ax.legend(loc="upper left", ncol=2)
save(fig, "p4_regions.png")

# 3. gap by share of disadvantaged pupils in the school
b = pd.DataFrame(f["by_share_disadvantaged"]).T
x = np.arange(len(b)); w = 0.36
fig, ax = plt.subplots(figsize=(8, 4.2))
for off, col, c, lbl in [(-w / 2, "a8_dis", C1, "Disadvantaged"), (w / 2, "a8_non", C2, "All other pupils")]:
    bb = ax.bar(x + off, b[col], w - 0.03, color=c, label=lbl, zorder=2)
    for rr, v in zip(bb, b[col]):
        ax.text(rr.get_x() + rr.get_width() / 2, v + 0.6, f"{v:.0f}", ha="center", va="bottom", color=TEXT, fontsize=10)
ax.set_xticks(x, [f"{i}\n({int(n)} schools)" for i, n in zip(b.index, b.schools)]); ax.grid(axis="x", visible=False)
ax.set_ylim(0, 65); ax.set_ylabel("Average Attainment 8 score")
ax.set_xlabel("Share of the school's year 11 who are disadvantaged")
ax.set_title("Gaps look smaller in poorer schools mainly because other pupils score less")
ax.legend(loc="upper right", ncol=2)
save(fig, "p4_by_share.png")

# 4. gap-closing schools by region
sc = f["schools"]
reg = sorted(sc["schools_by_region"], key=lambda k: sc["closers_by_region"].get(k, 0) / sc["schools_by_region"][k])
share = [sc["closers_by_region"].get(k, 0) / sc["schools_by_region"][k] for k in reg]
fig, ax = plt.subplots(figsize=(8, 4.6))
ax.barh(reg, share, color=[C2 if k == "London" else C1 for k in reg], height=0.6, zorder=2)
for i, (k, v) in enumerate(zip(reg, share)):
    ax.text(v + 0.003, i, f"{v * 100:.0f}%  ({sc['closers_by_region'].get(k, 0)} of {sc['schools_by_region'][k]})", va="center", color=TEXT, fontsize=9.5)
ax.grid(axis="y", visible=False); ax.set_xlim(0, 0.2); ax.set_xticks(np.arange(0, 0.21, 0.05))
ax.xaxis.set_major_formatter(lambda v, _: f"{v * 100:.0f}%")
ax.set_title(f"Schools where disadvantaged pupils matched the national\naverage for other pupils ({sc['closers_bar_a8']:.1f}+), {LATEST_FINAL}")
ax.set_xlabel(f"Share of schools with {sc['min_pupils_each_group']}+ disadvantaged and other pupils")
save(fig, "p4_closers.png")

# 5. consistency
c = f["consistency"]
labels = ["Still in the best fifth\nthe next year", "In the best fifth\nall three years"]
x = np.arange(2); w = 0.36
fig, ax = plt.subplots(figsize=(8, 4.2))
for off, key, col, lbl in [(-w / 2, "a8_dis", C1, "Ranked on disadvantaged pupils' score"), (w / 2, "gap_a8", C2, "Ranked on the size of the gap")]:
    vals = [c[key]["best_fifth_still_best_next_year"], c[key]["best_fifth_all_three_years"]]
    bb = ax.bar(x + off, vals, w - 0.03, color=col, label=lbl, zorder=2)
    for rr, v in zip(bb, vals):
        ax.text(rr.get_x() + rr.get_width() / 2, v + 0.012, f"{v * 100:.0f}%", ha="center", va="bottom", color=TEXT, fontsize=10)
ax.set_xticks(x, labels); ax.grid(axis="x", visible=False); pctfmt(ax)
ax.set_ylabel(f"Of the best fifth of schools in 2023/24")
ax.set_title("A school's gap is a much less stable measure than its results")
ax.legend(loc="upper right")
save(fig, "p4_consistency.png")

# 6. school scatter
y = comparable_schools(s)
y = y[y.year == LATEST_FINAL]
fig, ax = plt.subplots(figsize=(8, 5))
ax.scatter(y.a8_non, y.a8_dis, s=9, color=C1, alpha=0.45, lw=0, zorder=2)
ax.plot([20, 80], [20, 80], color=C2, lw=1.5, ls="--", zorder=1)
ax.text(70, 72.5, "no gap", color=C2, fontsize=10, rotation=34)
ax.set_xlim(25, 80); ax.set_ylim(10, 75)
ax.set_xlabel("Other pupils' average Attainment 8"); ax.set_ylabel("Disadvantaged pupils' average Attainment 8")
ax.set_title(f"Each dot is a school ({len(y):,}): where one group does well, so does the other")
save(fig, "p4_schools_scatter.png")
print(sorted(p.name for p in FIG.glob("*.png")))
