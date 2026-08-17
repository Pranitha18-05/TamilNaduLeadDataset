import pandas as pd
import shutil


# ==========================================================
# FILES
# ==========================================================

INPUT_FILE = "output/advanced_lead_scoring_salem_fixed.xlsx"

BACKUP_FILE = "output/advanced_lead_scoring_backup.xlsx"

OUTPUT_FILE = "output/advanced_lead_scoring_cleaned.xlsx"


# ==========================================================
# SETTINGS
# ==========================================================

# Obvious non-business / non-commercial entities
EXCLUDE_SHOP_TYPES = {

    "bus_stop",
    "bus_station",
    "railway_station",
    "station",
    "parking",
    "parking_space",

    "park",
    "playground",
    "garden",

    "school",
    "kindergarten",
    "college",
    "university",

    "place_of_worship",
    "temple",
    "church",
    "mosque",
    "shrine",

    "hospital",
    "grave_yard",
    "cemetery",

    "police",
    "fire_station",

    "post_office",

    "public_building",
    "government",
    "government_office",

    "toilet",
    "bench",
    "shelter",

    "well",
    "water_point",
    "drinking_water",

    "bridge",
    "road",

    "recycling",
    "waste_basket",

    "telephone",
    "vending_machine",

    "atm"
}


# Names that clearly don't represent a usable business
EXCLUDE_NAME_EXACT = {

    "",
    "unknown",
    "unnamed",
    "unknown location",
    "none",
    "nan",
    "null",
    "n/a",
    "na"
}


# ==========================================================
# BUSINESS TYPES THAT ARE STRONG LEADS
# ==========================================================

HIGH_VALUE_TYPES = {

    "restaurant",
    "cafe",
    "bakery",
    "confectionery",
    "pastry",
    "sweet shop",
    "sweets",

    "clothes",
    "clothing",
    "fashion",
    "boutique",

    "jewellery",
    "jewelry",

    "furniture",

    "electronics",
    "mobile phone",
    "computer",

    "beauty",
    "beauty salon",
    "hairdresser",
    "barber",

    "spa",

    "gym",
    "fitness",

    "hotel",
    "guest house",

    "travel agency",

    "photographer",

    "event",
    "event planner",

    "caterer",
    "catering",

    "interior design",

    "car",
    "car dealer",
    "car repair",

    "motorcycle",
    "motorcycle dealer",
    "motorcycle repair",

    "real estate",

    "florist",

    "gift",

    "optician",

    "clinic",
    "dentist",

    "pharmacy",

    "hardware",

    "furniture",

    "bookstore",
    "books",

    "sports",

    "pet",

    "shoe",
    "shoes",

    "supermarket",
    "convenience",

    "market",

    "craft"
}


# ==========================================================
# MEDIUM VALUE TYPES
# ==========================================================

MEDIUM_VALUE_TYPES = {

    "shop",
    "retail",
    "office",
    "professional",

    "wholesale",

    "laundry",
    "dry cleaning",

    "repair",

    "service",

    "manufacturing",

    "industrial",

    "printing",

    "car wash",

    "fuel",

    "bank",
    "insurance",

    "accountant",
    "lawyer",

    "architect",

    "consulting"
}


# ==========================================================
# LOAD DATA
# ==========================================================

print()
print("=" * 70)
print("PHASE 9.0 - MASTER DATA CLEANING")
print("=" * 70)

print()
print("Loading master Excel...")

df = pd.read_excel(INPUT_FILE)

print(
    "Original rows:",
    len(df)
)


# ==========================================================
# REQUIRED COLUMNS
# ==========================================================

