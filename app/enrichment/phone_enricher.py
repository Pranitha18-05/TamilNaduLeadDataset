import re
import time
import shutil
from urllib.parse import urljoin

import pandas as pd
import phonenumbers

from playwright.sync_api import sync_playwright


# ==========================================================
# FILES
# ==========================================================

MASTER_FILE = "output/advanced_lead_scoring_ready.xlsx"

BACKUP_FILE = (
    "output/advanced_lead_scoring_before_phone_enrichment.xlsx"
)


# ==========================================================
# CONFIGURATION
# ==========================================================

SAVE_EVERY = 1

START_INDEX = 2093

PAGE_TIMEOUT = 15000

DELAY_SECONDS = 2

MAX_CONTACT_PAGES = 3

SEARCH_RESULTS_TO_CHECK = 8


# ==========================================================
# GOOGLE SEARCH
# ==========================================================

GOOGLE_SEARCH_URL = (
    "https://www.google.com/search?q="
)


# ==========================================================
# BUSINESS WEBSITE / DIRECTORY DOMAINS
# ==========================================================

BLACKLIST_FOR_OFFICIAL_WEBSITE = {

    "facebook.com",
    "instagram.com",
    "linkedin.com",
    "youtube.com",

    "google.com",
    "bing.com",

    "justdial.com",
    "zomato.com",
    "swiggy.com",
    "magicpin.in",

    "mapcarta.com",
    "wanderlog.com",
    "easysearch.com",
    "latlong.net",
    "latlong.in",
    "latlong.com",

    "sulekha.com",
    "yelp.com",
    "tripadvisor.com",
    "tripadvisor.in",

    "indiamart.com",
    "tradeindia.com",

    "foursquare.com",
    "yellowpages.in",
    "asklaila.com",
    "nearbuy.com",
}


# ==========================================================
# INVALID VALUES
# ==========================================================

INVALID_VALUES = {

    "",
    "none",
    "nan",
    "null",
    "not found",
    "unknown",
    "n/a",
    "na",
    "false"

}


# ==========================================================
# CLEAN VALUE
# ==========================================================

def clean_value(value):

    if pd.isna(value):

        return ""

    value = str(value).strip()

    if value.lower() in INVALID_VALUES:

        return ""

    return value


# ==========================================================
# PHONE CANDIDATE REGEX
# ==========================================================

PHONE_PATTERN = re.compile(
    r"""
    (?<!\d)
    (?:
        \+91[\s\-()]*
    )?
    (?:
        [6-9]\d{2}
        [\s\-()]*
        \d{3}
        [\s\-()]*
        \d{4}
        |
        0\d{2,4}
        [\s\-()]*
        \d{5,8}
    )
    (?!\d)
    """,
    re.VERBOSE
)


# ==========================================================
# NORMALIZE / VALIDATE INDIAN PHONE
# ==========================================================

def normalize_indian_phone(raw_phone):

    if not raw_phone:

        return None


    raw_phone = str(
        raw_phone
    ).strip()


    # ------------------------------------------------------
    # Remove common prefixes
    # ------------------------------------------------------

    cleaned = re.sub(
        r"(tel|phone|mobile|mob|call)\s*[:\-]?\s*",
        "",
        raw_phone,
        flags=re.IGNORECASE
    )


    cleaned = cleaned.strip(
        " .,:;|/()[]{}"
    )


    # ------------------------------------------------------
    # Try with country code first
    # ------------------------------------------------------

    try:

        parsed = phonenumbers.parse(
            cleaned,
            "IN"
        )


        if phonenumbers.is_valid_number(
            parsed
        ):

            return phonenumbers.format_number(
                parsed,
                phonenumbers.PhoneNumberFormat.E164
            )

    except Exception:

        pass


    # ------------------------------------------------------
    # Manual mobile normalization
    # ------------------------------------------------------

    digits = re.sub(
        r"\D",
        "",
        cleaned
    )


    # +91XXXXXXXXXX
    if len(digits) == 12 and digits.startswith("91"):

        mobile = digits[2:]

        if mobile[0] in "6789":

            return "+91" + mobile


    # 10-digit Indian mobile
    if len(digits) == 10 and digits[0] in "6789":

        return "+91" + digits


    # ------------------------------------------------------
    # Landline with 0
    # ------------------------------------------------------

    if len(digits) >= 10 and digits.startswith("0"):

        try:

            parsed = phonenumbers.parse(
                digits,
                "IN"
            )

            if phonenumbers.is_valid_number(
                parsed
            ):

                return phonenumbers.format_number(
                    parsed,
                    phonenumbers.PhoneNumberFormat.E164
                )

        except Exception:

            pass


    return None


# ==========================================================
# EXTRACT PHONE NUMBERS FROM TEXT
# ==========================================================

def extract_phone_numbers(text):

    if not text:

        return []


    matches = PHONE_PATTERN.findall(
        text
    )


    phones = []


    for candidate in matches:

        number = normalize_indian_phone(
            candidate
        )


        if number and number not in phones:

            phones.append(
                number
            )


    return phones


