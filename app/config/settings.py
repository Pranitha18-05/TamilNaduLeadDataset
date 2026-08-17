from pathlib import Path

# ===============================
# PROJECT ROOT
# ===============================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

# ===============================
# INPUT FILE
# ===============================

INPUT_EXCEL = PROJECT_ROOT / "data" / "advanced_lead_scoring.xlsx"

# ===============================
# OUTPUT DIRECTORY
# ===============================

OUTPUT_FOLDER = PROJECT_ROOT / "output"

OUTPUT_FOLDER.mkdir(exist_ok=True)

# ===============================
# OUTPUT FILE
# ===============================

OUTPUT_EXCEL = OUTPUT_FOLDER / "enhanced_lead_dataset.xlsx"

# ===============================
# REQUEST SETTINGS
# ===============================

REQUEST_TIMEOUT = 10

USER_AGENT = (
    "LeadGenPlatform/1.0 "
    "(Production Dataset Generator)"
)