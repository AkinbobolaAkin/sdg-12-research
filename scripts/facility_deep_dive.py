"""
facility_deep_dive.py
Stage 4 granular deep-dive: reusable facility script.

Usage:
    python facility_deep_dive.py              # runs ALL facilities in the data
    python facility_deep_dive.py <NPRI_ID>     # runs just one facility

Example (CFB Gagetown only):
    python facility_deep_dive.py 5099

Example (UNB Facilities Management only):
    python facility_deep_dive.py 6069

Reads Capital_Region_Normalized.csv. With no argument, loops over every
distinct NPRI ID in the file and produces the full set of outputs below for
each one -- useful for generating the whole batch in one run once Stage 4
is underway. With an NPRI ID argument, restricts to that one facility --
useful when you're focused on a single deep-dive (e.g. re-running after a
data update, or iterating on one facility's chart).

For each facility, produces:
  - <slug>_substances.csv: every substance this facility reports, with
    total Environmental_Releases_kg (2020-2024) and per-year breakdown,
    sorted largest first.
  - <slug>_top_substances.png: horizontal bar chart of the facility's
    substances by total release (log scale if the range spans more than
    ~2 orders of magnitude, linear otherwise).

This intentionally does NOT categorize/bucket substances the way the
Nackawic-specific script does -- for a facility with a handful of
substances, the raw substance list is already readable, and inventing
categories for a small list adds noise rather than clarity.
"""

import sys
import re
import pandas as pd
import matplotlib.pyplot as plt
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "outputs", "charts")
DATA_DIR = os.path.join(PROJECT_ROOT, "data", "processed")
DEEP_DIVE_OUTPUT_DIR = os.path.join(DATA_DIR, "facility_deep_dives")

SRC = os.path.join(DATA_DIR, "Capital_Region_Normalized.csv")
NPRI_ID_COL = "ID INRP / NPRI ID"
FACILITY_COL = "Nom de l'installation / Facility Name"
YEAR_COL = "Année / Year"
SUBSTANCE_COL = "Nom de substance (Anglais) / Substance Name (English)"
RELEASES_COL = "Environmental_Releases_kg"


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def run_facility(df: pd.DataFrame, npri_id: int):
    fac = df[df[NPRI_ID_COL] == npri_id]
    if fac.empty:
        print(f"No rows found for NPRI ID {npri_id}. Skipping.")
        return

    facility_name = fac.sort_values(YEAR_COL)[FACILITY_COL].iloc[-1]
    slug = slugify(facility_name)

    totals = (
        fac.groupby(SUBSTANCE_COL)[RELEASES_COL]
        .sum(min_count=1)
        .dropna()
        .sort_values(ascending=False)
    )
    yearly = (
        fac.groupby([SUBSTANCE_COL, YEAR_COL])[RELEASES_COL]
        .sum(min_count=1)
        .unstack(YEAR_COL)
        .reindex(totals.index)
    )
    yearly.columns = [f"Releases_{int(y)}_kg" for y in yearly.columns]
    out = totals.rename("Total_2020_2024_kg").to_frame().join(yearly).reset_index()
    os.makedirs(DEEP_DIVE_OUTPUT_DIR, exist_ok=True)
    output_csv = os.path.join(DEEP_DIVE_OUTPUT_DIR, f"{slug}_substances.csv")
    out.to_csv(output_csv, index=False, encoding="latin1")

    print(f"\n=== Facility: {facility_name}  (NPRI ID {npri_id}) ===")
    print(f"Years in data: {int(fac[YEAR_COL].min())}-{int(fac[YEAR_COL].max())}")
    print(out.to_string(index=False))

    teq = fac[fac["Unit_Type"].str.startswith("TEQ", na=False)]
    if not teq.empty:
        print("\nAlso reports (TEQ units, not included in totals above):")
        print(teq.groupby([SUBSTANCE_COL, YEAR_COL])["Unités / Units"].first().to_string())

    n = len(totals)
    if n == 0:
        print("\nNo mass-based releases to chart (facility may report only TEQ substances or zero releases).")
        print(f"Saved: {output_csv}")
        return

    fig, ax = plt.subplots(figsize=(8, max(3, 0.4 * n)))
    plot_vals = totals.clip(lower=0.001)
    use_log = (totals.max() / max(totals[totals > 0].min(), 1e-9)) > 100 if (totals > 0).any() else False
    ax.barh(totals.index[::-1], plot_vals.values[::-1], color="#5b7a94", height=0.55)
    if use_log:
        ax.set_xscale("log")
    ax.set_xlabel(f"Total reported environmental releases, 2020-2024 (kg{', log scale' if use_log else ''})")
    ax.set_title(f"{facility_name} — reported substances, 2020-2024", loc="left", fontsize=11)
    for i, v in enumerate(totals.values[::-1]):
        ax.text(max(v, 0.001) * (1.15 if use_log else 1.0) + (0 if use_log else totals.max() * 0.01),
                 i, f"{v:,.2f} kg", va="center", fontsize=8.5)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, -0.02,
              "Source: Environment and Climate Change Canada, NPRI. Reported release quantity does not indicate exposure or health outcome.",
              fontsize=7, color="#666666")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    output_png = os.path.join(OUTPUT_DIR, f"{slug}_top_substances.png")
    fig.tight_layout()
    fig.savefig(output_png, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"\nSaved: {output_csv}, {output_png}")


def main():
    df = pd.read_csv(SRC, encoding="latin1")

    if len(sys.argv) == 1:
        ids = sorted(df[NPRI_ID_COL].unique())
        print(f"No NPRI ID given -- running all {len(ids)} facilities.\n")
        for npri_id in ids:
            run_facility(df, int(npri_id))
    elif len(sys.argv) == 2:
        run_facility(df, int(sys.argv[1]))
    else:
        raise SystemExit("Usage: python facility_deep_dive.py [NPRI_ID]")


if __name__ == "__main__":
    main()