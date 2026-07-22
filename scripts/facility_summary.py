"""
facility_summary.py
Stage 2 (big picture) for SDG 12 / NPRI Capital Region analysis.

Reads Capital_Region_Normalized.csv (output of normalize.py) and produces
Facility_Summary.csv: one row per NPRI ID (true facility), with total
Environmental_Releases_kg (Air+Water+Land, mass-based substances only --
TEQ dioxins/furans are excluded here per the normalize.py design, and are
left for the granular Nackawic deep-dive rather than the big-picture view),
broken out by year, plus substance-count breadth and years-active as
supporting context.

Facility Name and Company Name are reported as their MOST RECENT value in
the data (both can vary year to year for the same NPRI ID -- see
Nackawic Mill's company-name change in 2021) -- used for display only, not
as a grouping key.
"""

import os
import pandas as pd

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(PROJECT_ROOT, "data", "processed")

SRC = os.path.join(DATA_DIR, "Capital_Region_Normalized.csv")
OUT = os.path.join(DATA_DIR, "Facility_Summary.csv")

NPRI_ID_COL = "ID INRP / NPRI ID"
FACILITY_COL = "Nom de l'installation / Facility Name"
COMPANY_COL = "Entreprise / Company Name"
CITY_COL = "Ville / City"
YEAR_COL = "Année / Year"
SUBSTANCE_COL = "Nom de substance (Anglais) / Substance Name (English)"
RELEASES_COL = "Environmental_Releases_kg"

AIR_KG = "Émissions à l'air - Totale / Air Emissions - Total (kg)"
WATER_KG = "Rejets à l'eau - Totale / Water Releases - Total (kg)"
LAND_KG = "Rejets au sol - Totalee / Land Releases - Total (kg)"


def main():
    df = pd.read_csv(SRC, encoding="latin1")

    # Most recent Facility Name / Company Name / City per NPRI ID, for display.
    latest = (
        df.sort_values(YEAR_COL)
        .groupby(NPRI_ID_COL)
        .agg(
            Facility_Name=(FACILITY_COL, "last"),
            Company_Name=(COMPANY_COL, "last"),
            City=(CITY_COL, "last"),
        )
    )

    # Total environmental releases (mass-based only; TEQ rows are NaN here
    # by design from normalize.py, so they drop out of the sum cleanly).
    totals = df.groupby(NPRI_ID_COL)[RELEASES_COL].sum(min_count=1).rename("Total_Environmental_Releases_kg")

    # Per-year breakdown, wide format.
    yearly = (
        df.groupby([NPRI_ID_COL, YEAR_COL])[RELEASES_COL]
        .sum(min_count=1)
        .unstack(YEAR_COL)
    )
    yearly.columns = [f"Releases_{int(y)}_kg" for y in yearly.columns]

    # Category totals (Air/Water/Land), summed 2020-2024, for a media breakdown.
    media = df.groupby(NPRI_ID_COL)[[AIR_KG, WATER_KG, LAND_KG]].sum(min_count=1)
    media.columns = ["Total_Air_kg", "Total_Water_kg", "Total_Land_kg"]

    # Breadth: how many distinct substances this facility reports, and over
    # how many years -- context for reading the release totals, not a metric
    # to rank facilities by on its own.
    breadth = df.groupby(NPRI_ID_COL).agg(
        Distinct_Substances_Reported=(SUBSTANCE_COL, "nunique"),
        Years_Active=(YEAR_COL, lambda s: f"{int(s.min())}-{int(s.max())}"),
        Years_With_Data=(YEAR_COL, "nunique"),
    )

    summary = (
        latest.join(totals)
        .join(yearly)
        .join(media)
        .join(breadth)
        .reset_index()
        .sort_values("Total_Environmental_Releases_kg", ascending=False)
    )

    summary.to_csv(OUT, index=False, encoding="latin1")

    print(summary[[NPRI_ID_COL, "Facility_Name", "Total_Environmental_Releases_kg",
                    "Distinct_Substances_Reported", "Years_Active"]].to_string(index=False))
    print(f"\nSaved: {OUT}")


if __name__ == "__main__":
    main()