from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.requests import Request
from typing import List


import pandas as pd
import os
import io


# ==========================================================
# CONFIGURATION
# ==========================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

MASTER_FILE = os.path.join(
    BASE_DIR,
    "output",
    "advanced_lead_scoring_ready.xlsx"
)


# ==========================================================
# FASTAPI
# ==========================================================

app = FastAPI(
    title="Tamil Nadu Business Lead Generator",
    version="1.0.0"
)


# ==========================================================
# UI DIRECTORIES
# ==========================================================

UI_DIR = os.path.dirname(
    os.path.abspath(__file__)
)


STATIC_DIR = os.path.join(
    UI_DIR,
    "static"
)


TEMPLATE_DIR = os.path.join(
    UI_DIR,
    "templates"
)


app.mount(
    "/static",
    StaticFiles(
        directory=STATIC_DIR
    ),
    name="static"
)


templates = Jinja2Templates(
    directory=TEMPLATE_DIR
)


# ==========================================================
# LOAD MASTER EXCEL
# READ ONLY
# ==========================================================

if not os.path.exists(MASTER_FILE):

    raise FileNotFoundError(
        f"Master Excel not found:\n{MASTER_FILE}"
    )


print("=" * 70)
print("LOADING MASTER EXCEL")
print("=" * 70)


df = pd.read_excel(
    MASTER_FILE
)


print(
    f"Master rows loaded: {len(df)}"
)

print(
    f"Master columns: {len(df.columns)}"
)


# ==========================================================
# CLEAN DATA
# ==========================================================

df = df.fillna("")


for column in df.columns:

    df[column] = df[column].astype(str)


# ==========================================================
# REQUIRED FILTER COLUMNS
# ==========================================================

if "city" not in df.columns:

    raise ValueError(
        "city column not found in master Excel."
    )


if "shop_type" not in df.columns:

    raise ValueError(
        "shop_type column not found in master Excel."
    )


# ==========================================================
# OUTPUT COLUMNS
#
# osm_id is intentionally NOT included.
# ==========================================================

OUTPUT_COLUMNS = [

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
    "osm_type",
    "has_website",
    "lead_percentage",
    "lead_score",
    "lead_priority",
    "verified_website",
    "facebook_link",
    "instagram_link",
    "email"

]


# ==========================================================
# HANDLE POSSIBLE WEBSITE COLUMN SPELLING
# ==========================================================

if (
    "verified_website" not in df.columns
    and
    "verfied_website" in df.columns
):

    df["verified_website"] = df[
        "verfied_website"
    ]


# ==========================================================
# CREATE MISSING OUTPUT COLUMNS IF NECESSARY
# ==========================================================

for column in OUTPUT_COLUMNS:

    if column not in df.columns:

        df[column] = ""


# ==========================================================
# FILTER OPTIONS
# ==========================================================

CITIES = sorted(
    [
        value
        for value in df["city"].unique()
        if value.strip()
    ]
)


SHOP_TYPES = sorted(
    [
        value
        for value in df["shop_type"].unique()
        if value.strip()
    ]
)


print(
    f"Cities available: {len(CITIES)}"
)


print(
    f"Shop types available: {len(SHOP_TYPES)}"
)


# ==========================================================
# HOME PAGE
# ==========================================================

@app.get(
    "/",
    response_class=HTMLResponse
)
async def dashboard(
    request: Request
):

    # IMPORTANT:
    # Use named arguments here.
    # This fixes the TemplateResponse error.

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


# ==========================================================
# FILTER OPTIONS API
# ==========================================================

@app.get(
    "/api/filters"
)
async def get_filters():

    return {
        "cities": CITIES,
        "shop_types": SHOP_TYPES
    }


# ==========================================================
# COMMON FILTER FUNCTION
# ==========================================================

def filter_businesses(
    cities,
    shop_types
):

    if not cities or not shop_types:

        return df.iloc[0:0].copy()


    filtered = df[
        df["city"].isin(cities)
    ]


    filtered = filtered[
        filtered["shop_type"].isin(
            shop_types
        )
    ]


    return filtered


# ==========================================================
# BUSINESS FILTER API
# ==========================================================

@app.get(
    "/api/businesses"
)
async def get_businesses(

    cities: List[str] = Query(
        default=[]
    ),

    shop_types: List[str] = Query(
        default=[]
    )
):

    filtered = filter_businesses(
        cities,
        shop_types
    )


    output = filtered[
        OUTPUT_COLUMNS
    ].copy()


    records = output.to_dict(
        orient="records"
    )


    return {

        "total": len(records),

        "records": records

    }


# ==========================================================
# DOWNLOAD FILTERED EXCEL
# ==========================================================

@app.get(
    "/api/download"
)
async def download_excel(

    cities: List[str] = Query(
        default=[]
    ),

    shop_types: List[str] = Query(
        default=[]
    )
):

    filtered = filter_businesses(
        cities,
        shop_types
    )


    # ------------------------------------------------------
    # ONLY USER-REQUIRED COLUMNS
    # ------------------------------------------------------

    output = filtered[
        OUTPUT_COLUMNS
    ].copy()


    # ------------------------------------------------------
    # CREATE EXCEL IN MEMORY
    # ------------------------------------------------------

    excel_buffer = io.BytesIO()


    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        output.to_excel(
            writer,
            index=False,
            sheet_name="Business Leads"
        )


    excel_buffer.seek(0)


    # ------------------------------------------------------
    # FILE NAME
    # ------------------------------------------------------

    if len(cities) == 1:

        city_part = cities[0]

    else:

        city_part = "multiple_cities"


    filename = (
        f"{city_part}_business_leads.xlsx"
    )


    # ------------------------------------------------------
    # RETURN FILE
    # ------------------------------------------------------

    return StreamingResponse(

        excel_buffer,

        media_type=(
            "application/vnd.openxmlformats-"
            "officedocument.spreadsheetml.sheet"
        ),

        headers={
            "Content-Disposition":
                f'attachment; filename="{filename}"'
        }

    )