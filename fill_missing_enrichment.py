import pandas as pd


# ==========================================================
# FILE
# ==========================================================

MASTER_FILE = "output/advanced_lead_scoring_ready.xlsx"


# ==========================================================
# COLUMNS TO FILL
# ==========================================================

COLUMNS = [
    "verified_website",
    "instagram_link",
    "facebook_link",
    "email"
]


# ==========================================================
# LOAD MASTER
# ==========================================================

print("=" * 70)
print("FILLING MISSING ENRICHMENT VALUES")
print("=" * 70)

print()
print("Loading master Excel...")

df = pd.read_excel(
    MASTER_FILE
)

print(
    "Total rows:",
    len(df)
)


# ==========================================================
# CHECK COLUMNS
# ==========================================================

for column in COLUMNS:

    if column not in df.columns:

        df[column] = ""


# ==========================================================
# FILL ONLY BLANK VALUES
# ==========================================================

for column in COLUMNS:

    blank_mask = (
        df[column].isna()
        |
        (
            df[column]
            .astype(str)
            .str.strip()
            .isin([
                "",
                "nan",
                "None",
                "null"
            ])
        )
    )

    count = blank_mask.sum()

    df.loc[
        blank_mask,
        column
    ] = "NOT FOUND"

    print(
        f"{column}: {count} blank values filled"
    )


# ==========================================================
# SAVE
# ==========================================================

df.to_excel(
    MASTER_FILE,
    index=False
)


# ==========================================================
# COMPLETED
# ==========================================================

print()
print("=" * 70)
print("COMPLETED")
print("=" * 70)

print()
print(
    "Existing websites, Instagram, Facebook and emails",
)

print(
    "were NOT overwritten."
)

print()
print(
    "Updated master:"
)

print(
    MASTER_FILE
)

print("=" * 70)
