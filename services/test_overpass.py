from overpass import get_all_businesses


shops = get_all_businesses(
    "Chennai"
)


print(
    "Total Businesses:",
    len(shops)
)


for shop in shops[:5]:

    print(shop)

    print("-"*50)