import pandas as pd


# ==========================================================
# FILES
# ==========================================================

INPUT_FILE = "output/advanced_lead_scoring_cleaned.xlsx"

OUTPUT_FILE = "output/advanced_lead_scoring_ready.xlsx"


# ==========================================================
# LOAD DATA
# ==========================================================

print()
print("=" * 70)
print("PHASE 9.0 - PART 2")
print("FINAL LEAD ORDERING")
print("=" * 70)

print()
print("Loading cleaned master...")

df = pd.read_excel(
    INPUT_FILE
)

original_count = len(df)

print(
    "Rows loaded:",
    original_count
)


# ==========================================================
# REQUIRED COLUMNS
# ==========================================================

required_columns = [
    "shop_name",
    "main_category",
    "shop_type",
    "website",
    "has_website",
    "lead_score",
    "lead_priority"
]


for column in required_columns:

    if column not in df.columns:

        raise ValueError(
            f"Required column missing: {column}"
        )


# ==========================================================
# NORMALIZE WEBSITE STATUS
# ==========================================================

def website_exists(value):

    if pd.isna(value):

        return False

    value = str(value).strip().lower()

    return value in [
        "true",
        "1",
        "yes",
        "found"
    ]


df["_website_exists"] = df[
    "has_website"
].apply(
    website_exists
)


# ==========================================================
# NORMALIZE PRIORITY
# ==========================================================

df["_priority"] = (
    df["lead_priority"]
    .fillna("LOW")
    .astype(str)
    .str.strip()
    .str.upper()
)


# ==========================================================
# SEARCH PRIORITY
# ==========================================================

def get_search_priority(row):

    priority = row["_priority"]

    website = row["_website_exists"]


    # ----------------------------------------------
    # HIGH PRIORITY + NO WEBSITE
    # ----------------------------------------------

    if priority == "HIGH" and not website:

        return 1


    # ----------------------------------------------
    # HIGH PRIORITY + WEBSITE
    # ----------------------------------------------

    if priority == "HIGH" and website:

        return 2


    # ----------------------------------------------
    # MEDIUM + NO WEBSITE
    # ----------------------------------------------

    if priority == "MEDIUM" and not website:

        return 3


    # ----------------------------------------------
    # MEDIUM + WEBSITE
    # ----------------------------------------------

    if priority == "MEDIUM" and website:

        return 4


    # ----------------------------------------------
    # LOW + NO WEBSITE
    # ----------------------------------------------

    if priority == "LOW" and not website:

        return 5


    # ----------------------------------------------
    # LOW + WEBSITE
    # ----------------------------------------------

    return 6


df["_search_priority"] = df.apply(
    get_search_priority,
    axis=1
)


# ==========================================================
# SORT
# ==========================================================

df = df.sort_values(

    by=[
        "_search_priority",
        "lead_score",
        "city",
        "shop_name"
    ],

    ascending=[
        True,
        False,
        True,
        True
    ]
)


# ==========================================================
# REMOVE TEMPORARY COLUMNS
# ==========================================================

df = df.drop(
    columns=[
        "_website_exists",
        "_priority",
        "_search_priority"
    ]
)


# ==========================================================
# SAFETY CHECK
# ==========================================================

if len(df) != original_count:

    raise RuntimeError(
        "ERROR: Row count changed during ordering."
    )


# ==========================================================
# SAVE
# ==========================================================

print()
print("Saving organized master...")

df.to_excel(
    OUTPUT_FILE,
    index=False
)


# ==========================================================
# VALIDATION
# ==========================================================

print()
print("=" * 70)

print("PHASE 9.0 PART 2 COMPLETED")

print("=" * 70)

print()
print(
    "Original rows:",
    original_count
)

print(
    "Final rows:",
    len(df)
)

print()
print("Lead priority distribution:")

print(
    df["lead_priority"]
    .value_counts()
)

print()
print("Website distribution:")

print(
    df["has_website"]
    .value_counts()
)

print()
print(
    "Output file:"
)

print(
    OUTPUT_FILE
)

print("=" * 70)