import pandas as pd

from services.overpass import get_all_businesses


# ==========================================================
# Read input files
# ==========================================================

cities_df = pd.read_csv(
    "data/cities.csv"
)


shop_types_df = pd.read_csv(
    "data/shop_types.csv"
)



# ==========================================================
# Create OSM lookup dictionary
# ==========================================================

osm_lookup = {}


for _, row in shop_types_df.iterrows():

    key = (
        row["OSM Tag"],
        row["OSM Value"]
    )


    osm_lookup[key] = {

        "main_category":
            row["Main Category"],

        "shop_type":
            row["Shop Type"]
    }



print(
    "Classification Rules Loaded:",
    len(osm_lookup)
)



# ==========================================================
# Master dataset list
# ==========================================================

all_shops = []



# ==========================================================
# Process every city
# ==========================================================

for _, city_row in cities_df.iterrows():


    city = city_row["City"]

    tier = city_row["Tier"]


    print("\n")
    print("="*60)

    print(
        "Processing City:",
        city
    )

    print("="*60)



    # ------------------------------------------------------
    # ONE API CALL PER CITY
    # ------------------------------------------------------

    businesses = get_all_businesses(
        city
    )


    print(
        "Businesses Found:",
        len(businesses)
    )



    # ------------------------------------------------------
    # Classify businesses
    # ------------------------------------------------------

    for business in businesses:



        matched = False



        # Check shop tag

        if (
            "shop",
            business["osm_shop"]
        ) in osm_lookup:


            rule = osm_lookup[

                (
                    "shop",
                    business["osm_shop"]
                )
            ]

            matched = True



        # Check amenity

        elif (
            "amenity",
            business["osm_amenity"]
        ) in osm_lookup:


            rule = osm_lookup[

                (
                    "amenity",
                    business["osm_amenity"]
                )
            ]

            matched = True



        # Check office

        elif (
            "office",
            business["osm_office"]
        ) in osm_lookup:


            rule = osm_lookup[

                (
                    "office",
                    business["osm_office"]
                )
            ]

            matched = True



        # Check craft

        elif (
            "craft",
            business["osm_craft"]
        ) in osm_lookup:


            rule = osm_lookup[

                (
                    "craft",
                    business["osm_craft"]
                )
            ]

            matched = True



        # Save only businesses
        # present in our categories

        if matched:


            business["tier"] = tier


            business["main_category"] = (
                rule["main_category"]
            )


            business["shop_type"] = (
                rule["shop_type"]
            )


            all_shops.append(
                business
            )



    print(
        "Matched Shops:",
        len(all_shops)
    )




# ==========================================================
# Final Testing Output
# ==========================================================


print("\n")
print("="*60)

print(
    "DATA COLLECTION COMPLETE"
)

print(
    "Total Classified Shops:",
    len(all_shops)
)

print("="*60)

#print("\nFirst 5 Records:\n")

#for shop in all_shops[:5]:

#    print(shop)

#    print("-"*60)

# ==========================================================
# Convert list to DataFrame
# ==========================================================

dataset = pd.DataFrame(all_shops)
print("\nDataFrame Created Successfully")
print(dataset.shape)
print("\nFirst 5 Rows:\n")
print(dataset.head())
print("\nAvailable Columns:")
print(dataset.columns.tolist())
dataset.rename(
    columns={
        "name":"shop_name"
    },
    inplace=True
)
final_columns = [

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

    "osm_id",

    "osm_type"

]
dataset = dataset[final_columns]
dataset.to_excel(

    "output/tamilnadu_business_dataset.xlsx",

    index=False

)
print("\nExcel file created successfully!")

print(
    "Total Rows:",
    len(dataset)
)