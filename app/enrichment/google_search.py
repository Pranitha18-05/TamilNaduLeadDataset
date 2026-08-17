import pandas as pd
import time
import os
from urllib.parse import quote_plus, urlparse
from playwright.sync_api import sync_playwright


# ==========================================================
# CONFIGURATION
# ==========================================================

MASTER_FILE = "output/advanced_lead_scoring_ready.xlsx"

OUTPUT_FILE = "output/salem_google_enriched.xlsx"

TEST_ROWS = None

GOOGLE_URL = "https://www.google.com/search?q="

MAX_RESULTS = 10

SEARCH_DELAY = 4


# ==========================================================
# BLACKLISTED / NON-OFFICIAL DOMAINS
# ==========================================================

BLACKLIST_DOMAINS = {
    # Business directories
    "easysearch.com",
    "wanderlog.com",
    "latlong.net",
    "latlong.in",
    "latlong.com",
    "mapquest.com",
    "mapcarta.com",
    "wikimapia.org",
    "here.com",
    "yelp.com",
    "yellowpages.com",
    "yellowpages.in",
    "justdial.com",
    "sulekha.com",
    "yelp.com",
    "foursquare.com",
    "yellowpages.in",
    "asklaila.com",
    "nearbuy.com",
    "indiamart.com",
    "tradeindia.com",
    "clickindia.com",
    "dial4trade.com",

    # Food / booking aggregators
    "zomato.com",
    "swiggy.com",
    "magicpin.in",
    "tripadvisor.com",
    "tripadvisor.in",

    # Maps / location directories
    "mapcarta.com",
    "mappls.com",
    "openstreetmap.org",
    "wikimapia.org",

    # Social media
    "facebook.com",
    "instagram.com",
    "linkedin.com",
    "youtube.com",
    "twitter.com",
    "x.com",

    # Search engines
    "google.com",
    "bing.com",
    "yahoo.com",

    # Other directories
    "practo.com",
    "urbanpro.com",
    "quikr.com",
    "olx.in"
}


# ==========================================================
# INVALID BUSINESS NAMES
# ==========================================================

INVALID_NAMES = {
    "",
    "unknown",
    "unnamed",
    "none",
    "nan",
    "null",
    "n/a",
    "na"
}


# ==========================================================
# QUERY BUILDER
# ==========================================================

def build_query(shop_name, city, address=None):

    shop_name = str(shop_name).strip()
    city = str(city).strip()

    if shop_name.lower() in INVALID_NAMES:
        return None

    if city.lower() in INVALID_NAMES:
        return f'"{shop_name}"'

    address_text = ""

    if pd.notna(address):

        address_text = str(address).strip()

        address_lower = address_text.lower()

        # Ignore placeholders
        if address_lower in {
            "",
            "none",
            "nan",
            "unknown",
            "unknown location",
            "null"
        }:
            address_text = ""

        # Ignore raw coordinates
        elif (
            "location:" in address_lower
            or "latitude" in address_lower
            or "longitude" in address_lower
        ):
            address_text = ""

    # ------------------------------------------------------
    # IMPORTANT:
    # For Salem we primarily use BUSINESS + CITY.
    # This avoids bad OSM coordinate/address values.
    # ------------------------------------------------------

    return (
        f'"{shop_name}" '
        f'"{city}"'
    )


# ==========================================================
# DOMAIN
# ==========================================================

def get_domain(url):

    if not url:
        return ""

    try:

        parsed = urlparse(url)

        domain = parsed.netloc.lower()

        if domain.startswith("www."):
            domain = domain[4:]

        return domain

    except Exception:

        return ""


# ==========================================================
# BLACKLIST CHECK
# ==========================================================

def is_blacklisted(url):

    domain = get_domain(url)

    if not domain:
        return True

    for blocked_domain in BLACKLIST_DOMAINS:

        if (
            domain == blocked_domain
            or domain.endswith(
                "." + blocked_domain
            )
        ):
            return True

    return False


# ==========================================================
# GOOGLE RESULT EXTRACTION
# ==========================================================

def extract_results(page):

    results = []

    cards = page.locator(
        "div#search div.MjjYud"
    )

    count = cards.count()

    for i in range(count):

        if len(results) >= MAX_RESULTS:
            break

        card = cards.nth(i)

        try:

            title_element = card.locator(
                "h3"
            ).first

            if title_element.count() == 0:
                continue

            title = title_element.inner_text(
                timeout=2000
            ).strip()

            link_element = title_element.locator(
                "xpath=ancestor::a"
            ).first

            if link_element.count() == 0:
                continue

            url = link_element.get_attribute(
                "href"
            )

            if not url:
                continue

            results.append({
                "title": title,
                "url": url
            })

        except Exception:

            continue

    return results


