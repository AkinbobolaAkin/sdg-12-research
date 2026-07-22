"""
nackawic_small_multiples.py
Stage 4 granular deep-dive: Nackawic Mill (NPRI ID 2181).

Reads Capital_Region_Normalized.csv and plots a 2x3 small-multiples grid,
2020-2024 trend, for six substances of interest. Each subplot has its own
y-axis/units -- magnitudes differ by orders of magnitude across substances,
so normalizing to one shared scale would flatten the smaller ones to zero.

Substances chosen (mix of criteria air contaminants and priority
metals/carcinogens, matching the transfer doc's prior findings):
  - Carbon monoxide (air total, tonnes)
  - Sulphur dioxide (air total, tonnes)
  - PM2.5 (air total, tonnes)
  - Hexavalent chromium (grand total, kg)
  - Lead (grand total, kg)
  - Benzene (grand total, kg)
"""

import os
import pandas as pd
import matplotlib.pyplot as plt

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(PROJECT_ROOT, "data", "processed")
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "outputs", "charts")

SRC = os.path.join(DATA_DIR, "Capital_Region_Normalized.csv")
OUTPUT_PLOT = os.path.join(OUTPUT_DIR, "nackawic_small_multiples.png")
NPRI_ID_COL = "ID INRP / NPRI ID"
NACKAWIC_ID = 2181
YEAR_COL = "Année / Year"
SUBSTANCE_COL = "Nom de substance (Anglais) / Substance Name (English)"

AIR_KG = "Émissions à l'air - Totale / Air Emissions - Total (kg)"
GRAND_TOTAL_KG = "Grand Total - Totale des rejets, éliminations et transferts pour recyclage / Grand Total - Total Releases (kg)"

# (display title, substance name match (substring, case-insensitive), value column, y-axis label, divide-by for display units)
PANELS = [
    ("Carbon monoxide (air)", "carbon monoxide", AIR_KG, "tonnes", 1000),
    ("Sulphur dioxide (air)", "sulphur dioxide", AIR_KG, "tonnes", 1000),
    ("PM2.5 (air)", "pm2.5", AIR_KG, "tonnes", 1000),
    ("Hexavalent chromium (grand total)", "hexavalent chromium", GRAND_TOTAL_KG, "kg", 1),
    ("Lead (grand total)", "^lead$", GRAND_TOTAL_KG, "kg", 1),
    ("Benzene (grand total)", "^benzene$", GRAND_TOTAL_KG, "kg", 1),
]


def main():
    df = pd.read_csv(SRC, encoding="latin1")
    nack = df[df[NPRI_ID_COL] == NACKAWIC_ID]

    fig, axes = plt.subplots(2, 3, figsize=(13, 7))
    axes = axes.flatten()

    for ax, (title, pattern, val_col, unit, divisor) in zip(axes, PANELS):
        sub = nack[nack[SUBSTANCE_COL].str.contains(pattern, case=False, regex=True, na=False)]
        sub = sub.groupby(YEAR_COL)[val_col].sum().reindex(range(2020, 2025))
        ax.plot(sub.index, sub.values / divisor, marker="o", color="#5b7a94")
        ax.set_title(title, fontsize=9.5)
        ax.set_ylabel(unit, fontsize=8.5)
        ax.set_xticks(range(2020, 2025))
        ax.tick_params(labelsize=8)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_ylim(bottom=0)

    fig.suptitle("Nackawic Mill (AV Group NB Inc., NPRI ID 2181) — reported releases by substance, 2020-2024", fontsize=12, x=0.02, ha="left")
    fig.text(0.01, -0.02,
              "Source: Environment and Climate Change Canada, NPRI. Air-total substances shown in tonnes; grand-total substances (all media\n"
              "and disposal pathways combined) shown in kg. Reported release quantity does not indicate exposure or health outcome.",
              fontsize=7, color="#666666")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    fig.tight_layout()
    fig.savefig(OUTPUT_PLOT, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {OUTPUT_PLOT}")


if __name__ == "__main__":
    main()