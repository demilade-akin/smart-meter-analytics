"""Phase 5 summary figures, drawn from the results recorded in Phase 4.

The numbers below are copied from the executed outputs of notebooks/modeling.ipynb as committed at 54a17b1
(the run reported in reports/phase4/main.tex). They are constants on purpose: Phase 5 reports the Phase 4 run,
not a rerun. Each block names the table or notebook cell it comes from.

Run from the repo root:  uv run python -m smart_meter_analytics.viz.phase5
Writes reports/figures/p5_dashboard.png and reports/figures/p5_accuracy_vs_lead_time.png.
"""

from pathlib import Path

import matplotlib.pyplot as plt

ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / "pyproject.toml").exists())
FIG_DIR = ROOT / "reports/figures"
DPI = 200

# ---- Recorded Phase 4 results ------------------------------------------------------------------------------
D_VALUES = [7, 14, 21]
DAYS_LEFT = [24, 17, 10]                  # rounded, for a 30.5-day mean month (Phase 3 descriptive statistics)

# Test MAE (GBP) by forecast day: Phase 4 Table "Test MAE by forecast day" (modeling.ipynb section 8)
MAE_RUNRATE = [5.534, 3.609, 2.248]
MAE_GB = [5.083, 3.594, 2.120]
# Household-block bootstrap, gradient boosting minus run-rate MAE, 95% CI (same table)
DIFF = [-0.451, -0.015, -0.128]
DIFF_LO = [-0.516, -0.053, -0.155]
DIFF_HI = [-0.379, 0.027, -0.101]

# Overall test results (Phase 4 Tables "Test results" and alert rules; section 7 coverage)
MAE_GB_ALL, MAE_RUNRATE_ALL = 3.60, 3.80
CQR_COVERAGE, CQR_TARGET, CQR_WIDTH = 88.9, 90.0, 14.44
ALERT_PRECISION, ALERT_RECALL = 0.797, 0.797
TEST_HOUSEHOLDS, TEST_HOUSEHOLD_MONTHS = "4,118", "16,107"

# Test alert F1 at X = 20%, baseline same month last year else trailing 3-month mean (modeling.ipynb cell 46)
F1_RUNRATE = [0.693, 0.797, 0.868]
F1_MODEL = [0.668, 0.774, 0.864]
CHOSEN_D = 14

# ---- Style (reference palette, light mode; validated with the dataviz validator) ----------------------------
C_MODEL = "#257de0"      # categorical slot 1: gradient boosting
C_RUNRATE = "#f47230"    # categorical slot 2: run-rate (below 3:1 contrast, so every series is direct-labelled)
INK = "#191919"
INK_2 = "#666666"
GRID = "#e4e4e4"
TILE = "#f3f6f9"

plt.rcParams.update({
    "font.family": "sans-serif", "font.size": 10, "axes.edgecolor": INK_2, "axes.labelcolor": INK,
    "xtick.color": INK_2, "ytick.color": INK_2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "legend.frameon": False,
})


def _gbp(v):
    """Signed pounds with a true minus sign, e.g. -£0.451."""
    return f"{'\u2212' if v < 0 else '+'}£{abs(v):.3f}"


def _kpi(ax, label, value, note):
    """A stat tile: label, hero number, note. No plot, so no axes."""
    ax.set_axis_off()
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, color=TILE, zorder=0))
    ax.text(0.06, 0.78, label, transform=ax.transAxes, color=INK_2, fontsize=9)
    ax.text(0.06, 0.38, value, transform=ax.transAxes, color=INK, fontsize=20, fontweight="bold")
    ax.text(0.06, 0.12, note, transform=ax.transAxes, color=INK_2, fontsize=8)


