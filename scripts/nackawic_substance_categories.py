"""
nackawic_substance_categories.py
Stage 4 granular deep-dive: Nackawic Mill (NPRI ID 2181).

Nackawic reports ~49-55 distinct substances -- too many to chart
individually and stay readable. This buckets them into categories and
charts total 2020-2024 releases (Environmental_Releases_kg: air+water+land)
per category, so the substance list becomes a handful of readable bars
instead of an unreadable 49-bar chart.

Category keyword matching is intentionally coarse -- review
Nackawic_Substance_Categories.csv (per-substance detail, also written by
this script) to check for any substance that lands in "Other" and should
be reclassified, or any category match that looks wrong, before using the
chart in anything published.
"""

import os
import pandas as pd
import matplotlib.pyplot as plt

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(PROJECT_ROOT, "data", "processed")
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "outputs", "charts")

SRC = os.path.join(DATA_DIR, "Capital_Region_Normalized.csv")
OUTPUT_CSV = os.path.join(DATA_DIR, "Nackawic_Substance_Categories.csv")
OUTPUT_PLOT = os.path.join(OUTPUT_DIR, "nackawic_categories.png")
NPRI_ID_COL = "ID INRP / NPRI ID"
NACKAWIC_ID = 2181
SUBSTANCE_COL = "Nom de substance (Anglais) / Substance Name (English)"
RELEASES_COL = "Environmental_Releases_kg"

CATEGORY_KEYWORDS = [
    ("Criteria air contaminants", ["carbon monoxide", "sulphur dioxide", "nitrogen oxides",
                                     "particulate matter", "pm10", "pm2.5", "total reduced sulphur",
                                     "hydrogen sulphide"]),
    ("Heavy metals", ["chromium", "lead", "arsenic", "mercury", "cadmium", "nickel", "zinc",
                       "manganese", "copper", "cobalt", "selenium", "silver", "antimony"]),
    ("PAHs", ["acenaphthylene", "acenaphthene", "phenanthrene", "fluoranthene", "pyrene",
              "anthracene", "naphthalene", "benzo", "chrysene", "fluorene", "polycyclic aromatic"]),
    ("VOCs", ["benzene", "toluene", "xylene", "methanol", "ethylene", "propylene",
              "volatile organic", "formaldehyde", "acetaldehyde", "styrene",
              "speciated voc"]),
    # Ammonia alone is large enough (~1M+ kg) that burying it in "Other" would
    # hide it -- broken out on its own rather than left to blend in.
    ("Ammonia", ["ammonia"]),
]


def categorize(substance_name: str) -> str:
    s = substance_name.lower()
    for category, keywords in CATEGORY_KEYWORDS:
        if any(kw in s for kw in keywords):
            return category
    return "Other"


def main():
    df = pd.read_csv(SRC, encoding="latin1")
    nack = df[(df[NPRI_ID_COL] == NACKAWIC_ID) & df[RELEASES_COL].notna()].copy()

    nack["Category"] = nack[SUBSTANCE_COL].apply(categorize)

    detail = (
        nack.groupby(["Category", SUBSTANCE_COL])[RELEASES_COL]
        .sum()
        .reset_index()
        .sort_values(["Category", RELEASES_COL], ascending=[True, False])
    )
    os.makedirs(DATA_DIR, exist_ok=True)
    detail.to_csv(OUTPUT_CSV, index=False, encoding="latin1")

    totals = nack.groupby("Category")[RELEASES_COL].sum().sort_values(ascending=False)
    print(totals.to_string())
    print(f"\nSaved: {OUTPUT_CSV}")

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(totals.index[::-1], totals.values[::-1], color="#5b7a94", height=0.55)
    ax.set_xscale("log")
    ax.set_xlabel("Total reported environmental releases, 2020-2024 (kg, log scale)")
    ax.set_title("Nackawic Mill — reported releases by substance category, 2020-2024", loc="left", fontsize=11)
    for i, v in enumerate(totals.values[::-1]):
        ax.text(v * 1.15, i, f"{v:,.1f} kg", va="center", fontsize=8.5)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, -0.03,
              "Source: Environment and Climate Change Canada, NPRI. Categories are a coarse grouping for readability --\n"
              "see Nackawic_Substance_Categories.csv for the substance-level detail behind each bar. Dioxins/furans\n"
              "(toxic-equivalency units) excluded. Reported release quantity does not indicate exposure or health outcome.",
              fontsize=6.5, color="#666666")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    fig.tight_layout()
    fig.savefig(OUTPUT_PLOT, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {OUTPUT_PLOT}")


if __name__ == "__main__":
    main()