import requests
import time


# ==========================================================
# Multiple Overpass servers
# If one fails, try another
# ==========================================================

OVERPASS_SERVERS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://lz4.overpass-api.de/api/interpreter"
]


HEADERS = {
    "User-Agent": "TamilNaduShopResearchBot/1.0 (pvs18050201@gmail.com)"
}


# ==========================================================
# Build query for one city
# ==========================================================

def build_query(city):

    # ======================================================
    # Salem, Tamil Nadu - exact OSM district relation
    # ======================================================

    if city.strip().lower() == "salem":

        query = """
        [out:json][timeout:180];

        area(3601819322)->.searchArea;

        (
          node["shop"](area.searchArea);
          way["shop"](area.searchArea);
          relation["shop"](area.searchArea);

          node["amenity"](area.searchArea);
          way["amenity"](area.searchArea);
          relation["amenity"](area.searchArea);

          node["office"](area.searchArea);
          way["office"](area.searchArea);
          relation["office"](area.searchArea);

          node["craft"](area.searchArea);
          way["craft"](area.searchArea);
          relation["craft"](area.searchArea);
        );

        out center tags;
        """

        return query


    # ======================================================
    # Existing logic for all other cities
    # ======================================================

    query = f"""
    [out:json][timeout:180];

    area["name"="{city}"]->.searchArea;

    (
      node["shop"](area.searchArea);
      way["shop"](area.searchArea);
      relation["shop"](area.searchArea);

      node["amenity"](area.searchArea);
      way["amenity"](area.searchArea);
      relation["amenity"](area.searchArea);

      node["office"](area.searchArea);
      way["office"](area.searchArea);
      relation["office"](area.searchArea);

      node["craft"](area.searchArea);
      way["craft"](area.searchArea);
      relation["craft"](area.searchArea);
    );

    out center tags;
    """

    return query
# ==========================================================
# Convert OSM result into clean dictionary
# ==========================================================

def clean_business(element, city):

    tags = element.get("tags", {})


    # Coordinates
    latitude = element.get(
        "lat",
        element.get("center", {}).get("lat")
    )

    longitude = element.get(
        "lon",
        element.get("center", {}).get("lon")
    )


    # Address
    address_parts = [

        tags.get("addr:housenumber", ""),

        tags.get("addr:street", ""),

        tags.get("addr:suburb", ""),

        tags.get("addr:city", ""),

        tags.get("addr:district", ""),

        tags.get("addr:state", ""),

        tags.get("addr:postcode", ""),

        tags.get("addr:country", "")
    ]


    address = ", ".join(
        x for x in address_parts if x
    )


    if address == "":
        address = "None"



    business = {

        # Identification
        "osm_id": element.get("id"),

        "osm_type": element.get("type"),


        # Location
        "city": city,

        "latitude": latitude,

        "longitude": longitude,


        # Business details
        "name": tags.get(
            "name",
            "Unknown"
        ),


        "phone": tags.get(
            "phone",
            "None"
        ),


        "website": tags.get(
            "website",
            "None"
        ),


        "address": address,


        # OSM classification
        "osm_shop": tags.get(
            "shop",
            "None"
        ),

        "osm_amenity": tags.get(
            "amenity",
            "None"
        ),

        "osm_office": tags.get(
            "office",
            "None"
        ),

        "osm_craft": tags.get(
            "craft",
            "None"
        )
    }


    return business




# ==========================================================
# Main Function
# ==========================================================

def get_all_businesses(city):


    query = build_query(city)


    # Try each server
    for server in OVERPASS_SERVERS:


        for attempt in range(3):

            try:

                print(
                    f"Connecting: {server}"
                )


                response = requests.post(

                    server,

                    data={
                        "data": query
                    },

                    headers=HEADERS,

                    timeout=200
                )


                # Rate limit handling
                if response.status_code == 429:


                    wait_time = (
                        10 * (attempt + 1)
                    )


                    print(
                        f"Rate limited. Waiting {wait_time}s"
                    )


                    time.sleep(wait_time)

                    continue



                response.raise_for_status()


                data = response.json()


                elements = data.get(
                    "elements",
                    []
                )


                businesses = []


                for element in elements:


                    business = clean_business(
                        element,
                        city
                    )


                    businesses.append(
                        business
                    )


                return businesses



            except Exception as e:


                print(
                    f"Attempt failed: {e}"
                )


                time.sleep(5)



    print(
        f"Failed to collect data for {city}"
    )


    return []