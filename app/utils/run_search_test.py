from browser import BrowserManager
from search import BingSearch
from result_parser import ResultParser

browser = BrowserManager()

browser.start()

page = browser.get_page()

search = BingSearch(page)

parser = ResultParser(page)

search.search(

    "A2B",

    "Chennai",

    "Anna Nagar"

)

results = parser.get_results()

for item in results:

    print(item)

input("Press ENTER to close...")

browser.stop()