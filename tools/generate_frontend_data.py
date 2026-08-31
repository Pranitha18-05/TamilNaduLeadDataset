import json
import os

import pandas as pd


# ==========================================================
# FILE PATHS
# ==========================================================

MASTER_FILE = (
    "output/advanced_lead_scoring_ready.xlsx"
)

PUBLIC_FOLDER = "public"

JSON_FILE = (
    "public/businesses.json"
)


# ==========================================================
# USER-FACING COLUMNS
# osm_id is intentionally excluded
# ==========================================================

OUTPUT_COLUMNS = [

    "city",
    "tier",
    "main_category",
    "shop_type",
    "shop_name",
    "address",
    "phone",
    "website",
    "latitude",
    "longitude",
    "osm_type",
    "has_website",
    "lead_percentage",
    "lead_score",
    "lead_priority",
    "verified_website",
    "facebook_link",
    "instagram_link",
    "email"

]


# ==========================================================
# START
# ==========================================================

print()
print("=" * 70)
print("GENERATING FRONTEND DATA")
print("=" * 70)


# ==========================================================
# CHECK MASTER FILE
# ==========================================================

if not os.path.exists(MASTER_FILE):

    raise FileNotFoundError(
        f"Master Excel not found:\n{MASTER_FILE}"
    )


# ==========================================================
# CREATE PUBLIC FOLDER
# ==========================================================

os.makedirs(
    PUBLIC_FOLDER,
    exist_ok=True
)


# ==========================================================
# LOAD MASTER
# ==========================================================

print()
print("Loading master Excel...")

df = pd.read_excel(
    MASTER_FILE
)


print(
    "Master rows:",
    len(df)
)

print(
    "Master columns:",
    len(df.columns)
)


# ==========================================================
# HANDLE WEBSITE COLUMN SPELLING
# ==========================================================

if (
    "verified_website" not in df.columns
    and
    "verfied_website" in df.columns
):

    df["verified_website"] = df[
        "verfied_website"
    ]


# ==========================================================
# CHECK REQUIRED COLUMNS
# ==========================================================

missing_columns = [

    column
    for column in OUTPUT_COLUMNS
    if column not in df.columns

]


if missing_columns:

    raise ValueError(
        "Missing columns in master Excel:\n"
        + "\n".join(missing_columns)
    )


# ==========================================================
# SELECT USER-FACING COLUMNS ONLY
# ==========================================================

frontend_df = df[
    OUTPUT_COLUMNS
].copy()


# ==========================================================
# CLEAN VALUES
# ==========================================================

frontend_df = frontend_df.fillna("")


# ----------------------------------------------------------
# Convert boolean-like values consistently
# ----------------------------------------------------------

if "has_website" in frontend_df.columns:

    frontend_df["has_website"] = (
        frontend_df["has_website"]
        .apply(
            lambda value:
                bool(value)
                if isinstance(value, bool)
                else str(value).strip().lower()
                in {
                    "true",
                    "1",
                    "yes"
                }
        )
    )


# ==========================================================
# CONVERT TO JSON RECORDS
# ==========================================================

records = frontend_df.to_dict(
    orient="records"
)


# ==========================================================
# WRITE JSON
# ==========================================================

print()
print("Writing frontend JSON...")

with open(
    JSON_FILE,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        records,
        file,
        ensure_ascii=False,
        indent=2
    )


# ==========================================================
# VALIDATION
# ==========================================================

with open(
    JSON_FILE,
    "r",
    encoding="utf-8"
) as file:

    test_records = json.load(file)


if len(test_records) != len(frontend_df):

    raise RuntimeError(
        "JSON row count does not match master Excel."
    )


for record in test_records:

    if "osm_id" in record:

        raise RuntimeError(
            "osm_id was incorrectly included in JSON."
        )


# ==========================================================
# SUMMARY
# ==========================================================

print()
print("=" * 70)

print("FRONTEND DATA CREATED")

print("=" * 70)

print()
print(
    "Master rows:",
    len(df)
)

print(
    "JSON rows:",
    len(test_records)
)

print(
    "JSON columns:",
    len(OUTPUT_COLUMNS)
)

print()
print(
    "Output:"
)

print(
    JSON_FILE
)

print()
print(
    "User-facing columns:"
)

for column in OUTPUT_COLUMNS:

    print(
        f" - {column}"
    )

print()
print("=" * 70)