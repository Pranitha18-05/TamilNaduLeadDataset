import re
import pandas as pd


# ==========================================================
# Clean individual text fields
# ==========================================================

def clean_text(value):

    if pd.isna(value):
        return ""

    value = str(value).strip()

    if value == "":
        return ""

    value_lower = value.lower()

    # Remove invalid placeholders
    invalid_values = [
        "none",
        "nan",
        "null",
        "unknown",
        "unknown location"
    ]

    if value_lower in invalid_values:
        return ""

    # Remove "Location:"
    value = value.replace("Location:", "")

    # Remove GPS coordinates
    value = re.sub(
        r"-?\d+\.\d+\s*,\s*-?\d+\.\d+",
        "",
        value
    )

    # Remove extra spaces
    value = " ".join(value.split())

    return value.strip()


# ==========================================================
# Build Search Query
# ==========================================================

def build_query(shop_name, city, address=None):

    shop_name = clean_text(shop_name)
    city = clean_text(city)
    address = clean_text(address)

    # Skip businesses without a meaningful name
    if shop_name == "":
        return None

    query_parts = [shop_name]

    if address:
        query_parts.append(address)

    if city:
        query_parts.append(city)

    return " ".join(query_parts)