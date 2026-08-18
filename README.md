\# Tamil Nadu Business Data Collection \& Lead Generation



An end-to-end data collection and enrichment project focused on building a structured business dataset for Tamil Nadu.



The project uses \*\*OpenStreetMap (OSM)\*\* for initial business data collection and \*\*Bing Search with Playwright\*\* for website and contact-information enrichment.



A modern web UI was also developed to allow users to filter and download business data based on cities and shop types.



\---



\## Project Overview



The project was developed to collect and organize useful business information from multiple cities across Tamil Nadu.



The overall workflow is:



OSM Data Collection

&#x20;       ↓

Data Cleaning \& Organization

&#x20;       ↓

Location Correction

&#x20;       ↓

Lead Scoring \& Prioritization

&#x20;       ↓

Bing Search + Playwright Enrichment

&#x20;       ↓

Website Verification

&#x20;       ↓

Email / Instagram / Facebook Detection

&#x20;       ↓

Master Excel Dataset

&#x20;       ↓

Modern Web UI

&#x20;       ↓

Filter \& Download Business Data



\---



\## Key Features



\- Business data collection using OpenStreetMap

\- Data collection across \*\*20 cities in Tamil Nadu\*\*

\- Salem location correction to ensure the data represents \*\*Salem, Tamil Nadu\*\*

\- Business data cleaning and organization

\- Business category and shop-type classification

\- Lead scoring and lead prioritization

\- Website collection

\- Official website verification

\- Directory and aggregator website filtering

\- Email extraction

\- Instagram detection

\- Facebook detection

\- Missing-value handling

\- Modern web-based dashboard

\- Multi-city filtering

\- Multi-shop-type filtering

\- Filtered Excel download



\---



\# Data Collection



\## OpenStreetMap



OpenStreetMap was used as the primary source for collecting business information.



The collected data includes information such as:



\- Business name

\- Address

\- Phone

\- Website

\- Latitude

\- Longitude

\- Shop type

\- Business category

\- OSM ID

\- OSM type



Business data was collected for approximately:



\*\*20 cities across Tamil Nadu.\*\*



\---



\# Salem Data Correction



During data validation, an issue was identified with Salem data where some records could be associated with \*\*Salem, USA\*\* instead of Salem, Tamil Nadu.



The Salem dataset was therefore corrected to ensure that the records represent:



\*\*Salem, Tamil Nadu, India\*\*



The corrected Salem data was then integrated into the master dataset.



\---



\# Data Cleaning \& Lead Qualification



The raw OSM data contained records that were not useful for business lead generation.



Examples included:



\- Bus stands

\- Wells

\- Landmarks

\- Irrelevant entities

\- Permanently closed businesses

\- Businesses from incorrect categories

\- Duplicate or unsuitable records



These records were removed or filtered so that the final dataset focuses on useful commercial businesses.



\---



\# Lead Scoring



The cleaned dataset was organized using lead-related fields such as:



```text

has\_website

lead\_percentage

lead\_score

lead\_priority

