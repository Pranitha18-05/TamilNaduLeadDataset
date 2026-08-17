import pandas as pd
import os


# ==========================================================
# FILES
# ==========================================================

MASTER_FILE = "output/advanced_lead_scoring_ready.xlsx"

SALEM_FILE = "output/salem_google_enriched.xlsx"

OUTPUT_FILE = "output/advanced_lead_scoring_ready.xlsx"

BACKUP_FILE = "output/advanced_lead_scoring_ready_before_salem_merge.xlsx"


# ==========================================================
# LOAD FILES
# ==========================================================

print("=" * 70)
print("PHASE 9.1 - PART 4")
print("MERGING VERIFIED SALEM RESULTS")
print("=" * 70)

print()
print("Loading master...")

master = pd.read_excel(
    MASTER_FILE
)

print(
    "Master rows:",
    len(master)
)

print()
print("Loading Salem results...")

salem = pd.read_excel(
    SALEM_FILE
)

print(
    "Salem rows:",
    len(salem)
)


# ==========================================================
# BACKUP MASTER
# ==========================================================

print()
print("Creating master backup...")

master.to_excel(
    BACKUP_FILE,
    index=False
)

print(
    "Backup created:",
    BACKUP_FILE
)


# ==========================================================
# REQUIRED COLUMNS
# ==========================================================

required_master = [
    "osm_id",
    "website",
    "verified_website",
    "has_website"
]

for column in required_master:

    if column not in master.columns:

        if column == "verified_website":

            master[column] = ""

        else:

            raise ValueError(
                f"Missing column in master: {column}"
            )


if "osm_id" not in salem.columns:

    raise ValueError(
        "osm_id column missing from Salem file"
    )


# ==========================================================
# NORMALIZE OSM ID
# ==========================================================

master["_merge_id"] = (
    master["osm_id"]
    .astype(str)
    .str.strip()
)

salem["_merge_id"] = (
    salem["osm_id"]
    .astype(str)
    .str.strip()
)


# ==========================================================
# MERGE SALEM RESULTS
# ==========================================================

updated_count = 0
website_count = 0
not_found_count = 0


for _, salem_row in salem.iterrows():

    merge_id = salem_row["_merge_id"]

    matching_indices = master.index[
        master["_merge_id"] == merge_id
    ].tolist()


    if not matching_indices:

        continue


    master_index = matching_indices[0]


    # ------------------------------------------------------
    # WEBSITE
    # ------------------------------------------------------

    website = salem_row.get(
        "website",
        ""
    )


    if pd.isna(website):

        website = ""

    website = str(
        website
    ).strip()


    # ------------------------------------------------------
    # NOT FOUND VALUES
    # ------------------------------------------------------

    invalid_values = {
        "",
        "none",
        "nan",
        "null",
        "not found",
        "false"
    }


    if website.lower() in invalid_values:

        website = ""

        master.loc[
            master_index,
            "website"
        ] = ""

        master.loc[
            master_index,
            "verified_website"
        ] = "NOT FOUND"

        master.loc[
            master_index,
            "has_website"
        ] = False

        not_found_count += 1


    else:

        # --------------------------------------------------
        # VERIFIED WEBSITE
        # --------------------------------------------------

        master.loc[
            master_index,
            "website"
        ] = website


        master.loc[
            master_index,
            "verified_website"
        ] = website


        master.loc[
            master_index,
            "has_website"
        ] = True


        website_count += 1


    updated_count += 1


# ==========================================================
# REMOVE TEMP COLUMN
# ==========================================================

master.drop(
    columns=["_merge_id"],
    inplace=True
)


# ==========================================================
# SAVE
# ==========================================================

master.to_excel(
    OUTPUT_FILE,
    index=False
)


# ==========================================================
# SUMMARY
# ==========================================================

print()
print("=" * 70)
print("SALEM MERGE COMPLETED")
print("=" * 70)

print()
print(
    "Master rows:",
    len(master)
)

print(
    "Salem rows checked:",
    len(salem)
)

print(
    "Rows updated:",
    updated_count
)

print(
    "Verified websites:",
    website_count
)

print(
    "Websites not found:",
    not_found_count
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