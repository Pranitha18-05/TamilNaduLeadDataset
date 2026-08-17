import time
import json
import pandas as pd

from app.utils.browser import BrowserManager
from app.utils.search import BingSearch
from app.utils.result_parser import ResultParser


# ==========================================================
# CONFIGURATION
# ==========================================================

EXCEL_FILE = "output/advanced_lead_scoring.xlsx"

# The structured output file you can feed directly to an external AI
AI_EXPORT_FILE = "output/websites_to_verify.json"

SAVE_INTERVAL = 1

DELAY_SECONDS = 3


# ==========================================================
# BLACKLIST DOMAINS
# ==========================================================

BLACKLIST_DOMAINS = {
    "justdial.com",
    "indiamart.com",
    "sulekha.com",
    "asklaila.com",
    "yellowpages.com",
    "facebook.com",
    "instagram.com",
    "linkedin.com",
    "youtube.com",
    "x.com",
    "twitter.com",
    "zomato.com",
    "swiggy.com",
    "magicpin.in",
    "tripadvisor.com",
    "amazon.in",
    "flipkart.com",
    "snapdeal.com",
    "tradeindia.com",
    "exportersindia.com"
}


# ==========================================================
# DOMAIN FILTER HELPER
# ==========================================================

def is_official_candidate(url):
    try:
        from urllib.parse import urlparse
        # Normalize and extract domain
        parsed_url = urlparse(url.lower().strip())
        domain = parsed_url.netloc
        
        # Remove 'www.' prefix if present
        if domain.startswith("www."):
            domain = domain[4:]
            
        # Check if domain itself or its parent is blacklisted
        for blacklisted in BLACKLIST_DOMAINS:
            if domain == blacklisted or domain.endswith("." + blacklisted):
                return False
        return True
    except:
        return False


# ==========================================================
# LOAD DATASET
# ==========================================================

print()
print("=" * 70)
print("WEBSITE EXTRACTION FOR AI VERIFICATION")
print("=" * 70)

dataset = pd.read_excel(EXCEL_FILE)
print("Rows Loaded :", len(dataset))


# ==========================================================
# CREATE & CAST NEW COLUMNS IF NOT PRESENT
# ==========================================================

required_columns = {
    "verified_website": "",
    "website_status": ""
}

for column, default_value in required_columns.items():
    if column not in dataset.columns:
        dataset[column] = default_value

dataset["verified_website"] = dataset["verified_website"].astype(object)
dataset["website_status"] = dataset["website_status"].astype(object)

print("Columns Ready")


# ==========================================================
# LOAD EXISTING AI EXPORT ARCHIVE (IF ANY)
# ==========================================================

try:
    with open(AI_EXPORT_FILE, "r", encoding="utf-8") as f:
        ai_export_data = json.load(f)
except:
    ai_export_data = {}


# ==========================================================
# START BROWSER
# ==========================================================

browser = BrowserManager()
browser.start()

page = browser.get_page()
search = BingSearch(page)
parser = ResultParser(page)

print("Browser Started")


# ==========================================================
# MAIN LOOP STARTS BELOW
# ==========================================================

for index, row in dataset.iterrows():

    # Skip rows that are already explicitly logged or processed
    status = str(row["website_status"]).strip()
    if status in ["Verified", "Pending AI Verification"]:
        continue

    print()
    print("=" * 60)
    print(f"{index + 1} / {len(dataset)}")
    
    shop_name = row["shop_name"]
    city = row["city"]
    address = row["address"]
    
    print(f"Shop: {shop_name}")

    try:
        # Execute targeted search query
        query = search.search(
            shop_name=shop_name,
            city=city,
            address=address
        )

        if query is None:
            dataset.at[index, "verified_website"] = ""
            dataset.at[index, "website_status"] = "Skipped"
            continue

        # Extract search elements
        raw_results = parser.get_results()
        candidate_urls = []

        # Filter out invalid structures and directory blacklists
        for result in raw_results:
            url = result.get("url", "").strip()
            
            if not url.startswith("http"):
                continue
                
            if not is_official_candidate(url):
                continue
                
            candidate_urls.append(url)
            
            # Bound collections strictly to Top 3 valid entries
            if len(candidate_urls) == 3:
                break

        if candidate_urls:
            # Map structural details into the JSON payload for AI consumption
            ai_export_data[str(index)] = {
                "excel_row_index": index,
                "shop_name": shop_name,
                "city": city,
                "address": address,
                "top_candidates": candidate_urls
            }
            
            dataset.at[index, "verified_website"] = "Check Export File"
            dataset.at[index, "website_status"] = "Pending AI Verification"
            print(f"Collected {len(candidate_urls)} options for AI inspection.")
        else:
            dataset.at[index, "verified_website"] = ""
            dataset.at[index, "website_status"] = "Not Found"
            print("No valid, non-blacklisted official domains returned.")

    except Exception as e:
        dataset.at[index, "verified_website"] = ""
        dataset.at[index, "website_status"] = "Error"
        print(f"Process Exception: {e}")

    # Checkpoint Saves
    if (index + 1) % SAVE_INTERVAL == 0:
        dataset.to_excel(EXCEL_FILE, index=False)
        with open(AI_EXPORT_FILE, "w", encoding="utf-8") as f:
            json.dump(ai_export_data, f, indent=4, ensure_ascii=False)
        print("\nCheckpoint Progress Saved.")

    time.sleep(DELAY_SECONDS)


# ==========================================================
# FINAL COMPILATION SAVE
# ==========================================================

dataset.to_excel(EXCEL_FILE, index=False)
with open(AI_EXPORT_FILE, "w", encoding="utf-8") as f:
    json.dump(ai_export_data, f, indent=4, ensure_ascii=False)

browser.stop()

print()
print("=" * 60)
print("Candidate Extraction Sequence Finished")
print(f"Batch payload ready for external LLM parsing at: {AI_EXPORT_FILE}")
print("=" * 60)
