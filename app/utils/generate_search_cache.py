import os
import json
import pandas as pd
from datetime import datetime


# ==========================================================
# File Paths
# ==========================================================

INPUT_FILE = "output/advanced_lead_scoring.xlsx"

CACHE_FOLDER = "cache"


# ==========================================================
# Create cache folder if not exists
# ==========================================================

os.makedirs(CACHE_FOLDER, exist_ok=True)


# ==========================================================
# Read Excel
# ==========================================================

dataset = pd.read_excel(INPUT_FILE)

print("Businesses Loaded :", len(dataset))


# ==========================================================
# Group by City
# ==========================================================

grouped = dataset.groupby("city")


# ==========================================================
# Process Every City
# ==========================================================

for city, city_df in grouped:

    print(f"\nProcessing : {city}")

    businesses = []


    # ------------------------------------------------------
    # Process Every Business
    # ------------------------------------------------------

    for _, row in city_df.iterrows():

        shop_name = str(row["shop_name"]).strip()

        address = ""

        if pd.notna(row["address"]):

            address = str(row["address"]).strip()


        # ----------------------------------------------
        # Build Search Query
        # ----------------------------------------------

        if address == "" or address.lower() == "none":

            query = f"{shop_name} {city}"

        else:

            query = f"{shop_name} {address} {city}"


        business = {

    "osm_id": int(row["osm_id"]),

    "shop_name": shop_name,

    "city": city,

    "address": address,

    "latitude": row["latitude"],

    "longitude": row["longitude"],

    "search_query": query,

    "search_results": [],

    "status": "pending",

    "last_updated": None,

    "error": None

}

        businesses.append(business)


    # ------------------------------------------------------
    # JSON Structure
    # ------------------------------------------------------

    city_json = {

        "city": city,

        "generated_on": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),

        "total_businesses": len(businesses),

        "businesses": businesses

    }


    # ------------------------------------------------------
    # Save JSON
    # ------------------------------------------------------

    filename = city.replace(" ", "_") + ".json"

    output_path = os.path.join(

        CACHE_FOLDER,

        filename

    )

    with open(

        output_path,

        "w",

        encoding="utf-8"

    ) as file:

        json.dump(

            city_json,

            file,

            indent=4,

            ensure_ascii=False

        )


    print("Saved :", filename)


print("\nSearch Cache Generated Successfully.")