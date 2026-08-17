import pandas as pd
import time
from urllib.parse import quote_plus

from playwright.sync_api import sync_playwright


# ==========================================================
# CONFIGURATION
# ==========================================================

MASTER_FILE = "output/advanced_lead_scoring_salem_fixed.xlsx"

TEST_ROWS = 5

GOOGLE_URL = "https://www.google.com/search?q="


# ==========================================================
# BUILD SEARCH QUERY
# ==========================================================

def build_query(shop_name, city, address):

    shop_name = str(shop_name).strip()
    city = str(city).strip()

    if pd.isna(address):

        address = ""

    address = str(address).strip()

    if address.lower() in [
        "",
        "none",
        "nan",
        "unknown",
        "unknown location"
    ]:

        return f'"{shop_name}" "{city}"'

    return (
        f'"{shop_name}" '
        f'"{city}" '
        f'"{address}"'
    )


# ==========================================================
# LOAD MASTER
# ==========================================================

print()
print("=" * 70)
print("PHASE 9.1 - GOOGLE SEARCH TEST")
print("=" * 70)

print()
print("Loading master Excel...")

df = pd.read_excel(
    MASTER_FILE
)

print(
    "Total master rows:",
    len(df)
)


# ==========================================================
# CHECK REQUIRED COLUMNS
# ==========================================================

required_columns = [
    "city",
    "shop_name",
    "address"
]

for column in required_columns:

    if column not in df.columns:

        raise ValueError(
            f"Missing required column: {column}"
        )


# ==========================================================
# SELECT SALEM ONLY
# ==========================================================

salem = df[
    df["city"]
    .astype(str)
    .str.strip()
    .str.lower()
    == "salem"
].copy()


print(
    "Total Salem rows:",
    len(salem)
)


if len(salem) == 0:

    raise ValueError(
        "No Salem rows found in master Excel."
    )


# ==========================================================
# FIRST 5 SALEM ROWS
# ==========================================================

test_data = salem.head(
    TEST_ROWS
)


print()
print(
    f"Testing first {len(test_data)} Salem businesses."
)


# ==========================================================
# START PLAYWRIGHT
# ==========================================================

with sync_playwright() as p:

    print()
    print("Starting Google browser...")

    browser = p.chromium.launch(
        headless=False,
        slow_mo=100
    )

    context = browser.new_context(
        viewport={
            "width": 1366,
            "height": 768
        },

        locale="en-IN",

        timezone_id="Asia/Kolkata"
    )

    page = context.new_page()


    print(
        "Google browser started successfully."
    )


    # ======================================================
    # PROCESS FIVE BUSINESSES
    # ======================================================

    for index, (_, row) in enumerate(
        test_data.iterrows(),
        start=1
    ):

        shop_name = str(
            row["shop_name"]
        ).strip()

        city = str(
            row["city"]
        ).strip()

        address = row["address"]


        query = build_query(
            shop_name,
            city,
            address
        )


        print()
        print("=" * 70)

        print(
            f"[{index}/{len(test_data)}]"
        )

        print(
            "Shop:",
            shop_name
        )

        print(
            "City:",
            city
        )

        print(
            "Address:",
            address
        )

        print(
            "Query:",
            query
        )


        # --------------------------------------------------
        # GOOGLE SEARCH
        # --------------------------------------------------

        encoded_query = quote_plus(
            query
        )

        search_url = (
            GOOGLE_URL
            + encoded_query
        )


        try:

            page.goto(
                search_url,
                wait_until="domcontentloaded",
                timeout=30000
            )

        except Exception as e:

            print(
                "Page load warning:",
                e
            )


        # --------------------------------------------------
        # WAIT FOR RESULTS
        # --------------------------------------------------

        try:

            page.locator(
                "div#search"
            ).wait_for(
                timeout=10000
            )

        except Exception:

            print(
                "Google results container not found."
            )


        time.sleep(2)


        # --------------------------------------------------
        # EXTRACT RESULTS
        # --------------------------------------------------

        results = page.locator(
            "div#search div.MjjYud"
        )


        result_count = results.count()


        print()
        print(
            "Results found:",
            result_count
        )


        # --------------------------------------------------
        # DISPLAY TOP RESULTS
        # --------------------------------------------------

        displayed = 0


        for result_index in range(
            result_count
        ):

            if displayed >= 5:

                break


            result = results.nth(
                result_index
            )


            try:

                title_element = result.locator(
                    "h3"
                ).first


                if not title_element.is_visible():

                    continue


                title = title_element.inner_text(
                    timeout=2000
                ).strip()


                link_element = result.locator(
                    "a"
                ).filter(
                    has=title_element
                ).first


                href = ""


                if link_element.count() > 0:

                    href = link_element.get_attribute(
                        "href"
                    ) or ""


                # --------------------------------------------------
                # DISPLAY
                # --------------------------------------------------

                displayed += 1


                print()
                print(
                    f"Result {displayed}"
                )

                print(
                    "Title:",
                    title
                )

                print(
                    "URL:",
                    href
                )


            except Exception:

                continue


        # --------------------------------------------------
        # DELAY
        # --------------------------------------------------

        time.sleep(3)


    # ======================================================
    # CLOSE
    # ======================================================

    print()
    print("=" * 70)

    print(
        "Test completed."
    )

    print(
        "Closing browser..."
    )

    browser.close()


print()
print(
    "Phase 9.1 Part 1 completed."
)