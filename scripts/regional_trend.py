"""
regional_trend.py
Stage 3 for SDG 12 / NPRI Capital Region analysis.

Reads Facility_Summary.csv (output of facility_summary.py) and asks: is the
region's total reported environmental footprint rising or falling
2020-2024, and is that trend driven by one facility or broad-based?

Produces:
  - Regional_Trend.csv: total Capital Region Environmental_Releases_kg by
    year, both including and excluding Nackawic Mill (NPRI ID 2181), plus
    year-over-year % change for each.
  - regional_trend.png: two-panel line chart -- top panel all facilities
    combined (log scale, Nackawic dominates), bottom panel same total with
    Nackawic Mill excluded (linear scale) so the remaining facilities'
    trend is actually visible rather than flattened to zero.
"""

import os
import pandas as pd
import matplotlib.pyplot as plt

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(PROJECT_ROOT, "data", "processed")
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "outputs", "charts")

SRC = os.path.join(DATA_DIR, "Facility_Summary.csv")
OUTPUT_CSV = os.path.join(DATA_DIR, "Regional_Trend.csv")
OUTPUT_PLOT = os.path.join(OUTPUT_DIR, "regional_trend.png")
NPRI_ID_COL = "ID INRP / NPRI ID"
NACKAWIC_ID = 2181

YEAR_COLS = [f"Releases_{y}_kg" for y in range(2020, 2025)]
YEARS = list(range(2020, 2025))


def main():
    df = pd.read_csv(SRC, encoding="latin1")

    total_incl = df[YEAR_COLS].sum(min_count=1)
    total_excl = df.loc[df[NPRI_ID_COL] != NACKAWIC_ID, YEAR_COLS].sum(min_count=1)

    trend = pd.DataFrame({
        "Year": YEARS,
        "Total_Incl_Nackawic_kg": total_incl.values,
        "Total_Excl_Nackawic_kg": total_excl.values,
    })
    trend["YoY_Change_Incl_%"] = trend["Total_Incl_Nackawic_kg"].pct_change() * 100
    trend["YoY_Change_Excl_%"] = trend["Total_Excl_Nackawic_kg"].pct_change() * 100

    os.makedirs(os.path.dirname(OUTPUT_CSV), exist_ok=True)
    trend.to_csv(OUTPUT_CSV, index=False, encoding="latin1")
    print(trend.to_string(index=False))

    # -- chart --
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 8), sharex=True)

    ax1.plot(YEARS, trend["Total_Incl_Nackawic_kg"], marker="o", color="#3f5a70")
    ax1.set_yscale("log")
    ax1.set_ylabel("Total releases, kg\n(log scale)")
    ax1.set_title("Capital Region total reported environmental releases, 2020-2024\nAll facilities (top) vs. excluding Nackawic Mill (bottom)", loc="left", fontsize=10.5)
    ax1.spines[["top", "right"]].set_visible(False)

    ax2.plot(YEARS, trend["Total_Excl_Nackawic_kg"], marker="o", color="#7d9bae")
    ax2.set_ylabel("Total releases, kg\n(linear scale, ex. Nackawic)")
    ax2.set_xticks(YEARS)
    ax2.spines[["top", "right"]].set_visible(False)

    fig.text(0.01, -0.01,
              "Source: Environment and Climate Change Canada, NPRI. Reported release quantity does not indicate exposure or health outcome.",
              fontsize=7, color="#666666")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    fig.tight_layout()
    fig.savefig(OUTPUT_PLOT, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"\nSaved: {OUTPUT_CSV}, {OUTPUT_PLOT}")


if __name__ == "__main__":
    main()