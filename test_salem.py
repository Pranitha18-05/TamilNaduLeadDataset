from services.overpass import get_all_businesses
import pandas as pd
import os


# ==========================================================
# Salem OSM Test
# ==========================================================

print("=" * 60)
print("Testing Salem, Tamil Nadu OSM Collection")
print("=" * 60)


# ----------------------------------------------------------
# Collect Salem businesses
# ----------------------------------------------------------

businesses = get_all_businesses("Salem")


print()
print("Businesses collected:", len(businesses))


# ----------------------------------------------------------
# Check results
# ----------------------------------------------------------

if not businesses:

    print("No businesses found.")
    print("Test failed.")

    raise SystemExit


# ----------------------------------------------------------
# Convert to DataFrame
# ----------------------------------------------------------

dataset = pd.DataFrame(businesses)


# ----------------------------------------------------------
# Create output folder if required
# ----------------------------------------------------------

os.makedirs(
    "output",
    exist_ok=True
)


# ----------------------------------------------------------
# Save corrected Salem data
# ----------------------------------------------------------

output_file = (
    "output/salem_corrected.xlsx"
)


dataset.to_excel(

    output_file,

    index=False

)


# ----------------------------------------------------------
# Display sample
# ----------------------------------------------------------

print()
print("=" * 60)

print("TEST COMPLETED")

print("=" * 60)

print(
    "Total businesses:",
    len(dataset)
)

print(
    "Output file:",
    output_file
)

print()
print("First 10 businesses:")

print(
    dataset[
        [
            "name",
            "city",
            "address",
            "latitude",
            "longitude"
        ]
    ].head(10)
)