import pandas as pd
import shutil


# ==========================================================
# FILE PATHS
# ==========================================================

MASTER_FILE = "output/jspreadsheet.xlsx"

SALEM_FILE = "output/salem_corrected.xlsx"

SHOPS_FILE = "data/shop_types.csv"

CITY_FILE = "data/cities.csv"

BACKUP_FILE = "output/advanced_lead_scoring_backup.xlsx"

OUTPUT_FILE = "output/advanced_lead_scoring_salem_fixed.xlsx"


# ==========================================================
# LOAD MASTER
# ==========================================================

print("=" * 70)
print("SALEM DATA REPLACEMENT")
print("=" * 70)

print("\nLoading master Excel...")

master = pd.read_excel(MASTER_FILE)

print("Master rows:", len(master))


# ==========================================================
# LOAD CORRECTED SALEM
# ==========================================================

print("\nLoading corrected Salem data...")

salem = pd.read_excel(SALEM_FILE)

print("Raw Salem rows:", len(salem))


# ==========================================================
# LOAD CLASSIFICATION RULES
# ==========================================================

print("\nLoading shops.csv...")

shops_df = pd.read_csv(SHOPS_FILE)

osm_lookup = {}

for _, row in shops_df.iterrows():

    key = (
        str(row["OSM Tag"]).strip().lower(),
        str(row["OSM Value"]).strip().lower()
    )

    osm_lookup[key] = {
        "main_category": str(
            row["Main Category"]
        ).strip(),

        "shop_type": str(
            row["Shop Type"]
        ).strip()
    }


print(
    "Classification rules loaded:",
    len(osm_lookup)
)


# ==========================================================
# GET SALEM TIER
# ==========================================================

cities_df = pd.read_csv(CITY_FILE)

salem_rows = cities_df[
    cities_df["City"]
    .astype(str)
    .str.strip()
    .str.lower()
    == "salem"
]

if len(salem_rows) > 0:

    salem_tier = str(
        salem_rows.iloc[0]["Tier"]
    ).strip()

else:

    salem_tier = "Tier 2"


print(
    "Salem Tier:",
    salem_tier
)


# ==========================================================
# HELPER
# ==========================================================

def clean_value(value):

    if pd.isna(value):
        return ""

    return str(value).strip()


# ==========================================================
# PROCESS SALEM
# ==========================================================

classified_salem = []

matched_count = 0
unmatched_count = 0


print("\nProcessing Salem businesses...")


for _, business in salem.iterrows():

    # ------------------------------------------------------
    # OSM VALUES
    # ------------------------------------------------------

    osm_shop = clean_value(
        business.get("osm_shop", "")
    ).lower()

    osm_amenity = clean_value(
        business.get("osm_amenity", "")
    ).lower()

    osm_office = clean_value(
        business.get("osm_office", "")
    ).lower()

    osm_craft = clean_value(
        business.get("osm_craft", "")
    ).lower()


    # ------------------------------------------------------
    # CLASSIFICATION
    # ------------------------------------------------------

    rule = None

    matched_osm_value = ""


    # SHOP

    if (
        "shop",
        osm_shop
    ) in osm_lookup:

        rule = osm_lookup[
            (
                "shop",
                osm_shop
            )
        ]

        matched_osm_value = osm_shop


    # AMENITY

    elif (
        "amenity",
        osm_amenity
    ) in osm_lookup:

        rule = osm_lookup[
            (
                "amenity",
                osm_amenity
            )
        ]

        matched_osm_value = osm_amenity


    # OFFICE

    elif (
        "office",
        osm_office
    ) in osm_lookup:

        rule = osm_lookup[
            (
                "office",
                osm_office
            )
        ]

        matched_osm_value = osm_office


    # CRAFT

    elif (
        "craft",
        osm_craft
    ) in osm_lookup:

        rule = osm_lookup[
            (
                "craft",
                osm_craft
            )
        ]

        matched_osm_value = osm_craft


    # ------------------------------------------------------
    # USE CLASSIFICATION IF AVAILABLE
    # ------------------------------------------------------

    if rule is not None:

        main_category = rule["main_category"]

        shop_type = rule["shop_type"]

        matched_count += 1


    # ------------------------------------------------------
    # FALLBACK FOR UNMATCHED OSM TYPES
    # ------------------------------------------------------

    else:

        unmatched_count += 1

        main_category = "Other"

        if matched_osm_value:

            shop_type = matched_osm_value.replace(
                "_",
                " "
            ).title()

        else:

            shop_type = "Other"


    # ======================================================
    # WEBSITE
    # ======================================================

    website = clean_value(
        business.get("website", "")
    )


    if website:

        has_website = True

    else:

        has_website = False


    # ======================================================
    # LEAD SCORE
    # ======================================================

    # Tier points

    if salem_tier.lower() == "tier 1":

        tier_points = 3

    else:

        tier_points = 2


    # Category points

    if main_category.lower() == "specialized retail":

        category_points = 2

    else:

        category_points = 1


    # Website points

    if has_website:

        website_points = 0

    else:

        website_points = 4


    total_score = (
        tier_points
        + category_points
        + website_points
    )


    # Maximum score = 9

    lead_score = round(
        (total_score / 9) * 100,
        2
    )


    # ======================================================
    # LEAD PERCENTAGE
    # ======================================================

    if has_website:

        lead_percentage = 20

    else:

        lead_percentage = 80


    # ======================================================
    # LEAD PRIORITY
    # ======================================================

    if lead_score >= 66.67:

        lead_priority = "Hot"

    elif lead_score >= 44.44:

        lead_priority = "Warm"

    else:

        lead_priority = "Cold"


    # ======================================================
    # CREATE RECORD
    # ======================================================

    record = {

        "city":
            "Salem",

        "tier":
            salem_tier,

        "main_category":
            main_category,

        "shop_type":
            shop_type,

        "shop_name":
            clean_value(
                business.get(
                    "name",
                    ""
                )
            ),

        "address":
            clean_value(
                business.get(
                    "address",
                    ""
                )
            ),

        "phone":
            clean_value(
                business.get(
                    "phone",
                    ""
                )
            ),

        "website":
            website,

        "latitude":
            business.get(
                "latitude",
                ""
            ),

        "longitude":
            business.get(
                "longitude",
                ""
            ),

        "osm_id":
            business.get(
                "osm_id",
                ""
            ),

        "osm_type":
            clean_value(
                business.get(
                    "osm_type",
                    ""
                )
            ),

        "has_website":
            has_website,

        "lead_percentage":
            lead_percentage,

        "lead_score":
            lead_score,

        "lead_priority":
            lead_priority
    }


    classified_salem.append(
        record
    )


