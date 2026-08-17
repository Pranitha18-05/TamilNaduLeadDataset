import re
import time
import pandas as pd

from urllib.parse import urljoin

from app.utils.browser import BrowserManager


# ==========================================================
# CONFIGURATION
# ==========================================================

EXCEL_FILE = "output/advanced_lead_scoring2.xlsx"

SAVE_INTERVAL = 10

DELAY_SECONDS = 2

PAGE_TIMEOUT = 10000

MAX_CONTACT_PAGES = 2


# ==========================================================
# EMAIL REGEX
# ==========================================================

EMAIL_REGEX = re.compile(
    r"[A-Za-z0-9._%+-]+"
    r"@[A-Za-z0-9.-]+\."
    r"[A-Za-z]{2,}"
)


# ==========================================================
# INVALID EMAIL DOMAINS
# ==========================================================

INVALID_EMAIL_DOMAINS = {

    "example.com",
    "example.org",
    "example.net",
    "sentry.io",
    "wixpress.com",
    "wordpress.com",
    "googleusercontent.com"

}


# ==========================================================
# VALIDATE EMAIL
# ==========================================================

def is_valid_email(email):

    email = email.strip().lower()

    if not re.fullmatch(
        EMAIL_REGEX,
        email
    ):
        return False

    domain = email.split("@")[-1]

    if domain in INVALID_EMAIL_DOMAINS:
        return False

    return True


# ==========================================================
# EXTRACT EMAILS FROM CURRENT PAGE
# ==========================================================

def extract_emails(page):

    emails = set()

    # ------------------------------------------------------
    # Extract from visible text
    # ------------------------------------------------------

    try:

        text = page.locator(
            "body"
        ).inner_text(
            timeout=5000
        )

        matches = EMAIL_REGEX.findall(
            text
        )

        for email in matches:

            email = email.strip().lower()

            if is_valid_email(email):

                emails.add(email)

    except Exception:

        pass


    # ------------------------------------------------------
    # Extract from mailto links
    # ------------------------------------------------------

    try:

        links = page.locator(
            'a[href^="mailto:"]'
        ).all(
            timeout=5000
        )

        for link in links:

            try:

                href = link.get_attribute(
                    "href"
                )

            except Exception:

                continue

            if not href:

                continue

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

            if is_valid_email(email):

                emails.add(email)

    except Exception:

        pass


    return list(emails)


# ==========================================================
# FIND CONTACT / ABOUT LINKS
# ==========================================================

def find_internal_pages(

    page,
    website

):

    pages = []

    try:

        links = page.locator(
            "a"
        ).all(
            timeout=5000
        )

    except Exception:

        return pages


    for link in links:

        try:

            href = link.get_attribute(
                "href"
            )

            text = link.inner_text(
                timeout=2000
            ).strip().lower()

        except Exception:

            continue


        if not href:

            continue


        # --------------------------------------------------
        # Contact / About keywords
        # --------------------------------------------------

        keywords = [

            "contact",
            "contact us",
            "about",
            "about us"

        ]

        matched = any(

            keyword in text

            for keyword in keywords

        )

        if not matched:

            continue


        # --------------------------------------------------
        # Convert relative URL to absolute URL
        # --------------------------------------------------

        full_url = urljoin(

            website,
            href

        )


        # --------------------------------------------------
        # Keep only same-domain pages
        # --------------------------------------------------

        website_domain = website.split(
            "/"
        )[2].lower().replace(
            "www.",
            ""
        )

        page_domain = full_url.split(
            "/"
        )[2].lower().replace(
            "www.",
            ""
        )


        if page_domain != website_domain:

            continue


        if full_url not in pages:

            pages.append(
                full_url
            )


        if len(pages) >= MAX_CONTACT_PAGES:

            break


    return pages


# ==========================================================
# SAFE PAGE NAVIGATION
# ==========================================================

def safe_goto(

    page,
    url

):

    try:

        print(
            "Opening:",
            url
        )

        page.goto(

            url,

            wait_until="domcontentloaded",

            timeout=PAGE_TIMEOUT

        )

        return True

    except Exception as e:

        print(
            "Page could not be opened:",
            e
        )

        return False


# ==========================================================
# FIND EMAIL
# ==========================================================