# ==========================================================
# BUSINESS NAME MATCHING
# ==========================================================

def normalize_text(text):

    text = str(text).lower()

    for char in [
        ",",
        ".",
        "-",
        "_",
        "&",
        "/",
        "'",
        '"',
        "(",
        ")"
    ]:
        text = text.replace(char, " ")

    return " ".join(
        text.split()
    )


def get_business_tokens(shop_name):

    normalized = normalize_text(
        shop_name
    )

    ignored_words = {
        "the",
        "and",
        "shop",
        "store",
        "stores",
        "bakery",
        "bakeries",
        "super",
        "market",
        "mart",
        "centre",
        "center",
        "chennai",
        "salem",
        "india"
    }

    tokens = [
        word
        for word in normalized.split()
        if len(word) >= 3
        and word not in ignored_words
    ]

    return tokens


def business_name_match(
    shop_name,
    title,
    url
):

    tokens = get_business_tokens(
        shop_name
    )

    if not tokens:
        return False

    domain = get_domain(url)

    normalized_domain = normalize_text(
        domain
    ).replace(" ", "")

    normalized_title = normalize_text(
        title
    )

    # ------------------------------------------------------
    # STRICT DOMAIN MATCH
    # ------------------------------------------------------

    domain_matches = []

    for token in tokens:

        token_clean = (
            token
            .replace(" ", "")
        )

        if token_clean in normalized_domain:

            domain_matches.append(
                token
            )


    # ------------------------------------------------------
    # REQUIRE DOMAIN TO MATCH BUSINESS
    # ------------------------------------------------------

    if len(domain_matches) == 0:

        return False


    # ------------------------------------------------------
    # TITLE SHOULD ALSO SUPPORT THE MATCH
    # ------------------------------------------------------

    title_matches = sum(

        1

        for token in tokens

        if token in normalized_title

    )


    # At least one meaningful business-name token
    # must appear in the website domain.
    #
    # If multiple distinctive words exist,
    # require stronger matching.

    if len(tokens) >= 2:

        if title_matches == 0:

            return False


    return True


# ==========================================================
# FIND OFFICIAL WEBSITE
# ==========================================================

def find_official_candidate(
    results,
    shop_name
):

    candidates = []


    for result in results:

        title = result["title"]
        url = result["url"]


        # --------------------------------------------------
        # BLACKLIST
        # --------------------------------------------------

        if is_blacklisted(url):

            continue


        # --------------------------------------------------
        # STRICT BUSINESS ↔ DOMAIN MATCH
        # --------------------------------------------------

        if not business_name_match(
            shop_name,
            title,
            url
        ):

            continue


        domain = get_domain(url)


        candidates.append({

            "title": title,

            "url": url,

            "domain": domain

        })


    # ------------------------------------------------------
    # NO VALID WEBSITE
    # ------------------------------------------------------

    if not candidates:

        return None


    # ------------------------------------------------------
    # FIRST STRICT MATCH
    # ------------------------------------------------------

    return candidates[0]["url"]


# ==========================================================
# MAIN
# ==========================================================

print()
print("=" * 70)
print("PHASE 9.1 - PART 2")
print("SALEM GOOGLE WEBSITE DISCOVERY")
print("=" * 70)


# ==========================================================
# LOAD MASTER
# ==========================================================

print()
print("Loading cleaned master...")

df = pd.read_excel(
    MASTER_FILE
)

print(
    "Total master rows:",
    len(df)
)


# ==========================================================
# REQUIRED COLUMNS
# ==========================================================

required_columns = [
    "city",
    "shop_name",
    "address",
    "website",
    "has_website",
    "main_category",
    "shop_type"
]

for column in required_columns:

    if column not in df.columns:

        raise ValueError(
            f"Missing required column: {column}"
        )


# ==========================================================
# SALEM FILTER
# ==========================================================

city_mask = (
    df["city"]
    .fillna("")
    .astype(str)
    .str.strip()
    .str.lower()
    == "salem"
)


# ==========================================================
# REMOVE OTHER CATEGORY
# ==========================================================

main_category_mask = (
    df["main_category"]
    .fillna("")
    .astype(str)
    .str.strip()
    .str.lower()
    != "other"
)


shop_type_mask = (
    df["shop_type"]
    .fillna("")
    .astype(str)
    .str.strip()
    .str.lower()
    != "other"
)


salem_mask = (
    city_mask
    & main_category_mask
    & shop_type_mask
)


salem_indices = df.index[
    salem_mask
].tolist()


