import time
import pandas as pd

from urllib.parse import urlparse

from app.utils.browser import BrowserManager
from app.utils.search import BingSearch
from app.utils.result_parser import ResultParser


# ==========================================================
# CONFIGURATION
# ==========================================================

EXCEL_FILE = "output/advanced_lead_scoring2.xlsx"

SAVE_INTERVAL = 1

DELAY_SECONDS = 3

MAX_RESULTS = 8


# ==========================================================
# SOCIAL MEDIA DOMAINS
# ==========================================================

SOCIAL_DOMAINS = {

    "instagram": {
        "instagram.com"
    },

    "facebook": {
        "facebook.com",
        "fb.com"
    }

}


# ==========================================================
# DIRECTORY / AGGREGATOR DOMAINS
# ==========================================================

IGNORED_DOMAINS = {

    "justdial.com",
    "indiamart.com",
    "sulekha.com",
    "zomato.com",
    "swiggy.com",
    "magicpin.in",
    "tripadvisor.com",
    "yelp.com",
    "yellowpages.com",
    "asklaila.com"

}


# ==========================================================
# NORMALIZE DOMAIN
# ==========================================================

def normalize_domain(url):

    try:

        parsed = urlparse(url)

        domain = parsed.netloc.lower()

        domain = domain.replace(
            "www.",
            ""
        )

        domain = domain.replace(
            "m.",
            ""
        )

        return domain

    except Exception:

        return ""


# ==========================================================
# CHECK IGNORED DOMAIN
# ==========================================================

def is_ignored_domain(domain):

    for ignored in IGNORED_DOMAINS:

        if (

            domain == ignored

            or domain.endswith(
                "." + ignored
            )

        ):

            return True

    return False


# ==========================================================
# IDENTIFY SOCIAL MEDIA PLATFORM
# ==========================================================

def get_social_platform(url):

    if not url:

        return None

    domain = normalize_domain(url)

    if not domain:

        return None

    # ------------------------------------------------------
    # Ignore directories / aggregators
    # ------------------------------------------------------

    if is_ignored_domain(domain):

        return None


    # ------------------------------------------------------
    # Detect platform
    # ------------------------------------------------------

    for platform, domains in SOCIAL_DOMAINS.items():

        for social_domain in domains:

            if (

                domain == social_domain

                or domain.endswith(
                    "." + social_domain
                )

            ):

                return platform


    return None


# ==========================================================
# VALIDATE SOCIAL URL
# ==========================================================

def is_valid_social_url(

    url,
    platform

):

    detected_platform = get_social_platform(
        url
    )

    return detected_platform == platform


# ==========================================================
# CREATE COLUMNS
# ==========================================================

def create_columns(dataset):

    columns = [

        "instagram",
        "facebook",
        "social_media_status"

    ]

    for column in columns:

        if column not in dataset.columns:

            dataset[column] = ""

    return dataset


# ==========================================================
# LOAD EXCEL
# ==========================================================

print()

print("=" * 70)

print(
    "PHASE 9.4 - SOCIAL MEDIA DETECTION"
)

print("=" * 70)


dataset = pd.read_excel(

    EXCEL_FILE

)


print(
    "Rows Loaded:",
    len(dataset)
)


dataset = create_columns(
    dataset
)


# ==========================================================
# START BROWSER
# ==========================================================

browser = BrowserManager()

browser.start()

page = browser.get_page()

search = BingSearch(
    page
)

parser = ResultParser(
    page
)


print()

print(
    "Browser Started Successfully"
)


# ==========================================================
# PROCESS DATASET
# ==========================================================

for index, row in dataset.iterrows():

    print()

    print("=" * 70)

    print(
        f"[{index + 1}/{len(dataset)}]"
    )


    # ------------------------------------------------------
    # BUSINESS NAME
    # ------------------------------------------------------

    shop_name = str(

        row.get(
            "shop_name",
            ""
        )

    ).strip()


    # ------------------------------------------------------
    # CITY
    # ------------------------------------------------------

    city = str(

        row.get(
            "city",
            ""
        )

    ).strip()


    print(
        "Business:",
        shop_name
    )

    print(
        "City:",
        city
    )


    # ======================================================
    # RESUME SUPPORT
    # ======================================================

    current_status = str(

        row.get(
            "social_media_status",
            ""
        )

    ).strip()


    if current_status in {

        "Completed",
        "No Results",
        "Invalid Input"

    }:

        print(
            "Already processed:",
            current_status
        )

        continue


    # ======================================================
    # VALIDATE INPUT
    # ======================================================

    if (

        not shop_name

        or shop_name.lower() == "nan"

        or not city

        or city.lower() == "nan"

    ):

        dataset.at[
            index,
            "social_media_status"
        ] = "Invalid Input"

        continue


    # ======================================================
    # SEARCH
    # ======================================================

    try:

        query = search.search(

            shop_name=shop_name,

            city=city,

            address=None

        )


        print(
            "Search Query:",
            query
        )


        # --------------------------------------------------
        # Get Bing results
        # --------------------------------------------------

        results = parser.get_results()


        print(
            "Results Found:",
            len(results)
        )


        # --------------------------------------------------
        # Temporary storage
        # --------------------------------------------------

        found_social = {

            "instagram": "",
            "facebook": "",
            "linkedin": "",
            "youtube": ""

        }


        # ==================================================
        # PROCESS RESULTS
        # ==================================================

        for result in results[:MAX_RESULTS]:

            url = str(

                result.get(
                    "url",
                    ""
                )

            ).strip()


            if not url:

                continue


            platform = get_social_platform(
                url
            )


            if platform is None:

                continue


            # ------------------------------------------------
            # Only save first result for each platform
            # ------------------------------------------------

            if (

                found_social[platform] == ""

                and is_valid_social_url(
                    url,
                    platform
                )

            ):

                found_social[platform] = url


                print(
                    platform.upper(),
                    "FOUND:",
                    url
                )


        # ==================================================
        # UPDATE DATASET
        # ==================================================

        for platform in [

            "instagram",
            "facebook"
        ]:

            dataset.at[
                index,
                platform
            ] = found_social[platform]


        # ==================================================
        # STATUS
        # ==================================================

        if any(
            found_social.values()
        ):

            dataset.at[
                index,
                "social_media_status"
            ] = "Completed"


            print(
                "Social media found."
            )

        else:

            dataset.at[
                index,
                "social_media_status"
            ] = "No Results"


            print(
                "No social media found."
            )


    except Exception as e:

        print(
            "Search Error:",
            e
        )


        dataset.at[
            index,
            "social_media_status"
        ] = "Error"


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
    "PHASE 9.4 COMPLETED"
)

print("=" * 70)

print(
    "Updated File:",
    EXCEL_FILE
)