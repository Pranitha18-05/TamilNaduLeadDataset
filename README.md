# Tamil Nadu Business Data Collection & Lead Generation

An end-to-end data collection and enrichment project focused on building a structured business dataset for Tamil Nadu.

The project uses **OpenStreetMap (OSM)** for initial business data collection and **Bing Search with Playwright** for website and contact-information enrichment.

A modern web UI was also developed to allow users to filter and download business data based on cities and shop types.

---

## Project Overview

The overall workflow is:

OSM Data Collection
        ↓
Data Cleaning & Organization
        ↓
Location Correction
        ↓
Lead Scoring & Prioritization
        ↓
Bing Search + Playwright Enrichment
        ↓
Website Verification
        ↓
Email / Instagram / Facebook Detection
        ↓
Master Excel Dataset
        ↓
Modern Web UI
        ↓
Filter & Download Business Data

---

## Key Features

- Business data collection using OpenStreetMap
- Data collection across **20 cities in Tamil Nadu**
- Salem location correction
- Business data cleaning and organization
- Business category and shop-type classification
- Lead scoring and lead prioritization
- Website collection
- Official website verification
- Directory and aggregator website filtering
- Email extraction
- Instagram detection
- Facebook detection
- Missing-value handling
- Modern web-based dashboard
- Multi-city filtering
- Multi-shop-type filtering
- Filtered Excel download

---

# Technology Stack

### Data Collection

- OpenStreetMap
- Overpass API

### Data Processing

- Python
- Pandas
- OpenPyXL

### Web Search & Enrichment

- Bing Search
- Playwright

### Backend

- FastAPI
- Uvicorn

### Frontend

- HTML
- CSS
- JavaScript

### Data Storage

- Excel

---

# Project Structure

```text
TamilNadu_shops/
│
├── app/
│   ├── enrichment/
│   ├── utils/
│   │
│   └── ui/
│       ├── main.py
│       ├── templates/
│       │   └── index.html
│       └── static/
│           ├── app.js
│           └── style.css
│
├── data/
│
├── output/
│
├── test/
│
├── venv/
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

# Setup & Running the Project

## 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd TamilNadu_shops
```

---

## 2. Create a Virtual Environment

### Windows

```powershell
python -m venv venv
```

Activate it:

```powershell
venv\Scripts\activate
```

After activation, the terminal should show:

```text
(venv)
```

---

## 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

If Playwright is being used for the first time:

```powershell
playwright install
```

---

# Running the Data Pipeline

The enrichment scripts are located under:

```text
app/enrichment/
```

Run the required scripts from the project root using:

```powershell
python -m app.enrichment.<module_name>
```

Examples:

### Website Verification

```powershell
python -m app.enrichment.website_verifier
```

### Email Extraction

```powershell
python -m app.enrichment.email_extractor
```

### Instagram / Facebook / Email Extraction

```powershell
python -m app.enrichment.social_email_extractor
```

### Google Search Enrichment

```powershell
python -m app.enrichment.google_search_salem
```

Only run enrichment scripts when the required input data is ready.

---

# Running the Modern UI

The modern UI is built using FastAPI.

From the project root:

```powershell
python -m uvicorn app.ui.main:app --reload
```

The server will start at:

```text
http://127.0.0.1:8000
```

Open the address in a browser.

---

# Modern UI Usage

The UI allows users to:

1. Select multiple cities.
2. Select multiple shop types.
3. Apply both filters.
4. View matching businesses.
5. Download the filtered business records as Excel.

Example:

```text
Cities:
✓ Chennai
✓ Salem
✓ Madurai

Shop Types:
✓ Bakery
✓ Supermarket
✓ Clothing
```

The results contain businesses matching the selected city and shop-type filters.

---

# User-Facing Excel Output

The downloaded Excel contains:

```text
city
tier
main_category
shop_type
shop_name
address
phone
website
latitude
longitude
osm_type
has_website
lead_percentage
lead_score
lead_priority
verified_website
facebook_link
instagram_link
email
```

`osm_id` is intentionally excluded from the user-facing download.

---

# Important Data Files

