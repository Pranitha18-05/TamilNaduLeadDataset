from browser import BrowserManager

browser = BrowserManager()

browser.start()

page = browser.get_page()

page.goto("https://www.bing.com")

input("Press ENTER to close browser...")

browser.stop()