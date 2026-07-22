"""
main.py — Orchestrator for the SDG12 / NPRI Capital Region pipeline.

Runs every stage in order, from raw NPRI downloads to final analysis
outputs. Each stage is a separate script in scripts/ — this file just
calls them in the correct sequence so the whole pipeline can be rebuilt
from scratch.

Usage:
    python main.py                # run everything
    python main.py --from 04      # resume from a specific stage (optional, see below)
"""

import subprocess
import sys

# Ordered list of (stage_id, script_path, description)
# Order reflects data dependencies, not just topic grouping:
#   - normalize.py must follow the two filter stages (it reads their output).
#   - facility_summary.py must run BEFORE regional_trend.py and charts.py,
#     since both of those read Facility_Summary.csv, which facility_summary.py
#     produces. (Previously regional_trend.py was scheduled at 04, ahead of
#     facility_summary.py at 05 -- that would fail looking for a file that
#     didn't exist yet.)
#   - facility_deep_dive.py, nackawic_substance_categories.py, and
#     nackawic_small_multiples.py only depend on Capital_Region_Normalized.csv
#     (stage 03), so they can run any time after that -- placed last since
#     they're the most granular/detailed outputs.
STAGES = [
    ("01", "scripts/pipeline.py",                       "Filter raw NPRI data to New Brunswick"),
    ("02", "scripts/capital_region_filter.py",           "Filter NB data to Capital Region cities"),
    ("03", "scripts/normalize.py",                        "Normalize units to kg, dedupe by NPRI ID"),
    ("04", "scripts/facility_summary.py",                 "Facility x year summary table"),
    ("05", "scripts/charts.py",                            "Stage 2: cross-facility comparison charts"),
    ("06", "scripts/regional_trend.py",                   "Stage 3: regional trend, with/without Nackawic"),
    ("07", "scripts/facility_deep_dive.py",               "Per-facility detailed breakdown"),
    ("08", "scripts/nackawic_substance_categories.py",    "Nackawic Mill: substances grouped by category"),
    ("09", "scripts/nackawic_small_multiples.py",         "Nackawic Mill: 5-year trend charts, key substances"),
]


def run_stage(stage_id, script_path, description):
    print(f"\n{'='*60}")
    print(f"Stage {stage_id}: {description}")
    print(f"Running {script_path}...")
    print("=" * 60)
    result = subprocess.run([sys.executable, script_path])
    if result.returncode != 0:
        print(f"\nSTAGE {stage_id} FAILED ({script_path}). Stopping pipeline.")
        sys.exit(1)


def main():
    start_from = None
    if "--from" in sys.argv:
        idx = sys.argv.index("--from")
        start_from = sys.argv[idx + 1]

    started = start_from is None
    for stage_id, script_path, description in STAGES:
        if not started:
            if stage_id == start_from:
                started = True
            else:
                continue
        run_stage(stage_id, script_path, description)

    print("\nPipeline complete.")


if __name__ == "__main__":
    main()