# ==========================================================
# CREATE SALEM DATAFRAME
# ==========================================================

salem_final = pd.DataFrame(
    classified_salem
)


print("\n" + "=" * 70)

print("SALEM PROCESSING COMPLETE")

print("=" * 70)

print(
    "Raw Salem rows:",
    len(salem)
)

print(
    "Matched classifications:",
    matched_count
)

print(
    "Unmatched classifications:",
    unmatched_count
)

print(
    "Final Salem rows:",
    len(salem_final)
)


# ==========================================================
# SAFETY CHECK
# ==========================================================

if len(salem_final) != len(salem):

    print("\nERROR: Salem rows were lost.")

    raise SystemExit


# ==========================================================
# REMOVE OLD SALEM
# ==========================================================

master_city = (
    master["city"]
    .astype(str)
    .str.strip()
    .str.lower()
)


old_salem_count = (
    master_city == "salem"
).sum()


print(
    "\nOld Salem rows:",
    old_salem_count
)


master_without_salem = master[
    master_city != "salem"
].copy()


# ==========================================================
# MATCH COLUMNS
# ==========================================================

for column in master_without_salem.columns:

    if column not in salem_final.columns:

        salem_final[column] = ""


for column in salem_final.columns:

    if column not in master_without_salem.columns:

        master_without_salem[column] = ""


# Keep master column order

salem_final = salem_final[
    master_without_salem.columns
]


# ==========================================================
# COMBINE
# ==========================================================

final_dataset = pd.concat(
    [
        master_without_salem,
        salem_final
    ],
    ignore_index=True
)


# ==========================================================
# BACKUP ORIGINAL
# ==========================================================

print("\nCreating backup...")

shutil.copy2(
    MASTER_FILE,
    BACKUP_FILE
)


print(
    "Backup created:",
    BACKUP_FILE
)


# ==========================================================
# SAVE
# ==========================================================

final_dataset.to_excel(
    OUTPUT_FILE,
    index=False
)


# ==========================================================
# VALIDATION
# ==========================================================

final_city = (
    final_dataset["city"]
    .astype(str)
    .str.strip()
    .str.lower()
)


final_salem_count = (
    final_city == "salem"
).sum()


print("\n" + "=" * 70)

print("FINAL VALIDATION")

print("=" * 70)

print(
    "Original master rows:",
    len(master)
)

print(
    "Old Salem removed:",
    old_salem_count
)

print(
    "Corrected Salem added:",
    len(salem_final)
)

print(
    "Final master rows:",
    len(final_dataset)
)

print(
    "Final Salem rows:",
    final_salem_count
)

print(
    "\nExpected Salem:",
    len(salem)
)

print(
    "Actual Salem:",
    final_salem_count
)


# ==========================================================
# SCORE SUMMARY
# ==========================================================

print("\nSalem Lead Priority:")

print(
    salem_final["lead_priority"]
    .value_counts()
)


print("\nWebsite Status:")

print(
    salem_final["has_website"]
    .value_counts()
)


# ==========================================================
# FINAL CHECK
# ==========================================================

if final_salem_count != len(salem):

    print(
        "\nERROR: Salem count mismatch!"
    )

    raise SystemExit


print("\n" + "=" * 70)

print("SALEM REPLACEMENT SUCCESSFUL")

print("=" * 70)

print(
    "\nOutput:",
    OUTPUT_FILE
)

print(
    "Backup:",
    BACKUP_FILE
)

print("=" * 70)