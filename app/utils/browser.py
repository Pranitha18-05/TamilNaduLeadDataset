from playwright.sync_api import sync_playwright


class BrowserManager:

    def __init__(self):

        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

    def start(self):

        self.playwright = sync_playwright().start()

        self.browser = self.playwright.chromium.launch(

            headless=False,

            slow_mo=200

        )

        self.context = self.browser.new_context()

        self.page = self.context.new_page()

        print("Browser Started Successfully")

    def get_page(self):

        return self.page

    def new_page(self):

        page = self.context.new_page()

        page.set_default_timeout(10000)

        page.set_default_navigation_timeout(10000)

        return page

    def close_page(self, page):

        try:

            if page and not page.is_closed():

                page.close()

        except Exception:

            pass

    def stop(self):

        try:

            if self.browser:

                self.browser.close()

        except Exception:

            pass

        try:

            if self.playwright:

                self.playwright.stop()

        except Exception:

            pass

        print("Browser Closed")