required_columns = [
    "city",
    "tier",
    "main_category",
    "shop_type",
    "shop_name",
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
# BACKUP
# ==========================================================

print()
print("Creating backup...")

shutil.copy2(
    INPUT_FILE,
    BACKUP_FILE
)

print(
    "Backup:",
    BACKUP_FILE
)


# ==========================================================
# CLEAN TEXT VALUES
# ==========================================================

df["shop_name_clean"] = (
    df["shop_name"]
    .fillna("")
    .astype(str)
    .str.strip()
    .str.lower()
)


df["shop_type_clean"] = (
    df["shop_type"]
    .fillna("")
    .astype(str)
    .str.strip()
    .str.lower()
)


df["main_category_clean"] = (
    df["main_category"]
    .fillna("")
    .astype(str)
    .str.strip()
    .str.lower()
)


# ==========================================================
# IDENTIFY IRRELEVANT RECORDS
# ==========================================================

exclude_mask = (

    df["shop_name_clean"].isin(
        EXCLUDE_NAME_EXACT
    )

    |

    df["shop_type_clean"].isin(
        EXCLUDE_SHOP_TYPES
    )

    |

    df["main_category_clean"].isin(
        EXCLUDE_SHOP_TYPES
    )
)


excluded = df[
    exclude_mask
].copy()


df = df[
    ~exclude_mask
].copy()


print()
print(
    "Removed obvious non-business rows:",
    len(excluded)
)

print(
    "Remaining business rows:",
    len(df)
)


# ==========================================================
# CALCULATE BUSINESS PRIORITY
# ==========================================================

def get_priority(row):

    shop_type = str(
        row["shop_type"]
    ).strip().lower()

    category = str(
        row["main_category"]
    ).strip().lower()

    shop_name = str(
        row["shop_name"]
    ).strip().lower()


    # ----------------------------------------------
    # HIGH VALUE BUSINESS
    # ----------------------------------------------

    if (
        shop_type in HIGH_VALUE_TYPES
        or category in HIGH_VALUE_TYPES
    ):

        return "HIGH"


    # ----------------------------------------------
    # MEDIUM VALUE BUSINESS
    # ----------------------------------------------

    if (
        shop_type in MEDIUM_VALUE_TYPES
        or category in MEDIUM_VALUE_TYPES
    ):

        return "MEDIUM"


    # ----------------------------------------------
    # Generic but still potentially commercial
    # ----------------------------------------------

    if shop_name not in EXCLUDE_NAME_EXACT:

        return "LOW"


    return "EXCLUDE"


df["lead_priority"] = df.apply(
    get_priority,
    axis=1
)


# ==========================================================
# LEAD SCORE
# ==========================================================

def calculate_score(row):

    priority = row["lead_priority"]


    if priority == "HIGH":

        base_score = 80

    elif priority == "MEDIUM":

        base_score = 60

    elif priority == "LOW":

        base_score = 40

    else:

        base_score = 0


    # Website missing means stronger website prospect

    has_website = row["has_website"]


    if (
        pd.isna(has_website)
        or str(has_website).strip().lower()
        in ["false", "0", "no", ""]
    ):

        website_bonus = 20

    else:

        website_bonus = 0


    score = base_score + website_bonus


    return min(
        score,
        100
    )


df["lead_score"] = df.apply(
    calculate_score,
    axis=1
)


# ==========================================================
# PRIORITY ORDER
# ==========================================================

priority_order = {

    "HIGH": 1,
    "MEDIUM": 2,
    "LOW": 3,
    "EXCLUDE": 4
}


df["_priority_order"] = (
    df["lead_priority"]
    .map(priority_order)
    .fillna(4)
)


# ==========================================================
# SORT
# ==========================================================

df = df.sort_values(

    by=[
        "_priority_order",
        "lead_score"
    ],

    ascending=[
        True,
        False
    ]
)


# ==========================================================
# REMOVE INTERNAL TEMP COLUMNS
# ==========================================================

df = df.drop(
    columns=[
        "shop_name_clean",
        "shop_type_clean",
        "main_category_clean",
        "_priority_order"
    ]
)


# ==========================================================
# SAVE
# ==========================================================

print()
print("Saving cleaned master...")

df.to_excel(
    OUTPUT_FILE,
    index=False
)


# ==========================================================
# SUMMARY
# ==========================================================

print()
print("=" * 70)
print("PHASE 9.0 PART 1 COMPLETED")
print("=" * 70)

print()
print(
    "Original rows:",
    len(pd.read_excel(INPUT_FILE))
)

print(
    "Removed rows:",
    len(excluded)
)

print(
    "Final rows:",
    len(df)
)

print()
print("Lead priority:")

print(
    df["lead_priority"]
    .value_counts()
)

print()
print("Output:")

print(
    OUTPUT_FILE
)

print()
print("Backup:")

print(
    BACKUP_FILE
)

print("=" * 70)