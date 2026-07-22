"""
NPRI Data Pipeline
Takes raw NPRI yearly CSVs and produces normalized, New Brunswick-filtered files.

Usage:
    1. Drop raw NPRI CSVs into RAW_DIR (named however you like, e.g. 2025.csv)
    2. Run: python pipeline.py
    3. Output: cleaned NB_<year>.csv files in OUTPUT_DIR
"""

import pandas as pd
import glob
import os

# ---- CONFIG ----
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
RAW_DIR = os.path.join(PROJECT_ROOT, "data", "raw")          # folder containing raw yearly CSVs
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "data", "processed")       # where to save NB_<year>.csv files
ENCODING = "latin1"
PROVINCE_TARGET = "NB"             # value to match in the province column


def find_column(df, keyword):
    """Find a column by partial name match (handles bilingual headers)."""
    matches = [c for c in df.columns if keyword.lower() in c.lower()]
    if not matches:
        raise ValueError(f"No column found containing '{keyword}'. "
                          f"Available columns: {df.columns.tolist()}")
    return matches[0]


def process_file(filepath):
    year_label = os.path.splitext(os.path.basename(filepath))[0]

    # Skip files that are already outputs from a previous run
    if year_label.startswith("NB_") or year_label.startswith("Capital_Region"):
        return None

    print(f"Processing {filepath}...")
    df = pd.read_csv(filepath, encoding=ENCODING, low_memory=False)

    # --- Filter to target province ---
    province_col = find_column(df, "Province")
    df = df[df[province_col].astype(str).str.strip().str.upper() == PROVINCE_TARGET]

    if df.empty:
        print(f"  WARNING: no rows matched province '{PROVINCE_TARGET}' in {filepath}")
        return None

    # --- Normalize city column ---
    city_col = find_column(df, "City") if any("City" in c for c in df.columns) else find_column(df, "Ville")
    df[city_col] = df[city_col].astype(str).str.strip().str.upper()

    # --- Save ---
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = os.path.join(OUTPUT_DIR, f"NB_{year_label}.csv")
    df.to_csv(out_path, index=False, encoding=ENCODING)
    print(f"  -> {len(df)} rows saved to {out_path}")
    return out_path


def main():
    raw_files = glob.glob(os.path.join(RAW_DIR, "*.csv"))
    print(f"Found {len(raw_files)} files in {RAW_DIR}\n")

    outputs = []
    for f in raw_files:
        result = process_file(f)
        if result:
            outputs.append(result)

    print(f"\nDone. Produced {len(outputs)} normalized NB files:")
    for o in outputs:
        print(f"  {o}")


if __name__ == "__main__":
    main()