def find_business_email(

    page,
    website

):

    found_emails = set()


    # ======================================================
    # HOMEPAGE
    # ======================================================

    if not safe_goto(

        page,
        website

    ):

        return []


    time.sleep(0.5)


    emails = extract_emails(
        page
    )

    found_emails.update(
        emails
    )


    if found_emails:

        return list(
            found_emails
        )


    # ======================================================
    # CONTACT / ABOUT PAGES
    # ======================================================

    internal_pages = find_internal_pages(

        page,
        website

    )


    for internal_url in internal_pages:

        if not safe_goto(

            page,
            internal_url

        ):

            continue


        time.sleep(0.5)


        emails = extract_emails(
            page
        )

        found_emails.update(
            emails
        )


        if found_emails:

            break


    return list(
        found_emails
    )


# ==========================================================
# LOAD EXCEL
# ==========================================================

print()

print("=" * 70)

print(
    "PHASE 9.3 - EMAIL EXTRACTION"
)

print("=" * 70)


dataset = pd.read_excel(

    EXCEL_FILE

)


print(
    "Rows Loaded:",
    len(dataset)
)


# ==========================================================
# CREATE REQUIRED COLUMNS
# ==========================================================

if "email" not in dataset.columns:

    dataset["email"] = ""


if "email_status" not in dataset.columns:

    dataset["email_status"] = ""


# ==========================================================
# START BROWSER
# ==========================================================

browser = BrowserManager()

browser.start()


print()

print(
    "Browser Started Successfully"
)


# ==========================================================
# PROCESS BUSINESSES
# ==========================================================

for index, row in dataset.iterrows():

    print()

    print("=" * 70)

    print(
        f"[{index + 1}/{len(dataset)}]"
    )


    shop_name = str(

        row.get(
            "shop_name",
            ""
        )

    ).strip()


    website = str(

        row.get(
            "verified_website",
            ""
        )

    ).strip()


    print(
        "Business:",
        shop_name
    )

    print(
        "Website:",
        website
    )


    # ======================================================
    # RESUME SUPPORT
    # ======================================================

    current_status = str(

        row.get(
            "email_status",
            ""
        )

    ).strip()


    if current_status in {

        "Found",
        "Not Found",
        "No Website"

    }:

        print(
            "Already processed:",
            current_status
        )

        continue


    # ======================================================
    # NO WEBSITE
    # ======================================================

    if (

        website == ""

        or website.lower() == "nan"

    ):

        dataset.at[
            index,
            "email"
        ] = ""


        dataset.at[
            index,
            "email_status"
        ] = "No Website"


        print(
            "No verified website."
        )

        continue


    # ======================================================
    # CREATE FRESH PAGE
    # ======================================================

    business_page = None


    try:

        print(
            "Creating fresh browser page..."
        )

        business_page = browser.new_page()


        # --------------------------------------------------
        # Find email
        # --------------------------------------------------

        emails = find_business_email(

            business_page,
            website

        )


        # --------------------------------------------------
        # EMAIL FOUND
        # --------------------------------------------------

        if emails:

            email = emails[0]


            dataset.at[
                index,
                "email"
            ] = email


            dataset.at[
                index,
                "email_status"
            ] = "Found"


            print(
                "Email Found:",
                email
            )


        # --------------------------------------------------
        # EMAIL NOT FOUND
        # --------------------------------------------------

        else:

            dataset.at[
                index,
                "email"
            ] = ""


            dataset.at[
                index,
                "email_status"
            ] = "Not Found"


            print(
                "Email Not Found"
            )


    except Exception as e:

        print(
            "Website processing error:",
            e
        )


        dataset.at[
            index,
            "email"
        ] = ""


        dataset.at[
            index,
            "email_status"
        ] = "Error"


    finally:

        # ==================================================
        # ALWAYS CLOSE THIS WEBSITE PAGE
        # ==================================================

        if business_page:

            browser.close_page(
                business_page
            )


        print(
            "Website page closed."
        )


    # ======================================================
    # CHECKPOINT SAVE
    # ======================================================

    if (

        (index + 1)

        % SAVE_INTERVAL

        == 0

    ):

        dataset.to_excel(

            EXCEL_FILE,

            index=False

        )

        print()

        print(
            "Checkpoint Saved"
        )


    # ======================================================
    # DELAY
    # ======================================================

    time.sleep(
        DELAY_SECONDS
    )


# ==========================================================
# FINAL SAVE
# ==========================================================

dataset.to_excel(

    EXCEL_FILE,

    index=False

)


# ==========================================================
# CLOSE BROWSER
# ==========================================================

browser.stop()


print()

print("=" * 70)

print(
    "PHASE 9.3 COMPLETED"
)

print("=" * 70)

print(
    "Updated File:",
    EXCEL_FILE
)