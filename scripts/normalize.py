"""
normalize.py
Stage 1 normalization for SDG 12 / NPRI Capital Region analysis.

Reads Capital_Region_All_Years.csv (raw, bilingual NPRI headers, output of
capital_region_filter.py) and produces Capital_Region_Normalized.csv with:

  - Every original column preserved untouched (full provenance).
  - A parallel set of "_kg" columns for every quantity field, converting
    tonnes -> x1000, kg -> x1, grams -> /1000.
  - g TEQ rows (Dioxins and furans - total) are NOT converted or summed into
    any _kg column -- they are a toxicity-equivalency-weighted value, not a
    mass, and mixing them with mass figures would misrepresent the data.
    Their original g TEQ values remain fully intact in the original columns.
  - A computed Environmental_Releases_kg column = Air Total_kg + Water
    Total_kg + Land Total_kg (the "released to the ambient environment"
    figure -- excludes on-site/off-site disposal, treatment transfers, and
    recycling transfers, which are managed/contained streams, not releases).
  - Facility identity is NOT keyed by Facility Name or Company Name (both
    vary over time for the same physical site -- e.g. Nackawic Mill's
    company name changes in 2021 despite being NPRI ID 2181 throughout).
    NPRI ID is the stable primary key for any grouping/aggregation.

Nothing is deleted or dropped. This script only adds normalized columns.
"""

import os
import pandas as pd

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(PROJECT_ROOT, "data", "processed")

SRC = os.path.join(DATA_DIR, "Capital_Region_All_Years.csv")
OUT = os.path.join(DATA_DIR, "Capital_Region_Normalized.csv")

UNITS_COL = "Unités / Units"
NPRI_ID_COL = "ID INRP / NPRI ID"

# Conversion factor to kg. g TEQ is intentionally excluded -- it is handled
# separately below, never converted, never summed with mass columns.
TO_KG = {
    "tonnes": 1000.0,
    "kg": 1.0,
    "grams": 0.001,
}

# The quantity columns to normalize (excludes the two text "Receiving
# Waterbody" columns, which sit inside this same range in the source file).
QUANTITY_COLS = [
    "Émissions à l'air - Émissions de cheminées / Air Emissions - Stack Emissions",
    "Émissions à l'air - Stockage / manutention / Air Emissions - Storage / Handling",
    "Émissions à l'air - Émissions fugitives / Air Emissions - Fugitive Emissions",
    "Émissions à l'air - Déversements / Air Emissions - Spills",
    "Émissions à l'air - Autres / Air Emissions - Other",
    "Émissions à l'air - Totale / Air Emissions - Total",
    "Rejets à l'eau - Évacuations directes / Water Releases - Direct Discharge",
    "Rejets à l'eau - Déversements / Water Releases - Spills",
    "Rejets à l'eau - Fuites / Water Releases - Leaks",
    "Rejets à l'eau - Totale / Water Releases - Total",
    "Rejets au sol - Déversements / Land Releases - Spills",
    "Rejets au sol - Fuites / Land Releases - Leaks",
    "Rejets au sol - Autres / Land Releases - Other",
    "Rejets au sol - Totalee / Land Releases - Total",
    "Rejets totaux - Rejets totaux (excluant les poussières de routes) / Total Releases - Total Releases (Excluding Road Dust)",
    "Rejets totaux - Émissions de poussières de routes / Total Releases - Road Dust Emissions",
    "Rejets totaux - Rejets totaux incluant les poussières de routes / Total Releases - Total Releases Including Road Dust",
    "Élimination sur le site - Enfouissement / On-Site Disposal - Land Fill",
    "Élimination sur le site - Épandage / On-Site Disposal - Land Treatment",
    "Élimination sur le site - Injections souterraines / On-Site Disposal - Underground Injection",
    "Élimination sur le site - Résidus miniers / On-Site Disposal - Tailings",
    "Élimination sur le site - Stériles / On-Site Disposal - Waste Rock",
    "Élimination sur le site - Totale sur le site / On-Site Disposal - Total On-Site",
    "Élimination hors site - Confinement, enfouissement / Off-Site Disposal - Land Fill",
    "Élimination hors site - Épandage / Off-Site Disposal - Land Treatment",
    "Élimination hors site - Injections souterraines / Off-Site Disposal - Underground Injection",
    "Élimination hors site - Confinement, autre stockage / Off-Site Disposal - Storage",
    "Élimination hors site - Résidus miniers / Off-Site Disposal - Tailings",
    "Élimination hors site - Stériles / Off-Site Disposal - Waste Rock",
    "Élimination hors site - Totale hors site / Off-Site Disposal - Total Off-Site",
    "Transferts pour traitement - Traitement physique / Transfers for Treatment - Physical Treatment",
    "Transferts pour traitement - Traitement chimique / Transfers for Treatment - Chemical Treatment",
    "Transferts pour traitement - Traitement biologique / Transfers for Treatment - Biological Treatment",
    "Transferts pour traitement - Incinération / Transfers for Treatment - Incineration",
    "Transferts pour traitement - Transfert aux usines municipales d'épuration / Transfers for Treatment - Transfer to a Municipal Sewage Treatment Plant",
    "Transferts pour traitement - Totale / Transfers for Treatment - Total",
    "Élimination sur le site, hors site et pour traitement totale - Totale  / Total On-Site, Off-Site and Treatment Disposal - Total",
    "Transferts pour recyclage - Récupération d'énergie / Transfers for Recycling - Energy Recovery",
    "Transferts pour recyclage - Récupération de solvants / Transfers for Recycling - Solvent Recovery",
    "Transferts pour recyclage - Récupération de substances organiques / Transfers for Recycling - Organic Compound Recovery",
    "Transferts pour recyclage - Récupération des matières inorganiques / Transfers for Recycling - Inorganic Compound Recovery",
    "Transferts pour recyclage - Récupération des acides et des bases  / Transfers for Recycling - Acid or Base Recovery",
    "Transferts pour recyclage - Récupération des catalyseurs / Transfers for Recycling - Catalyst Recovery",
    "Transferts pour recyclage - Récupération des résidus de dépollution / Transfers for Recycling - Pollution Abatement Residue Recovery",
    "Transferts pour recyclage - Raffinage ou réutilisation des huiles usées / Transfers for Recycling - Used Oil Recovery",
    "Transferts pour recyclage - Récupération de métaux / Transfers for Recycling - Metal Recovery",
    "Transferts pour recyclage - Autres / Transfers for Recycling - Other",
    "Transferts pour recyclage - Totale / Transfers for Recycling - Total",
    "Grand Total - Totale des rejets, éliminations et transferts pour recyclage / Grand Total - Total Releases",
]