The master dataset is stored in:

```text
output/advanced_lead_scoring_ready.xlsx
```

The UI reads the master Excel and **does not modify it**.

---

# Salem Data Correction

The Salem OSM data was corrected to represent:

```text
Salem, Tamil Nadu, India
```

The corrected Salem data was integrated into the master dataset.

---

# Data Cleaning

The raw OSM dataset contained irrelevant or unsuitable records such as:

- Bus stands
- Wells
- Landmarks
- Unnamed objects
- Permanently closed businesses
- Incorrect categories
- Duplicate or unsuitable records

These were removed or filtered before enrichment.

---

# Lead Scoring

Existing fields are used for lead scoring and prioritization:

```text
has_website
lead_percentage
lead_score
lead_priority
```

Lead priorities include:

```text
HIGH
MEDIUM
LOW
```

The score helps prioritize businesses that may benefit from better online presence.

---

# Website Verification

Bing Search + Playwright is used to identify business websites.

Directory and aggregator websites are not treated as official business websites.

Examples of websites that are rejected as official business websites include:

```text
Justdial
Zomato
Swiggy
Magicpin
Mapcarta
Wanderlog
EasySearch
LatLong
Other directory websites
Other aggregator websites
```

A website is stored in:

```text
verified_website
```

only when it appears to represent the actual business.

---

# Email Extraction

Email addresses are extracted from verified business websites.

The extraction process handles:

- Slow websites
- Navigation errors
- Page timeouts
- Missing email addresses
- Problematic websites

A failure on one website should not stop processing the remaining businesses.

---

# Social Media Detection

The project currently detects:

```text
Instagram
Facebook
```

LinkedIn and YouTube are not included.

Missing information is represented as:

```text
Not Found
```

Existing valid information is preserved.

---

# Data Quality Approach

The project prioritizes:

```text
Correct Business
        +
Correct Location
        +
Correct Category
        +
Official Website
        +
Useful Contact Information
```

The goal is **quality business leads rather than simply collecting large amounts of data**.

---

# Current Status

```text
OSM Data Collection                 ✅ Completed
20 Tamil Nadu Cities               ✅ Completed
Salem Correction                   ✅ Completed
Data Cleaning                      ✅ Completed
Lead Scoring                       ✅ Completed
Lead Prioritization                ✅ Completed
Bing + Playwright Enrichment       ✅ Completed
Website Verification               ✅ Completed
Email Extraction                   ✅ Completed
Instagram Detection                ✅ Completed
Facebook Detection                 ✅ Completed
Master Excel                       ✅ Completed
Modern UI                          🚧 In Development
Multi-City Filtering               🚧 In Development
Multi-Shop-Type Filtering          🚧 In Development
Excel Download                     🚧 In Development
```

---

# Important Notes

- No Google Places API is used in this project.
- No Brave Search API is used.
- Bing Search + Playwright is used for web enrichment.
- The master Excel should not be modified unintentionally.
- Existing valid URLs and contact information should be preserved.
- Directory and aggregator websites should not be treated as official business websites.

---

# Git Commands

## Check project status

```powershell
git status
```

## Add changes

```powershell
git add .
```

## Commit changes

```powershell
git commit -m "Update project documentation and UI"
```

## Push to GitHub

```powershell
git push origin main
```

To check your current branch:

```powershell
git branch --show-current
```

---

# Important Git Safety

Do not commit:

```text
.env
venv/
.venv/
__pycache__/
*.pyc
browser_data/
```

Example `.gitignore`:

```text
.env
venv/
.venv/
__pycache__/
*.pyc
browser_data/
```

Large generated Excel/output files should also be excluded from Git unless they are intentionally part of the repository.

---

# Development Workflow

Recommended workflow:

```text
1. Update code
        ↓
2. Test locally
        ↓
3. Verify generated data
        ↓
4. Run UI
        ↓
5. Test filters
        ↓
6. Test Excel download
        ↓
7. git status
        ↓
8. git add .
        ↓
9. git commit
        ↓
10. git push
```

---

## Author

Tamil Nadu Business Data Collection & Lead Generation Project.