print()
print(
    "Qualified Salem rows:",
    len(salem_indices)
)


# ==========================================================
# FIRST 20 ONLY
# ==========================================================

test_indices = salem_indices


print(
    "Rows selected for this test:",
    len(test_indices)
)


# ==========================================================
# CREATE OUTPUT
# ==========================================================

salem_df = df.loc[
    test_indices
].copy()


# ==========================================================
# PLAYWRIGHT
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
    # PROCESS
    # ======================================================

    for position, index in enumerate(
        test_indices,
        start=1
    ):

        row = df.loc[index]

        shop_name = str(
            row["shop_name"]
        ).strip()

        city = str(
            row["city"]
        ).strip()

        address = row["address"]


        print()
        print("=" * 70)

        print(
            f"[{position}/{len(test_indices)}]"
        )

        print(
            "Shop:",
            shop_name
        )

        print(
            "City:",
            city
        )


        # --------------------------------------------------
        # EXISTING WEBSITE
        # --------------------------------------------------

        existing_website = row["website"]

        if (
            pd.notna(existing_website)
            and str(existing_website)
            .strip()
            .lower()
            not in {
                "",
                "none",
                "nan",
                "null"
            }
        ):

            print(
                "Existing website:",
                existing_website
            )

            print(
                "Skipping Google search."
            )

            continue


        # --------------------------------------------------
        # QUERY
        # --------------------------------------------------

        query = build_query(
            shop_name,
            city,
            address
        )


        if not query:

            print(
                "Invalid business name."
            )

            continue


        print(
            "Query:",
            query
        )


        # --------------------------------------------------
        # GOOGLE
        # --------------------------------------------------

        search_url = (
            GOOGLE_URL
            + quote_plus(query)
        )


        try:

            page.goto(
                search_url,
                wait_until="domcontentloaded",
                timeout=30000
            )

        except Exception as e:

            print(
                "Navigation warning:",
                e
            )


        time.sleep(2)


        # --------------------------------------------------
        # BOT DETECTION
        # --------------------------------------------------

        try:

            page_text = page.locator(
                "body"
            ).inner_text(
                timeout=5000
            ).lower()

        except Exception:

            page_text = ""


        if (
            "unusual traffic" in page_text
            or "captcha" in page_text
            or "i'm not a robot" in page_text
        ):

            print()
            print("=" * 70)
            print("GOOGLE VERIFICATION DETECTED")
            print("=" * 70)
            print()
            print(
                "Complete the verification in the browser."
            )
            print(
                "Press ENTER after completing it."
            )

            input()

            time.sleep(3)


        # --------------------------------------------------
        # RESULTS
        # --------------------------------------------------

        results = extract_results(
            page
        )


        print()
        print(
            "Results found:",
            len(results)
        )


        for result_number, result in enumerate(
            results,
            start=1
        ):

            print()
            print(
                f"Result {result_number}:"
            )

            print(
                "Title:",
                result["title"]
            )

            print(
                "URL:",
                result["url"]
            )


        # --------------------------------------------------
        # FIND OFFICIAL CANDIDATE
        # --------------------------------------------------

        candidate = find_official_candidate(
            results,
            shop_name
        )


        if candidate:

            print()
            print(
                "OFFICIAL WEBSITE CANDIDATE:"
            )

            print(
                candidate
            )

            salem_df.loc[
                index,
                "website"
            ] = candidate

            salem_df.loc[
                index,
                "has_website"
            ] = True

        else:

            print()
            print(
                "OFFICIAL WEBSITE:"
            )

            print(
                "NOT FOUND"
            )

            salem_df.loc[
                index,
                "has_website"
            ] = False


        # --------------------------------------------------
        # SAVE AFTER EACH BUSINESS
        # --------------------------------------------------

        salem_df.to_excel(
            OUTPUT_FILE,
            index=False
        )


        print()
        print(
            "Progress saved."
        )


        # --------------------------------------------------
        # DELAY
        # --------------------------------------------------

        time.sleep(
            SEARCH_DELAY
        )


    # ======================================================
    # CLOSE
    # ======================================================

    print()
    print("=" * 70)

    print(
        "Salem Google test completed."
    )

    print(
        "Closing browser..."
    )

    browser.close()


# ==========================================================
# FINAL SAVE
# ==========================================================

salem_df.to_excel(
    OUTPUT_FILE,
    index=False
)


print()
print("=" * 70)
print("PHASE 9.1 PART 2 COMPLETED")
print("=" * 70)

print()
print(
    "Salem rows processed:",
    len(salem_df)
)

print()
print(
    "Output file:"
)

print(
    OUTPUT_FILE
)

print("=" * 70)