def dashboard(path):
    fig = plt.figure(figsize=(11, 6.2))
    grid = fig.add_gridspec(2, 4, height_ratios=[1, 2.6], hspace=0.35, wspace=0.08)

    _kpi(fig.add_subplot(grid[0, 0]), "Typical error per monthly bill", f"£{MAE_GB_ALL:.2f}",
         f"gradient boosting; run-rate £{MAE_RUNRATE_ALL:.2f}")
    _kpi(fig.add_subplot(grid[0, 1]), "Interval coverage", f"{CQR_COVERAGE:.1f}%",
         f"target {CQR_TARGET:.0f}%; mean width £{CQR_WIDTH:.2f}")
    _kpi(fig.add_subplot(grid[0, 2]), "Alert precision / recall", f"{ALERT_PRECISION:.0%} / {ALERT_RECALL:.0%}",
         "day 14; 20% over baseline")
    _kpi(fig.add_subplot(grid[0, 3]), "Test set, Oct 2013 - Jan 2014", TEST_HOUSEHOLD_MONTHS,
         f"household-months; {TEST_HOUSEHOLDS} households")

    # MAE by d: grouped bars, run-rate and model, direct value labels
    bottom = grid[1, :].subgridspec(1, 2, wspace=0.28)
    ax = fig.add_subplot(bottom[0])
    w = 0.36
    x = range(len(D_VALUES))
    for off, vals, col, name in [(-w / 2, MAE_RUNRATE, C_RUNRATE, "Run-rate"), (w / 2, MAE_GB, C_MODEL, "Gradient boosting")]:
        bars = ax.bar([i + off for i in x], vals, width=w - 0.03, color=col, label=name)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.08, f"£{v:.2f}", ha="center", va="bottom", fontsize=8.5,
                    color=INK)
    ax.set_xticks(list(x), [f"Day {d}\n(~{left} days left)" for d, left in zip(D_VALUES, DAYS_LEFT)])
    ax.set_ylabel("Test MAE per monthly bill (£)")
    ax.set_ylim(0, 6.3)
    ax.set_title("Error falls as the month fills in", loc="left", fontsize=11, color=INK)
    ax.legend(loc="upper right", fontsize=9)

    # Difference with bootstrap CI: is the gain real at each d?
    ax = fig.add_subplot(bottom[1])
    for i, (m, lo, hi) in enumerate(zip(DIFF, DIFF_LO, DIFF_HI)):
        ax.plot([lo, hi], [i, i], color=C_MODEL, linewidth=2, solid_capstyle="round")
        ax.plot(m, i, "o", color=C_MODEL, markersize=8, markeredgecolor="white", markeredgewidth=2)
        clear = hi < 0
        ax.text(0.06, i, f"{_gbp(m)}  ({_gbp(lo)} to {_gbp(hi)})" + ("" if clear else "\nCI crosses zero"),
                va="center", fontsize=8.5, color=INK)
    ax.axvline(0, color=INK_2, linewidth=1)
    ax.set_yticks(range(len(D_VALUES)), [f"Day {d}" for d in D_VALUES])
    ax.invert_yaxis()
    ax.set_xlim(-0.6, 0.6)
    ax.grid(axis="x", color=GRID)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Gradient boosting minus run-rate MAE (£), 95% bootstrap CI")
    ax.set_title("The gain is clear at days 7 and 21, not at day 14", loc="left", fontsize=11, color=INK)

    fig.savefig(path, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def accuracy_vs_lead_time(path):
    """Two panels, one axis each: forecast error and alert F1 against the forecast day."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))
    labels = [f"Day {d}\n~{left} days left" for d, left in zip(D_VALUES, DAYS_LEFT)]

    for ax, series, ylabel, title, fmt in [
        (ax1, [(MAE_RUNRATE, C_RUNRATE, "Run-rate"), (MAE_GB, C_MODEL, "Gradient boosting")],
         "Test MAE per monthly bill (£)", "Forecast error", "£{:.2f}"),
        (ax2, [(F1_RUNRATE, C_RUNRATE, "Run-rate rule"), (F1_MODEL, C_MODEL, "Model rule")],
         "Test alert F1 (X = 20%)", "Alert quality", "{:.2f}"),
    ]:
        for vals, col, name in series:
            ax.plot(D_VALUES, vals, color=col, linewidth=2, marker="o", markersize=8, markeredgecolor="white",
                    markeredgewidth=2, label=name)
        ax.axvline(CHOSEN_D, color=INK_2, linewidth=1, linestyle=(0, (3, 3)))
        ax.set_xticks(D_VALUES, labels)
        ax.set_xlim(5, 23)
        ax.set_ylabel(ylabel)
        ax.set_title(title, loc="left", fontsize=11, color=INK)
        ax.legend(loc="best", fontsize=9)

    # direct labels on the model series only (selective), plus the chosen day
    for d, v in zip(D_VALUES, MAE_GB):
        ax1.annotate(f"£{v:.2f}", (d, v), xytext=(6, -14), textcoords="offset points", fontsize=8.5, color=INK)
    for d, v in zip(D_VALUES, F1_RUNRATE):
        ax2.annotate(f"{v:.2f}", (d, v), xytext=(6, 6), textcoords="offset points", fontsize=8.5, color=INK)
    ax1.set_ylim(0, 6.2)
    ax2.set_ylim(0.6, 0.92)
    ax1.text(CHOSEN_D + 0.3, 5.8, "chosen alert day", fontsize=8.5, color=INK_2)

    fig.tight_layout(w_pad=3)
    fig.savefig(path, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    for name, draw in [("p5_dashboard.png", dashboard), ("p5_accuracy_vs_lead_time.png", accuracy_vs_lead_time)]:
        draw(FIG_DIR / name)
        print(f"Saved reports/figures/{name}")


if __name__ == "__main__":
    main()
