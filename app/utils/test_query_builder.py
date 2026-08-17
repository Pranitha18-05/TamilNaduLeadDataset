from app.utils.query_builder import build_query

tests = [

    ("A2B", "Chennai", "Anna Nagar"),

    ("Home Centre", "Chennai",
     "Location: 13.0381674, 80.2571875"),

    ("Unknown", "Chennai",
     "Location: 13.0485387, 80.2072397"),

    ("Apollo Pharmacy", "Madurai", None),

    ("Saravana Stores", "Coimbatore", ""),

    ("", "Madurai", "KK Nagar"),

    (None, "Chennai", "Anna Nagar")

]

for shop_name, city, address in tests:

    print("-" * 60)

    print("Shop    :", shop_name)

    print("City    :", city)

    print("Address :", address)

    print("Query   :", build_query(shop_name, city, address))