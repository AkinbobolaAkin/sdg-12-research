import pandas as pd
import glob

CAPITAL_REGION_CITIES = ["FREDERICTON", "OROMOCTO", "LINCOLN", "NACKAWIC"]

files = glob.glob("NPRI_DATASETS/NB_*.csv")

all_rows = []

for f in files:
    df = pd.read_csv(f, encoding='latin1', low_memory=False)
    city_col = [c for c in df.columns if "Ville" in c or "City" in c][0]

    cr_df = df[df[city_col].isin(CAPITAL_REGION_CITIES)]
    all_rows.append(cr_df)

    print(f"{f}: {len(cr_df)} Capital Region rows")

combined = pd.concat(all_rows, ignore_index=True)
combined.to_csv("NPRI_DATASETS/Capital_Region_All_Years.csv", index=False, encoding='latin1')

print(f"\nTotal Capital Region rows across all years: {len(combined)}")

# Show distinct facilities (not just rows, since one facility has many substance rows)
facility_col = [c for c in combined.columns if "Nom de l'installation" in c or "Facility" in c][0]
company_col = [c for c in combined.columns if "Entreprise" in c or "Company" in c][0]
city_col = [c for c in combined.columns if "Ville" in c or "City" in c][0]

distinct_facilities = combined[[facility_col, company_col, city_col]].drop_duplicates()
print(f"\nDistinct facilities found: {len(distinct_facilities)}\n")
print(distinct_facilities.to_string(index=False))