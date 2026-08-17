import os
import json
import pandas as pd

# ==========================================================
# CONFIGURATION
# ==========================================================
EXCEL_FILE = "output/advanced_lead_scoring2.xlsx"

# The file containing the flat JSON array provided by your AI
AI_RESPONSE_FILE = "output/verified_websites.json"


print()
print("=" * 70)
print("DYNAMIC COLUMNS INITIALIZATION & AI SYNC SYSTEM")
print("=" * 70)

# Check if the Excel source file exists
if not os.path.exists(EXCEL_FILE):
    print(f"Error: Could not locate master file at {EXCEL_FILE}")
    exit(1)

# Check if the AI input file exists
if not os.path.exists(AI_RESPONSE_FILE):
    print(f"Error: Missing response file template at {AI_RESPONSE_FILE}")
    print(f"Please create '{AI_RESPONSE_FILE}' and paste the flat JSON array provided by your AI inside it.")
    exit(1)

# Load dataset
dataset = pd.read_excel(EXCEL_FILE)
print("Excel Rows Loaded :", len(dataset))


# ==========================================================
# DYNAMICALLY CREATE & RE-CAST TARGET COLUMNS IF MISSING
# ==========================================================
required_columns = {
    "verified_website": "None",   # Fallback default value
    "website_status": "Not Found" # Fallback default value
}

columns_added = 0
for column, default_value in required_columns.items():
    if column not in dataset.columns:
        dataset[column] = default_value
        print(f"-> Missing Column Created: '{column}'")
        columns_added += 1

# Explicitly cast columns to generic string objects to completely block LossySetitemErrors
dataset["verified_website"] = dataset["verified_website"].astype(object)
dataset["website_status"] = dataset["website_status"].astype(object)

if columns_added > 0:
    print("New columns structurally mapped and typed as generic strings.")
else:
    print("Target tracking columns verified as already present.")


# ==========================================================
# PARSE AI RESULTS
# ==========================================================
try:
    with open(AI_RESPONSE_FILE, "r", encoding="utf-8") as f:
        ai_data = json.load(f)
except Exception as e:
    print(f"Error parsing JSON data inside '{AI_RESPONSE_FILE}': {e}")
    exit(1)

# Handle single dictionary wrapped strings vs standard arrays
if isinstance(ai_data, dict) and "verified_shops" in ai_data:
    ai_updates = ai_data["verified_shops"]
elif isinstance(ai_data, list):
    ai_updates = ai_data
else:
    ai_updates = [ai_data] if isinstance(ai_data, dict) else []

if not ai_updates:
    print("Error: Structure mismatch. No processable JSON array updates recognized.")
    exit(1)

print(f"Parsed {len(ai_updates)} verification entries from AI payload.")


# ==========================================================
# ROW PATCH ALLOCATION
# ==========================================================
applied_counter = 0

for entry in ai_updates:
    # Safely extract indices and clean keys
    row_idx = entry.get("excel_row_index")
    winner_url = str(entry.get("verified_website", "")).strip()
    match_status = str(entry.get("website_status", "Not Found")).strip()
    
    # Force explicit "None" fallback if string is blank or invalid
    if not winner_url or winner_url == "None" or winner_url.lower() in ["null", "nan", ""]:
        winner_url = "None"
    
    if row_idx is None:
        continue
        
    try:
        target_index = int(row_idx)
        
        # Prevent out-of-bounds array references if row sizes do not align
        if target_index < 0 or target_index >= len(dataset):
            print(f"   [Skipped] AI reference index {target_index} falls out of bounds.")
            continue
            
        # Write values safely into row targets
        dataset.at[target_index, "verified_website"] = winner_url
        dataset.at[target_index, "website_status"] = match_status
        applied_counter += 1
        
    except Exception as row_error:
        print(f"   Failed processing updates on index {row_idx}: {row_error}")


# ==========================================================
# EXCEL FLUSH SAVE
# ==========================================================
try:
    dataset.to_excel(EXCEL_FILE, index=False)
    print()
    print("=" * 70)
    print(f"SUCCESS: Successfully synchronized {applied_counter} updates into your Excel sheet!")
    print(f"Your Excel file is updated. Run your high-speed crawler next.")
    print("=" * 70)
except Exception as save_err:
    print(f"Critical write error: Ensure your Excel file isn't open in another application! Details: {save_err}")
