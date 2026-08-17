from urllib.parse import quote_plus
from app.utils.query_builder import build_query


class BingSearch:

    def __init__(self, page):

        self.page = page

        self.initialized = False


    def search(

        self,

        shop_name,

        city,

        address=None

    ):

        query = build_query(shop_name,city,address)
        if query is None:
            return None

        if not self.initialized:

            self.page.goto(

                "https://www.bing.com",

                wait_until="networkidle"

            )

            self.initialized = True

        search_box = self.page.locator('textarea[name="q"], input[name="q"]').first

        search_box.fill("")

        search_box.fill(query)

        search_box.press("Enter")

        for _ in range(3):

            try:

                self.page.locator(

            "li.b_algo"

        ).first.wait_for(

            timeout=15000

        )

                break

            except:

                self.page.reload()

        return query