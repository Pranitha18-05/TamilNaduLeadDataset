import pandas as pd
import re
import time
import os

from urllib.parse import urljoin, urlparse

from playwright.sync_api import (
    sync_playwright,
    TimeoutError as PlaywrightTimeoutError
)


# ==========================================================
# CONFIGURATION
# ==========================================================

MASTER_FILE = "output/advanced_lead_scoring_ready.xlsx"

SAVE_EVERY = 1

PAGE_TIMEOUT = 15000

SEARCH_TIMEOUT = 15000

DELAY = 2


# ==========================================================
# SOCIAL DOMAINS
# ONLY INSTAGRAM + FACEBOOK
# ==========================================================

INSTAGRAM_DOMAIN = "instagram.com"

FACEBOOK_DOMAIN = "facebook.com"


# ==========================================================
# EMAIL REGEX
# ==========================================================

EMAIL_PATTERN = re.compile(
    r"[A-Za-z0-9._%+-]+"
    r"@[A-Za-z0-9.-]+\."
    r"[A-Za-z]{2,}"
)


# ==========================================================
# INVALID VALUES
# ==========================================================

INVALID_VALUES = {
    "",
    "none",
    "nan",
    "null",
    "not found",
    "false",
    "n/a",
    "na"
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
# DOMAIN
# ==========================================================

def get_domain(url):

    try:

        parsed = urlparse(url)

        domain = parsed.netloc.lower()

        if domain.startswith("www."):

            domain = domain[4:]

        return domain

    except Exception:

        return ""


# ==========================================================
# CHECK INSTAGRAM
# ==========================================================

def is_instagram(url):

    domain = get_domain(url)

    return (
        domain == INSTAGRAM_DOMAIN
        or
        domain.endswith(
            "." + INSTAGRAM_DOMAIN
        )
    )


# ==========================================================
# CHECK FACEBOOK
# ==========================================================

def is_facebook(url):

    domain = get_domain(url)

    return (
        domain == FACEBOOK_DOMAIN
        or
        domain.endswith(
            "." + FACEBOOK_DOMAIN
        )
    )


# ==========================================================
# EXTRACT EMAILS
# ==========================================================

def extract_emails(text):

    if not text:

        return []


    emails = EMAIL_PATTERN.findall(
        text
    )


    cleaned = []


    for email in emails:

        email = email.strip(
            ".,;:()[]{}<>\"'"
        )

        email = email.lower()


        if email not in cleaned:

            cleaned.append(
                email
            )


    return cleaned


# ==========================================================
# EXTRACT SOCIAL LINKS
# ==========================================================

def extract_social_links(
    page,
    website_url
):

    instagram = ""

    facebook = ""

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

                if not href:

                    continue


                absolute_url = urljoin(
                    website_url,
                    href
                )


                # ------------------------------------------
                # INSTAGRAM
                # ------------------------------------------

                if (
                    not instagram
                    and
                    is_instagram(
                        absolute_url
                    )
                ):

                    instagram = absolute_url


                # ------------------------------------------
                # FACEBOOK
                # ------------------------------------------

                if (
                    not facebook
                    and
                    is_facebook(
                        absolute_url
                    )
                ):

                    facebook = absolute_url


                if instagram and facebook:

                    break


            except Exception:

                continue


    except Exception:

        pass


    return instagram, facebook


# ==========================================================
# OPEN WEBSITE
# ==========================================================

def process_website(
    page,
    website_url
):

    emails = []

    instagram = ""

    facebook = ""


    try:

        page.goto(
            website_url,
            wait_until="domcontentloaded",
            timeout=PAGE_TIMEOUT
        )


    except PlaywrightTimeoutError:

        print(
            "Website load timeout."
        )

    except Exception as e:

        print(
            "Website navigation error:",
            e
        )


    # ------------------------------------------------------
    # READ PAGE TEXT
    # ------------------------------------------------------

    try:

        text = page.locator(
            "body"
        ).inner_text(
            timeout=5000
        )

        emails = extract_emails(
            text
        )

    except Exception:

        text = ""


    # ------------------------------------------------------
    # MAILTO LINKS
    # ------------------------------------------------------

    try:

        mail_links = page.locator(
            'a[href^="mailto:"]'
        )

        count = mail_links.count()


        for i in range(count):

            try:

                href = mail_links.nth(i).get_attribute(
                    "href"
                )

                if href:

                    email = (
                        href
                        .replace(
                            "mailto:",
                            ""
                        )
                        .split("?")[0]
                        .strip()
                        .lower()
                    )


                    if (
                        email
                        and
                        email not in emails
                    ):

                        emails.append(
                            email
                        )

            except Exception:

                continue


    except Exception:

        pass


    # ------------------------------------------------------
    # SOCIAL LINKS
    # ------------------------------------------------------

    instagram, facebook = extract_social_links(
        page,
        website_url
    )


    return {
        "emails": emails,
        "instagram": instagram,
        "facebook": facebook
    }


# ==========================================================
# MAIN
# ==========================================================

print()
print("=" * 70)
print("PHASE 9.4 - PART 1")
print("INSTAGRAM + FACEBOOK + EMAIL")
print("=" * 70)


# ==========================================================
# LOAD MASTER
# ==========================================================

print()
print(
    "Loading master Excel..."
)

df = pd.read_excel(
    MASTER_FILE
)


print(
    "Total rows:",
    len(df)
)

# ==========================================================
# SALEM ONLY
# ==========================================================

salem_indices = df.index[
    df["city"]
    .fillna("")
    .astype(str)
    .str.strip()
    .str.lower()
    == "salem"
].tolist()

print(
    "Total Salem rows:",
    len(salem_indices)
)


# ==========================================================
# REQUIRED COLUMN
# ==========================================================

if "verified_website" not in df.columns:

    raise ValueError(
        "verified_website column not found."
    )


# ==========================================================
# CREATE ONLY REQUIRED COLUMNS
# ==========================================================

if "instagram" not in df.columns:

    df["instagram"] = ""


if "facebook" not in df.columns:

    df["facebook"] = ""


if "email" not in df.columns:

    df["email"] = ""


# ==========================================================
# PROCESS
# ==========================================================

with sync_playwright() as p:

    print()
    print(
        "Starting browser..."
    )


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
        SEARCH_TIMEOUT
    )


    print(
        "Browser started successfully."
    )


    # ======================================================
    # ROW LOOP
    # ======================================================

    for position, index in enumerate(
    salem_indices,
    start=1
):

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


        # --------------------------------------------------
        # SKIP NO WEBSITE
        # --------------------------------------------------

        if not website:

            print(
                "Website: NOT FOUND"
            )

            print(
                "Skipping."
            )

            continue


        print(
            "Website:",
            website
        )


        # --------------------------------------------------
        # EXISTING DATA
        # --------------------------------------------------

        existing_instagram = clean_value(
            df.loc[
                index,
                "instagram"
            ]
        )


        existing_facebook = clean_value(
            df.loc[
                index,
                "facebook"
            ]
        )


        existing_email = clean_value(
            df.loc[
                index,
                "email"
            ]
        )


        # --------------------------------------------------
        # PROCESS WEBSITE
        # --------------------------------------------------

        try:

            result = process_website(
                page,
                website
            )


        except Exception as e:

            print(
                "Extraction error:",
                e
            )

            result = {
                "emails": [],
                "instagram": "",
                "facebook": ""
            }


        # --------------------------------------------------
        # EMAIL
        # --------------------------------------------------

        emails = result["emails"]


        if not existing_email:

            if emails:

                df.loc[
                    index,
                    "email"
                ] = emails[0]

                print(
                    "Email:",
                    emails[0]
                )

            else:

                print(
                    "Email: NOT FOUND"
                )


        else:

            print(
                "Email already exists:",
                existing_email
            )


        # --------------------------------------------------
        # INSTAGRAM
        # --------------------------------------------------

        if not existing_instagram:

            if result["instagram"]:

                df.loc[
                    index,
                    "instagram"
                ] = result["instagram"]

                print(
                    "Instagram:",
                    result["instagram"]
                )

            else:

                print(
                    "Instagram: NOT FOUND"
                )


        else:

            print(
                "Instagram already exists:",
                existing_instagram
            )


        # --------------------------------------------------
        # FACEBOOK
        # --------------------------------------------------

        if not existing_facebook:

            if result["facebook"]:

                df.loc[
                    index,
                    "facebook"
                ] = result["facebook"]

                print(
                    "Facebook:",
                    result["facebook"]
                )

            else:

                print(
                    "Facebook: NOT FOUND"
                )


        else:

            print(
                "Facebook already exists:",
                existing_facebook
            )


        # --------------------------------------------------
        # SAVE AFTER EVERY ROW
        # --------------------------------------------------

        if position % SAVE_EVERY == 0:

            df.to_excel(
                MASTER_FILE,
                index=False
            )

            print(
                "Progress saved."
            )


        # --------------------------------------------------
        # DELAY
        # --------------------------------------------------

        time.sleep(
            DELAY
        )


    # ======================================================
    # FINAL SAVE
    # ======================================================

    df.to_excel(
        MASTER_FILE,
        index=False
    )


    print()
    print("=" * 70)

    print(
        "Extraction completed."
    )

    print(
        "Closing browser..."
    )


    browser.close()


# ==========================================================
# FINAL
# ==========================================================

print()
print("=" * 70)
print("PHASE 9.4 PART 1 COMPLETED")
print("=" * 70)

print()
print(
    "Updated master:"
)

print(
    MASTER_FILE
)

print("=" * 70)