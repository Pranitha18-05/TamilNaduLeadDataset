import pandas as pd

dataset = pd.read_excel(
    "output/final_leads_dataset.xlsx"
)
print(
    "Rows:",
    len(dataset)
)
def website_score(row):

    if row["has_website"] == False:
        return 40

    return 0


dataset["website_score"] = dataset.apply(
    website_score,
    axis=1
)
def phone_score(row):

    if row["phone"] != "None":
        return 15

    return 0


dataset["phone_score"] = dataset.apply(
    phone_score,
    axis=1
)
def city_score(row):

    if row["tier"] == "Tier 1":
        return 20

    elif row["tier"] == "Tier 2":
        return 10

    return 0


dataset["city_score"] = dataset.apply(
    city_score,
    axis=1
)
high_value_categories = [

    "Modern Organized Retail",

    "Specialized Retail",

    "Service-Oriented Shops"

]
def category_score(row):

    if row["main_category"] in high_value_categories:

        return 15

    return 5
dataset["category_score"] = dataset.apply(
    category_score,
    axis=1
)
dataset["lead_score"] = (

    (
        dataset["website_score"]
        +
        dataset["phone_score"]
        +
        dataset["city_score"]
        +
        dataset["category_score"]
    )

    / 90

) * 100

dataset["lead_score"] = dataset["lead_score"].round(2)
def priority(score):

    if score >= 70:
        return "Hot"

    elif score >= 40:
        return "Warm"

    else:
        return "Cold"



dataset["lead_priority"] = dataset[
    "lead_score"
].apply(priority)

dataset = dataset.sort_values(
    by="lead_percentage",
    ascending=False
)
dataset.drop(
    columns=[
        "website_score",
        "phone_score",
        "city_score",
        "category_score"
    ],
    inplace=True
)
dataset.to_excel(
    "output/advanced_lead_scoring2.xlsx",
    index=False
)


print(
    "Final Lead Dataset Created"
)
