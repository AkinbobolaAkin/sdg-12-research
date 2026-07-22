import os

# This file's location tells us where the project root is
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)

DATA_RAW = os.path.join(PROJECT_ROOT, "data", "raw")
DATA_PROCESSED = os.path.join(PROJECT_ROOT, "data", "processed")
FACILITY_DEEP_DIVES = os.path.join(DATA_PROCESSED, "facility_deep_dives")
OUTPUTS_CHARTS = os.path.join(PROJECT_ROOT, "outputs", "charts")

# Ensure these folders exist so scripts never crash on a missing directory
for folder in [DATA_RAW, DATA_PROCESSED, FACILITY_DEEP_DIVES, OUTPUTS_CHARTS]:
    os.makedirs(folder, exist_ok=True)
