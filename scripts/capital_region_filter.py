"""
Capital Region Filter
Takes normalized NB_<year>.csv files (output of pipeline.py) and filters
down to Capital Region cities only, then summarizes distinct facilities.

Usage:
    1. Make sure pipeline.py has already been run (produces NB_<year>.csv files)
    2. Update CAPITAL_REGION_CITIES below if new communities are added
    3. Run: python capital_region_filter.py
    4. Output: Capital_Region_All_Years.csv + a printed facility summary
"""

import pandas as pd
import glob
import os

# ---- CONFIG ----
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)

INPUT_DIR = os.path.join(PROJECT_ROOT, "data", "processed")
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "data", "processed", "Capital_Region_All_Years.csv")
ENCODING = "latin1"

# Update this list if the Capital Region's known reporting communities change
CAPITAL_REGION_CITIES = ["FREDERICTON", "OROMOCTO", "LINCOLN", "NACKAWIC"]


def find_column(df, keyword):
    matches = [c for c in df.columns if keyword.lower() in c.lower()]
    if not matches:
        raise ValueError(f"No column found containing '{keyword}'. "
                          f"Available columns: {df.columns.tolist()}")
    return matches[0]


def main():
    files = glob.glob(os.path.join(INPUT_DIR, "NB_*.csv"))
    print(f"Found {len(files)} NB files: {files}\n")

    all_rows = []

    for f in files:
        df = pd.read_csv(f, encoding=ENCODING, low_memory=False)
        city_col = find_column(df, "City") if any("City" in c for c in df.columns) else find_column(df, "Ville")

        cr_df = df[df[city_col].isin(CAPITAL_REGION_CITIES)]
        all_rows.append(cr_df)
        print(f"{f}: {len(cr_df)} Capital Region rows")

    combined = pd.concat(all_rows, ignore_index=True)
    combined.to_csv(OUTPUT_FILE, index=False, encoding=ENCODING)
    print(f"\nTotal Capital Region rows across all years: {len(combined)}")
    print(f"Saved combined file to {OUTPUT_FILE}\n")

    # --- Distinct facility summary ---
    facility_col = find_column(combined, "Facility") if any("Facility" in c for c in combined.columns) else find_column(combined, "installation")
    company_col = find_column(combined, "Company") if any("Company" in c for c in combined.columns) else find_column(combined, "Entreprise")
    city_col = find_column(combined, "City") if any("City" in c for c in combined.columns) else find_column(combined, "Ville")

    distinct_facilities = combined[[facility_col, company_col, city_col]].drop_duplicates()
    print(f"Distinct facilities found: {len(distinct_facilities)}\n")
    print(distinct_facilities.to_string(index=False))


if __name__ == "__main__":
    main()