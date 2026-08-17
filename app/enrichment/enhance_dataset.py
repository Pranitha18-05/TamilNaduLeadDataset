import re

import pandas as pd
import requests

from pathlib import Path
from urllib.parse import urlparse

class DatasetEnricher:

    def __init__(self, input_file):

        self.input_file = Path(input_file)

        self.output_folder = Path("output")

        self.output_folder.mkdir(exist_ok=True)

        self.dataset = None

    # ----------------------------------------------------
    # Load Dataset
    # ----------------------------------------------------

    def load_dataset(self):

        print("=" * 60)
        print("Loading Dataset")
        print("=" * 60)

        self.dataset = pd.read_excel(self.input_file)

        print("Rows :", len(self.dataset))
        print("Columns :", len(self.dataset.columns))

    # ----------------------------------------------------
    # Validate Required Columns
    # ----------------------------------------------------

    def validate_columns(self):

        print("\nChecking Required Columns...")

        required_columns = [

            "city",
            "tier",
            "main_category",
            "shop_type",
            "shop_name",
            "address",
            "phone",
            "website",
            "latitude",
            "longitude",
            "osm_id",
            "osm_type"

        ]

        missing_columns = []

        for column in required_columns:

            if column not in self.dataset.columns:

                missing_columns.append(column)

        if len(missing_columns) > 0:

            print("\nMissing Columns Found:")

            for col in missing_columns:

                print(col)

            raise Exception("Dataset validation failed.")

        print("All required columns are available.")

    # ----------------------------------------------------
    # Rename Business Type
    # ----------------------------------------------------

    def rename_business_type(self):

        print("\nStandardizing business type...")

        mapping = {

            "node": "Single Location",
            "way": "Building",
            "relation": "Complex Property"

        }

        self.dataset.rename(

            columns={

                "osm_type": "business_type"

            },

            inplace=True

        )

        self.dataset["business_type"] = (

            self.dataset["business_type"]

            .astype(str)

            .str.lower()

            .map(mapping)

            .fillna("Unknown")

        )

        print("business_type created.")

    # ----------------------------------------------------
    # Replace Empty Values
    # ----------------------------------------------------

    def clean_empty_values(self):

        print("\nCleaning Empty Values...")

        self.dataset.fillna("None", inplace=True)

        print("Missing values replaced with 'None'.")

    # ----------------------------------------------------
    # Prepare Enrichment Columns
    # ----------------------------------------------------

    def prepare_enrichment_columns(self):

        print("\nPreparing enrichment columns...")

        enrichment_columns = {

            "website_verified": "Pending",

            "website_status": "Not Checked",

            "primary_email": "None",

            "additional_emails": "None",

            "email_count": 0,

            "google_search_presence": "Pending",

            "google_maps_presence": "Pending",

            "google_maps_rating": "None",

            "google_reviews": 0,

            "instagram": "None",

            "facebook": "None",

            "linkedin": "None",

            "youtube": "None",

            "social_platforms": "None",

            "business_size": "Unknown"

        }

        for column, default_value in enrichment_columns.items():

            if column not in self.dataset.columns:

                self.dataset[column] = default_value

        print("Enrichment columns created.")


    # ----------------------------------------------------
    # Normalize Website URL
    # ----------------------------------------------------

    def normalize_website(self, website):

        if pd.isna(website):

            return None

        website = str(website).strip()

        if website == "":

            return None

        if website.lower() == "none":

            return None

        parsed = urlparse(website)

        if not parsed.scheme:

            website = "https://" + website

        return website

    # ----------------------------------------------------
    # Verify Websites
    # ----------------------------------------------------

    def verify_websites(self):

        print("\nVerifying Websites...\n")

        total = len(self.dataset)

        for index, row in self.dataset.iterrows():

            website = self.normalize_website(

                row["website"]

            )

            if website is None:

                self.dataset.loc[

                    index,

                    "website_verified"

                ] = "No"

                self.dataset.loc[

                    index,

                    "website_status"

                ] = "Not Available"

                continue

            try:

                response = requests.get(

                    website,

                    timeout=10,

                    allow_redirects=True,

                    headers={

                        "User-Agent":

                        "LeadGenPlatform"

                    }

                )

                self.dataset.loc[

                    index,

                    "website"

                ] = website

                self.dataset.loc[

                    index,

                    "website_verified"

                ] = "Yes"

                self.dataset.loc[

                    index,

                    "website_status"

                ] = str(

                    response.status_code

                )

            except requests.exceptions.RequestException:

                self.dataset.loc[

                    index,

                    "website_verified"

                ] = "No"

                self.dataset.loc[

                    index,

                    "website_status"

                ] = "Connection Failed"

            if (index + 1) % 100 == 0:

                print(

                    f"Processed {index+1}/{total}"

                )

    # ----------------------------------------------------
    # Extract Emails
    # ----------------------------------------------------

    def extract_emails(self):

        print("\nExtracting Emails...\n")

        email_pattern = re.compile(

            r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"

        )

        total = len(self.dataset)

        for index, row in self.dataset.iterrows():

            if row["website_verified"] != "Yes":

                continue

            website = row["website"]

            try:

                response = requests.get(

                    website,

                    timeout=10,

                    headers={

                        "User-Agent": "LeadGenPlatform"

                    }

                )

                html = response.text

                emails = sorted(

                    list(

                        set(

                            email_pattern.findall(html)

                        )

                    )

                )

                if len(emails) == 0:

                    self.dataset.loc[

                        index,

                        "primary_email"

                    ] = "None"

                    self.dataset.loc[

                        index,

                        "additional_emails"

                    ] = "None"

                    self.dataset.loc[

                        index,

                        "email_count"

                    ] = 0

                else:

                    self.dataset.loc[

                        index,

                        "primary_email"

                    ] = emails[0]

                    if len(emails) > 1:

                        self.dataset.loc[

                            index,

                            "additional_emails"

                        ] = "; ".join(

                            emails[1:]

                        )

                    else:

                        self.dataset.loc[

                            index,

                            "additional_emails"

                        ] = "None"

                    self.dataset.loc[

                        index,

                        "email_count"

                    ] = len(emails)

            except Exception:

                self.dataset.loc[

                    index,

                    "primary_email"

                ] = "None"

                self.dataset.loc[

                    index,

                    "additional_emails"

                ] = "None"

                self.dataset.loc[

                    index,

                    "email_count"

                ] = 0

            if (index + 1) % 100 == 0:

                print(

                    f"Processed {index+1}/{total}"

                )

    def save_dataset(self):

        output_file = self.output_folder / "enhanced_lead_dataset.xlsx"
        self.dataset.to_excel(

            output_file,

            index=False

        )

        print("\nDataset Saved Successfully")

        print(output_file)

    # ----------------------------------------------------
    # Run
    # ----------------------------------------------------

    def run(self):

        self.load_dataset()

        self.validate_columns()

        self.rename_business_type()

        self.clean_empty_values()

        self.prepare_enrichment_columns()

        self.verify_websites()

        self.extract_emails()

        self.save_dataset()