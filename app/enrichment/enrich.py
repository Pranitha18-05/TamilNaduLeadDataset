import pandas as pd

from app.config.settings import INPUT_EXCEL
from app.utils.constants import BUSINESS_TYPE_MAPPING


class DatasetEnricher:

    def __init__(self, input_file=None):

        self.input_file = input_file if input_file else INPUT_EXCEL

        self.dataset = None

    def load_dataset(self):

        print("Loading dataset...")

        self.dataset = pd.read_excel(INPUT_EXCEL)

        print(f"Rows Loaded : {len(self.dataset)}")

        print(f"Columns     : {len(self.dataset.columns)}")

    def rename_business_type(self):

        if "osm_type" not in self.dataset.columns:

            print("osm_type column not found.")

            return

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

            .map(BUSINESS_TYPE_MAPPING)

            .fillna("Unknown")

        )

        print("business_type column created.")

    def get_dataset(self):

        return self.dataset