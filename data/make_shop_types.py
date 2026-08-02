import os
import pandas as pd

# 1. Ensure the data directory layout exists
os.makedirs("data", exist_ok=True)

# 2. Build the category cross-reference dataset
shop_data = {
    "Main Category": [
        "Traditional Retail", "Traditional Retail", "Traditional Retail", "Traditional Retail",
        "Traditional Retail", "Traditional Retail", "Traditional Retail", "Traditional Retail",
        "Specialized Retail", "Specialized Retail", "Specialized Retail", "Specialized Retail",
        "Specialized Retail", "Specialized Retail", "Specialized Retail", "Modern Retail",
        "Modern Retail", "Service", "Service", "Service", "Service", "Service"
    ],
    "Shop Type": [
        "Grocery Store", "Supermarket", "Bakery", "Butcher", "Greengrocer", "Seafood Shop",
        "Dairy Shop", "Tea Shop", "Hardware Store", "Electronics Store", "Mobile Phone Shop",
        "Furniture Store", "Jewellery Shop", "Clothing Store", "Shoe Store", "Department Store",
        "Mall Shop", "Hairdresser", "Beauty Salon", "Laundry", "Dry Cleaning", "Copy Shop"
    ],
    "OSM Tag": [
        "shop", "shop", "shop", "shop", "shop", "shop", "shop", "amenity",
        "shop", "shop", "shop", "shop", "shop", "shop", "shop", "shop",
        "shop", "shop", "shop", "shop", "shop", "shop"
    ],
    "OSM Value": [
        "convenience", "supermarket", "bakery", "butcher", "greengrocer", "seafood",
        "dairy", "cafe", "hardware", "electronics", "mobile_phone", "furniture",
        "jewellery", "clothes", "shoes", "department_store", "mall", "hairdresser",
        "beauty", "laundry", "dry_cleaning", "copyshop"
    ]
}

# 3. Compile and save to target directory
df = pd.DataFrame(shop_data)
df.to_csv("data/shop_types.csv", index=False)

print("🎉 Successfully created 'data/shop_types.csv'!")
