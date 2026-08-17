import re
import pandas as pd
import requests

INPUT_FILE = "output/enhanced_lead_dataset.xlsx"


def extract_social_links(html):

    patterns = {

        "instagram":
        r"https?://(?:www\.)?instagram\.com/[A-Za-z0-9_.-]+",

        "facebook":
        r"https?://(?:www\.)?facebook\.com/[A-Za-z0-9_.-]+",

        "linkedin":
        r"https?://(?:www\.)?linkedin\.com/[A-Za-z0-9_/\-]+",

        "youtube":
        r"https?://(?:www\.)?youtube\.com/[A-Za-z0-9_/\-]+",

        "twitter_x":
        r"https?://(?:www\.)?(?:twitter\.com|x\.com)/[A-Za-z0-9_]+",

        "whatsapp":
        r"https?://(?:wa\.me|api\.whatsapp\.com)/[^\s\"'>]+",

        "telegram":
        r"https?://(?:t\.me|telegram\.me)/[A-Za-z0-9_]+",

        "pinterest":
        r"https?://(?:www\.)?pinterest\.com/[A-Za-z0-9_/\-]+"

    }

    result = {}

    for platform, pattern in patterns.items():

        match = re.search(pattern, html, re.IGNORECASE)

        if match:

            result[platform] = match.group(0)

        else:

            result[platform] = "None"

    return result


def main():

    print("=" * 60)
    print("SOCIAL MEDIA DETECTION")
    print("=" * 60)

    dataset = pd.read_excel(INPUT_FILE)

    columns = [

        "instagram",
        "facebook",
        "linkedin",
        "youtube",
        "twitter_x",
        "whatsapp",
        "telegram",
        "pinterest",
        "social_platforms",
        "social_count"

    ]

    for col in columns:

        if col not in dataset.columns:

            if col == "social_count":

                dataset[col] = 0

            else:

                dataset[col] = "None"

    total = len(dataset)

    for index, row in dataset.iterrows():

        if row["website_verified"] != "Yes":

            continue

        website = row["website"]

        try:

            response = requests.get(

                website,

                timeout=10,

                headers={

                    "User-Agent":
                    "LeadGenPlatform"

                }

            )

            html = response.text

            links = extract_social_links(html)

            found = []

            for platform, url in links.items():

                dataset.loc[index, platform] = url

                if url != "None":

                    found.append(platform)

            dataset.loc[
                index,
                "social_platforms"
            ] = ", ".join(found) if found else "None"

            dataset.loc[
                index,
                "social_count"
            ] = len(found)

        except Exception:

            continue

        if (index + 1) % 100 == 0:

            print(
                f"Processed {index+1}/{total}"
            )

    dataset.to_excel(

        INPUT_FILE,

        index=False

    )

    print("\nDataset Updated Successfully.")


if __name__ == "__main__":

    main()