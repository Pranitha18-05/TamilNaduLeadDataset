import json
import os
import random
import time
from datetime import datetime

from app.utils.browser import BrowserManager
from app.utils.search import BingSearch
from app.utils.result_parser import ResultParser


# ==========================================================
# CONFIGURATION
# ==========================================================

# Process ONE city at a time
CITY_NAME = "Chennai"

# Cache folder
CACHE_FOLDER = "cache"

# Number of Bing results to keep
MAX_RESULTS = 5

# Save JSON after every N businesses
SAVE_INTERVAL = 25

# Delay between searches (seconds)
MIN_DELAY = 3
MAX_DELAY = 6


# ==========================================================
# FILE PATH
# ==========================================================

JSON_FILE = os.path.join(

    CACHE_FOLDER,

    f"{CITY_NAME}.json"

)

if not os.path.exists(JSON_FILE):

    raise FileNotFoundError(

        f"{JSON_FILE} not found."

    )


# ==========================================================
# LOAD CITY JSON
# ==========================================================

with open(

    JSON_FILE,

    "r",

    encoding="utf-8"

) as file:

    city_data = json.load(file)


businesses = city_data["businesses"]


print("\n")

print("=" * 70)

print("Business Discovery")

print("City :", CITY_NAME)

print("Businesses :", len(businesses))

print("=" * 70)


# ==========================================================
# START BROWSER
# ==========================================================

browser = BrowserManager()

browser.start()

page = browser.get_page()

search = BingSearch(page)

parser = ResultParser(page)


print("\nBrowser Started Successfully\n")


# ==========================================================
# HELPER FUNCTION
# ==========================================================

def save_progress():

    """
    Saves current JSON state.
    """

    with open(

        JSON_FILE,

        "w",

        encoding="utf-8"

    ) as file:

        json.dump(

            city_data,

            file,

            indent=4,

            ensure_ascii=False

        )


# ==========================================================
# RESUME INFORMATION
# ==========================================================

completed = sum(

    1

    for business in businesses

    if business.get("status") == "completed"

)

failed = sum(

    1

    for business in businesses

    if business.get("status") == "failed"

)

pending = len(businesses) - completed - failed


print("Completed :", completed)

print("Failed    :", failed)

print("Pending   :", pending)

print()


# ==========================================================
# MAIN PROCESSING STARTS BELOW
# ==========================================================

# PART 2 STARTS FROM HERE
# ==========================================================
# PROCESS BUSINESSES
# ==========================================================

for index, business in enumerate(

    businesses,

    start=1

):

    print("\n")

    print("-" * 70)

    print(

        f"[{index}/{len(businesses)}]"

    )

    print(

        "Shop :",

        business["shop_name"]

    )

    print(

        "City :",

        business["city"]

    )


    # ------------------------------------------------------
    # Skip Completed Businesses
    # ------------------------------------------------------

    if business.get("status") == "completed":

        print("Already Completed")

        continue


    try:

        # --------------------------------------------------
        # Perform Bing Search
        # --------------------------------------------------

        query = search.search(

            shop_name=business["shop_name"],

            city=business["city"],

            address=business["address"]

        )


        if query is None:

            business["status"] = "skipped"

            business["error"] = "Invalid Search Query"

            print("Skipped")

            continue


        print(

            "Query :",

            query

        )


        # --------------------------------------------------
        # Parse Bing Results
        # --------------------------------------------------

        results = parser.get_results()


        business["search_query"] = query

        business["search_results"] = results[:MAX_RESULTS]

        business["status"] = "completed"

        business["error"] = None

        business["last_updated"] = (

            datetime.now().strftime(

                "%Y-%m-%d %H:%M:%S"

            )

        )


        print(

            "Results Found :",

            len(results)

        )


    except Exception as e:


        business["status"] = "failed"

        business["error"] = str(e)

        business["last_updated"] = (

            datetime.now().strftime(

                "%Y-%m-%d %H:%M:%S"

            )

        )


        print(

            "Search Failed"

        )

        print(e)


    # ------------------------------------------------------
    # Save Progress
    # ------------------------------------------------------

    if index % SAVE_INTERVAL == 0:

        print()

        print(

            "Checkpoint Save..."

        )

        save_progress()

        print(

            "Saved Successfully."

        )


    # ------------------------------------------------------
    # Random Delay
    # ------------------------------------------------------

    delay = random.uniform(

        MIN_DELAY,

        MAX_DELAY

    )

    print(

        f"Sleeping {delay:.2f} seconds..."

    )

    time.sleep(delay)


# ==========================================================
# FINAL SAVE
# ==========================================================

print()

print("=" * 70)

print("Saving Final JSON...")

save_progress()

print("Saved Successfully.")

print("=" * 70)


# ==========================================================
# SUMMARY
# ==========================================================

completed = sum(

    1

    for business in businesses

    if business.get("status") == "completed"

)

failed = sum(

    1

    for business in businesses

    if business.get("status") == "failed"

)

skipped = sum(

    1

    for business in businesses

    if business.get("status") == "skipped"

)

pending = len(businesses) - completed - failed - skipped


print()

print("=" * 70)

print("BUSINESS DISCOVERY SUMMARY")

print("=" * 70)

print("Completed :", completed)

print("Failed    :", failed)

print("Skipped   :", skipped)

print("Pending   :", pending)

print("=" * 70)


# ==========================================================
# CLOSE BROWSER
# ==========================================================

browser.stop()

print()

print("Browser Closed Successfully.")

print()

print("Business Discovery Completed.")