# ==========================================================
# EXTRACT PHONE FROM CURRENT WEBSITE PAGE
# ==========================================================

def extract_page_phones(page):

    phones = []


    # ------------------------------------------------------
    # Body text
    # ------------------------------------------------------

    try:

        text = page.locator(
            "body"
        ).inner_text(
            timeout=5000
        )

        phones.extend(
            extract_phone_numbers(text)
        )

    except Exception:

        pass


    # ------------------------------------------------------
    # tel: links
    # ------------------------------------------------------

    try:

        links = page.locator(
            'a[href^="tel:"]'
        )

        count = links.count()


        for i in range(count):

            try:

                href = links.nth(i).get_attribute(
                    "href"
                )

                if not href:

                    continue


                value = href.replace(
                    "tel:",
                    ""
                ).strip()


                phone = normalize_indian_phone(
                    value
                )


                if phone and phone not in phones:

                    phones.append(
                        phone
                    )

            except Exception:

                continue

    except Exception:

        pass


    return phones


# ==========================================================
# FIND CONTACT / ABOUT PAGES
# ==========================================================

def find_contact_pages(
    page,
    website
):

    pages = []


    try:

        links = page.locator(
            "a"
        )

        count = links.count()


        for i in range(count):

            try:

                href = links.nth(i).get_attribute(
                    "href"
                )

                text = links.nth(i).inner_text(
                    timeout=2000
                ).strip().lower()

            except Exception:

                continue


            if not href:

                continue


            keywords = {

                "contact",
                "contact us",
                "about",
                "about us",
                "reach us",
                "get in touch"

            }


            if not any(
                keyword in text
                for keyword in keywords
            ):

                continue


            full_url = urljoin(
                website,
                href
            )


            if full_url not in pages:

                pages.append(
                    full_url
                )


            if len(pages) >= MAX_CONTACT_PAGES:

                break


    except Exception:

        pass


    return pages


# ==========================================================
# WEBSITE PHONE EXTRACTION
# ==========================================================

def find_phone_from_website(
    page,
    website
):

    phones = []


    # ======================================================
    # HOMEPAGE
    # ======================================================

    try:

        page.goto(
            website,
            wait_until="domcontentloaded",
            timeout=PAGE_TIMEOUT
        )

    except Exception:

        pass


    time.sleep(0.5)


    phones.extend(
        extract_page_phones(page)
    )


    if phones:

        return phones


    # ======================================================
    # CONTACT / ABOUT PAGES
    # ======================================================

    contact_pages = find_contact_pages(
        page,
        website
    )


    for contact_url in contact_pages:

        try:

            page.goto(
                contact_url,
                wait_until="domcontentloaded",
                timeout=PAGE_TIMEOUT
            )

        except Exception:

            continue


        time.sleep(0.5)


        phones.extend(
            extract_page_phones(page)
        )


        if phones:

            break


    return list(
        dict.fromkeys(phones)
    )


# ==========================================================
# GOOGLE RESULT EXTRACTION
# ==========================================================

def extract_google_results(page):

    results = []


    cards = page.locator(
        "div#search div.MjjYud"
    )


    count = cards.count()


    for i in range(count):

        if len(results) >= SEARCH_RESULTS_TO_CHECK:

            break


        card = cards.nth(i)


        try:

            title = card.locator(
                "h3"
            ).first


            if title.count() == 0:

                continue


            title_text = title.inner_text(
                timeout=2000
            ).strip()


            link = title.locator(
                "xpath=ancestor::a"
            ).first


            if link.count() == 0:

                continue


            url = link.get_attribute(
                "href"
            ) or ""


            if not url:

                continue


            snippet = ""


            try:

                snippet = card.inner_text(
                    timeout=2000
                )

            except Exception:

                pass


            results.append({

                "title": title_text,

                "url": url,

                "snippet": snippet

            })


        except Exception:

            continue


    return results


# ==========================================================
# SEARCH ENGINE PHONE EXTRACTION
# ==========================================================

def find_phone_from_search(
    page,
    shop_name,
    city
):

    query = (
        f'"{shop_name}" '
        f'"{city}" '
        f'phone'
    )


    from urllib.parse import quote_plus


    search_url = (
        GOOGLE_SEARCH_URL
        + quote_plus(query)
    )


    try:

        page.goto(
            search_url,
            wait_until="domcontentloaded",
            timeout=30000
        )

    except Exception:

        pass


    time.sleep(2)


    # ------------------------------------------------------
    # Bot detection
    # ------------------------------------------------------

    try:

        body_text = page.locator(
            "body"
        ).inner_text(
            timeout=5000
        ).lower()

    except Exception:

        body_text = ""


    if (
        "unusual traffic" in body_text
        or
        "captcha" in body_text
        or
        "i'm not a robot" in body_text
    ):

        print(
            "Google verification detected."
        )

        print(
            "Complete it in browser and press ENTER."
        )

        input()

        time.sleep(2)


    # ------------------------------------------------------
    # Search result text
    # ------------------------------------------------------

    results = extract_google_results(
        page
    )


    phones = []


    for result in results:

        snippet = result["snippet"]


        phones.extend(
            extract_phone_numbers(
                snippet
            )
        )


    # ------------------------------------------------------
    # Search page body fallback
    # ------------------------------------------------------

    if not phones:

        try:

            body_text = page.locator(
                "body"
            ).inner_text(
                timeout=5000
            )

            phones.extend(
                extract_phone_numbers(
                    body_text
                )
            )

        except Exception:

            pass


    return list(
        dict.fromkeys(phones)
    )


