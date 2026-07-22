"""
charts.py
Stage 2 (big picture) visualizations for SDG 12 / NPRI Capital Region analysis.

Reads Facility_Summary.csv (output of facility_summary.py) and produces:
  1. facility_comparison_log.png -- horizontal log-scale bar chart of total
     Environmental_Releases_kg (2020-2024 summed) by facility. Log scale is
     necessary because Nackawic Mill is several orders of magnitude above
     every other facility -- on a linear scale the rest would be invisible.
  2. yearly_trend.png -- grouped bar chart of Environmental_Releases_kg by
     facility, by year, log-scale y-axis for the same reason. Shows whether
     the region's reported footprint is being driven by one facility's
     trend or is broad-based across sites.

Neutral, muted color palette throughout -- this is compliance/reporting
data, not an alarm. No red/orange "danger" coding.
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)

SRC =  os.path.join(PROJECT_ROOT, "data", "processed", "Facility_Summary.csv")

plt.rcParams.update({
    "font.size": 10,
    "axes.edgecolor": "#888888",
    "axes.labelcolor": "#333333",
    "text.color": "#333333",
    "xtick.color": "#333333",
    "ytick.color": "#333333",
})

BAR_COLOR = "#5b7a94"   # muted slate blue
YEAR_COLORS = ["#c9d6de", "#a3b8c6", "#7d9bae", "#5b7a94", "#3f5a70"]  # light -> dark, 2020 -> 2024


def facility_comparison_chart(df):
    d = df.sort_values("Total_Environmental_Releases_kg", ascending=True)
    # Log scale can't plot zero -- floor at a small nominal value for display,
    # annotated on the bar itself so it isn't misread as a real quantity.
    plot_vals = d["Total_Environmental_Releases_kg"].clip(lower=0.01)

    fig, ax = plt.subplots(figsize=(9, 5.5))
    bars = ax.barh(d["Facility_Name"], plot_vals, color=BAR_COLOR, height=0.6)
    ax.set_xscale("log")
    ax.set_xlabel("Total reported environmental releases, 2020-2024 (kg, log scale)")
    ax.set_title("NPRI-reporting facilities, Capital Region\nTotal reported air + water + land releases, 2020-2024", loc="left", fontsize=11)

    for bar, val, orig in zip(bars, plot_vals, d["Total_Environmental_Releases_kg"]):
        label = f"{orig:,.1f} kg" if orig >= 0.01 else "0 kg (reports disposal/transfer only)"
        ax.text(bar.get_width() * 1.15, bar.get_y() + bar.get_height() / 2, label,
                 va="center", fontsize=8.5)

    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, -0.02,
              "Source: Environment and Climate Change Canada, National Pollutant Release Inventory (NPRI).\n"
              "Figures reflect reported releases to air, water, and land as defined by NPRI; excludes on-site/off-site disposal,\n"
              "treatment transfers, and recycling transfers. Dioxins/furans (measured in toxic equivalency, not mass) are\n"
              "reported separately and not included here. Reported release quantity does not indicate exposure or health outcome.",
              fontsize=6.5, color="#666666")
    os.makedirs(os.path.join(PROJECT_ROOT, "outputs", "charts"), exist_ok=True)
    fig.tight_layout()
    fig.savefig(os.path.join(PROJECT_ROOT, "outputs", "charts", "facility_comparison_log.png"), dpi=200, bbox_inches="tight")
    plt.close(fig)


def yearly_trend_chart(df):
    year_cols = [f"Releases_{y}_kg" for y in range(2020, 2025)]
    d = df.set_index("Facility_Name")[year_cols].fillna(0)
    d = d.loc[df.sort_values("Total_Environmental_Releases_kg", ascending=False)["Facility_Name"]]

    x = range(len(d.index))
    n_years = len(year_cols)
    width = 0.8 / n_years

    fig, ax = plt.subplots(figsize=(11, 6))
    for i, (col, year) in enumerate(zip(year_cols, range(2020, 2025))):
        offsets = [xi + (i - n_years / 2) * width + width / 2 for xi in x]
        vals = d[col].clip(lower=0.001)  # floor for log scale; true zeros still ~invisible
        ax.bar(offsets, vals, width=width, label=str(year), color=YEAR_COLORS[i])

    ax.set_yscale("log")
    ax.set_xticks(list(x))
    ax.set_xticklabels(d.index, rotation=30, ha="right", fontsize=8.5)
    ax.set_ylabel("Reported environmental releases (kg, log scale)")
    ax.set_title("NPRI-reporting facilities, Capital Region\nReported air + water + land releases by year", loc="left", fontsize=11)
    ax.legend(title="Year", frameon=False, fontsize=8.5)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, -0.05,
              "Source: Environment and Climate Change Canada, National Pollutant Release Inventory (NPRI).\n"
              "Fredericton Region Landfill began NPRI reporting in 2024 only; earlier years reflect no reporting obligation, not zero activity.\n"
              "Reported release quantity does not indicate exposure or health outcome.",
              fontsize=6.5, color="#666666")
    os.makedirs(os.path.join(PROJECT_ROOT, "outputs", "charts"), exist_ok=True)
    fig.tight_layout()
    fig.savefig(os.path.join(PROJECT_ROOT, "outputs", "charts", "yearly_trend.png"), dpi=200, bbox_inches="tight")
    plt.close(fig)


def main():
    df = pd.read_csv(SRC, encoding="latin1")
    facility_comparison_chart(df)
    yearly_trend_chart(df)
    print("Saved: outputs/charts/facility_comparison_log.png, outputs/charts/yearly_trend.png")


if __name__ == "__main__":
    main()