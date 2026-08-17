import pandas as pd
import shutil
import os


# ==========================================================
# FILES
# ==========================================================

INPUT_FILE = "output/advanced_lead_scoring_ready.xlsx"

BACKUP_FILE = "output/advanced_lead_scoring_ready_backup.xlsx"

OUTPUT_FILE = "output/advanced_lead_scoring_ready.xlsx"


# ==========================================================
# LOAD MASTER
# ==========================================================

print("=" * 70)
print("MASTER DATA CLEANUP")
print("=" * 70)

print()
print("Loading master Excel...")

df = pd.read_excel(INPUT_FILE)

print(
    "Original rows:",
    len(df)
)


# ==========================================================
# BACKUP
# ==========================================================

print()
print("Creating backup...")

shutil.copy2(
    INPUT_FILE,
    BACKUP_FILE
)

print(
    "Backup created:",
    BACKUP_FILE
)


# ==========================================================
# NORMALIZE COLUMNS FOR CHECKING
# ==========================================================

main_category = (
    df["main_category"]
    .fillna("")
    .astype(str)
    .str.strip()
    .str.lower()
)

shop_type = (
    df["shop_type"]
    .fillna("")
    .astype(str)
    .str.strip()
    .str.lower()
)

shop_name = (
    df["shop_name"]
    .fillna("")
    .astype(str)
    .str.strip()
    .str.lower()
)


# ==========================================================
# REMOVE "OTHER" CATEGORY
# ==========================================================

other_mask = (
    (main_category == "other")
    |
    (shop_type == "other")
)


other_count = other_mask.sum()

print()
print(
    "Rows removed because of Other category:",
    other_count
)


# ==========================================================
# REMOVE PERMANENTLY CLOSED BUSINESS
# ==========================================================

closed_names = {
    "iyengar bakery"
}


closed_mask = shop_name.isin(
    closed_names
)


closed_count = closed_mask.sum()

print()
print(
    "Rows removed because permanently closed:",
    closed_count
)


# ==========================================================
# REMOVE UNWANTED AC WAITING HALL
# ==========================================================

waiting_hall_mask = (
    shop_name.str.contains(
        "ac waiting hall",
        case=False,
        na=False
    )
)


waiting_hall_count = waiting_hall_mask.sum()

print()
print(
    "AC Waiting Hall rows removed:",
    waiting_hall_count
)


# ==========================================================
# FINAL REMOVE MASK
# ==========================================================

remove_mask = (
    other_mask
    |
    closed_mask
    |
    waiting_hall_mask
)


removed_rows = df[
    remove_mask
].copy()


cleaned_df = df[
    ~remove_mask
].copy()


# ==========================================================
# REMOVE DUPLICATE BUSINESS RECORDS
# ==========================================================

before_duplicates = len(
    cleaned_df
)


cleaned_df = cleaned_df.drop_duplicates(
    subset=[
        "city",
        "shop_name",
        "address"
    ],
    keep="first"
)


duplicate_count = (
    before_duplicates
    - len(cleaned_df)
)


print()
print(
    "Duplicate business rows removed:",
    duplicate_count
)


# ==========================================================
# SAVE MASTER
# ==========================================================

cleaned_df.to_excel(
    OUTPUT_FILE,
    index=False
)


# ==========================================================
# SUMMARY
# ==========================================================

print()
print("=" * 70)
print("CLEANUP COMPLETED")
print("=" * 70)

print()
print(
    "Original rows:",
    len(df)
)

print(
    "Final rows:",
    len(cleaned_df)
)

print(
    "Total rows removed:",
    len(df) - len(cleaned_df)
)

print()
print(
    "Updated master:"
)

print(
    OUTPUT_FILE
)

print()
print(
    "Backup:"
)

print(
    BACKUP_FILE
)

print("=" * 70)