# ==========================================================
# MAIN
# ==========================================================

print()
print("=" * 70)
print("PHASE 9.5 - PHONE NUMBER ENRICHMENT")
print("=" * 70)


# ==========================================================
# LOAD MASTER
# ==========================================================

df = pd.read_excel(
    MASTER_FILE
)


print()
print(
    "Total rows:",
    len(df)
)


# ==========================================================
# REQUIRED COLUMNS
# ==========================================================

if "phone" not in df.columns:

    raise ValueError(
        "phone column not found in master Excel."
    )


if "shop_name" not in df.columns:

    raise ValueError(
        "shop_name column not found."
    )


if "city" not in df.columns:

    raise ValueError(
        "city column not found."
    )


if "verified_website" not in df.columns:

    # Compatibility with old spelling
    if "verfied_website" in df.columns:

        df["verified_website"] = df[
            "verfied_website"
        ]

    else:

        df["verified_website"] = ""


# ==========================================================
# BACKUP
# ==========================================================

print()
print(
    "Creating backup..."
)


shutil.copy2(
    MASTER_FILE,
    BACKUP_FILE
)


print(
    "Backup:",
    BACKUP_FILE
)


# ==========================================================
# BROWSER
# ==========================================================

with sync_playwright() as p:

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


    page.set_default_timeout(
        PAGE_TIMEOUT
    )


    print()
    print(
        "Browser started successfully."
    )


    # ======================================================
    # PROCESS ALL ROWS
    # ======================================================

# ==========================================================
# MANUAL START INDEX
# ==========================================================

    selected_indices = [
    index
    for index in df.index
    if index >= START_INDEX
]

    print()
    print(
    "Starting from index:",
    START_INDEX
)

    print(
    "Rows to process:",
    len(selected_indices)
)


# ==========================================================
# PROCESS FROM START INDEX
# ==========================================================

    for position, index in enumerate(
    selected_indices,
    start=1
):

        current_phone = clean_value(
            df.loc[
                index,
                "phone"
            ]
        )


        shop_name = clean_value(
            df.loc[
                index,
                "shop_name"
            ]
        )


        city = clean_value(
            df.loc[
                index,
                "city"
            ]
        )


        website = clean_value(
            df.loc[
                index,
                "verified_website"
            ]
        )


        print()
        print("=" * 70)

        print(
            f"[{position}/{len(df)}]"
        )

        print(
            "Business:",
            shop_name
        )

        print(
            "City:",
            city
        )


        # ==================================================
        # EXISTING PHONE
        # ==================================================

        if current_phone:

            print(
                "Existing phone:",
                current_phone
            )

            print(
                "Skipping."
            )

            continue


        # ==================================================
        # INVALID BUSINESS
        # ==================================================

        if not shop_name or not city:

            df.loc[
                index,
                "phone"
            ] = "NOT FOUND"


            continue


        phone_candidates = []


        # ==================================================
        # SOURCE 1 — VERIFIED WEBSITE
        # ==================================================

        if website:

            print(
                "Checking verified website..."
            )


            phones = find_phone_from_website(
                page,
                website
            )


            phone_candidates.extend(
                phones
            )


        # ==================================================
        # SOURCE 2 — GOOGLE SEARCH
        # ==================================================

        if not phone_candidates:

            print(
                "Searching Google for phone..."
            )


            phones = find_phone_from_search(
                page,
                shop_name,
                city
            )


            phone_candidates.extend(
                phones
            )


        # ==================================================
        # SAVE RESULT
        # ==================================================

        phone_candidates = list(
            dict.fromkeys(
                phone_candidates
            )
        )


        if phone_candidates:

            best_phone = phone_candidates[0]


            df.loc[
                index,
                "phone"
            ] = best_phone


            print(
                "PHONE FOUND:",
                best_phone
            )


        else:

            df.loc[
                index,
                "phone"
            ] = "NOT FOUND"


            print(
                "PHONE: NOT FOUND"
            )


        # ==================================================
        # CHECKPOINT SAVE
        # ==================================================

        if position % SAVE_EVERY == 0:

            df.to_excel(
                MASTER_FILE,
                index=False
            )


            print(
                "Progress saved."
            )


        # ==================================================
        # DELAY
        # ==================================================

        time.sleep(
            DELAY_SECONDS
        )


    # ======================================================
    # FINAL SAVE
    # ======================================================

    df.to_excel(
        MASTER_FILE,
        index=False
    )


    browser.close()


print()
print("=" * 70)
print("PHASE 9.5 COMPLETED")
print("=" * 70)

print()
print(
    "Updated master:",
    MASTER_FILE
)

print(
    "Backup:",
    BACKUP_FILE
)

print("=" * 70)