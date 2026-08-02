import pandas as pd

input_file = "output/tamilnadu_business_dataset.xlsx"
dataset = pd.read_excel(input_file)
print("Original Rows:", len(dataset))

print("\nMissing Values:")
print(dataset.isnull().sum())

dataset.drop_duplicates(
    inplace=True
)
dataset.drop_duplicates(
    subset=[
        "shop_name",
        "city",
        "phone"
    ],
    inplace=True
)
print(
    "After Duplicate Removal:",
    len(dataset)
)
text_columns = [
    "shop_name",
    "address",
    "phone",
    "website"
]
for col in text_columns:

    dataset[col] = (
        dataset[col]
        .fillna("None")
        .astype(str)
        .str.strip()
    )
dataset["address"] = dataset.apply(

    lambda row:

    row["address"]

    if row["address"] != "None"

    else

    f"Location: {row['latitude']}, {row['longitude']}",

    axis=1
)
def has_website(value):

    if value == "None":
        return False

    if value.strip() == "":
        return False

    return True
dataset["has_website"] = dataset["website"].apply(
    has_website
)
def calculate_lead_percentage(row):

    if row["has_website"]:

        return 20

    else:

        return 80
dataset["lead_percentage"] = dataset.apply(
    calculate_lead_percentage,
    axis=1
)
dataset.to_excel(

    "output/final_leads_dataset.xlsx",

    index=False

)