AIR_TOTAL = "Émissions à l'air - Totale / Air Emissions - Total"
WATER_TOTAL = "Rejets à l'eau - Totale / Water Releases - Total"
LAND_TOTAL = "Rejets au sol - Totalee / Land Releases - Total"


def main():
    df = pd.read_csv(SRC, encoding="latin1")

    missing = [c for c in QUANTITY_COLS if c not in df.columns]
    if missing:
        raise SystemExit(f"Columns not found in source file (header mismatch): {missing}")

    is_teq = df[UNITS_COL].str.strip().eq("g TEQ")
    factor = df[UNITS_COL].str.strip().map(TO_KG)  # NaN for g TEQ rows -- intentional

    n_unrecognized = df.loc[~is_teq & factor.isna(), UNITS_COL].unique()
    if len(n_unrecognized):
        raise SystemExit(f"Unrecognized unit(s) found, add to TO_KG or handle explicitly: {n_unrecognized}")

    for col in QUANTITY_COLS:
        kg_col = col + " (kg)"
        vals = pd.to_numeric(df[col], errors="coerce")
        df[kg_col] = vals * factor  # NaN for g TEQ rows -- left blank on purpose

    df["Unit_Type"] = is_teq.map({True: "TEQ (dioxins/furans, not a mass)", False: "mass"})

    df["Environmental_Releases_kg"] = (
        df[AIR_TOTAL + " (kg)"].fillna(0)
        + df[WATER_TOTAL + " (kg)"].fillna(0)
        + df[LAND_TOTAL + " (kg)"].fillna(0)
    )
    # For TEQ rows, Environmental_Releases_kg is meaningless (would be 0 from
    # the fillna) -- null it out explicitly so it can't be misread as "no release".
    df.loc[is_teq, "Environmental_Releases_kg"] = pd.NA

    df.to_csv(OUT, index=False, encoding="latin1")

    print(f"Rows: {len(df)}")
    print(f"Unique NPRI IDs (true facility count): {df[NPRI_ID_COL].nunique()}")
    print(f"Mass rows: {(~is_teq).sum()}  |  TEQ rows (excluded from kg totals): {is_teq.sum()}")
    print(f"Saved: {OUT}")


if __name__ == "__main__":
    main()