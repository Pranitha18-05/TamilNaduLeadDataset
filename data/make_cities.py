import os
import pandas as pd

# 1. Create the data directory if it does not exist
os.makedirs("data", exist_ok=True)

# 2. Structure the dataset
city_data = {
    "City": [
        "Chennai", "Coimbatore", "Madurai", "Tiruchirappalli", "Salem", 
        "Tiruppur", "Erode", "Vellore", "Thanjavur", "Dindigul", 
        "Hosur", "Karur", "Nagercoil", "Kanchipuram", "Tirunelveli", 
        "Thoothukudi", "Cuddalore", "Namakkal", "Sivakasi", "Pudukkottai"
    ],
    "Tier": [
        "Tier 1", "Tier 2", "Tier 2", "Tier 2", "Tier 2",
        "Tier 2", "Tier 2", "Tier 2", "Tier 2", "Tier 2",
        "Tier 2", "Tier 2", "Tier 2", "Tier 2", "Tier 2",
        "Tier 2", "Tier 2", "Tier 2", "Tier 2", "Tier 2"
    ]
}

# 3. Create DataFrame and export to CSV
df = pd.DataFrame(city_data)
df.to_csv("data/cities.csv", index=False)

print("Successfully created 'data/cities.csv'!")
