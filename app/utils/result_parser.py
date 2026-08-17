class ResultParser:

    def __init__(self, page):

        self.page = page

    def get_results(self):

        data = []

        cards = self.page.locator("li.b_algo")

        total = cards.count()

        for i in range(min(total, 10)):

            card = cards.nth(i)

            try:

                title = card.locator("h2").inner_text()

            except Exception:

                title = ""

            try:

                url = card.locator("h2 a").get_attribute("href")

            except Exception:

                url = ""

            try:

                snippet = card.locator(".b_caption p").inner_text()

            except Exception:

                snippet = ""

            data.append(

                {

                    "title": title,

                    "url": url,

                    "snippet": snippet

                }

            )

        return data