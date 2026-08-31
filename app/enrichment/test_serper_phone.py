import os
import re
import requests
import pandas as pd
import phonenumbers
import time

from dotenv import load_dotenv


# ==========================================================
# CONFIGURATION
# ==========================================================

MASTER_FILE = (
    "output/advanced_lead_scoring_ready.xlsx"
)

BACKUP_FILE = (
    "output/advanced_lead_scoring_before_serper_phone.xlsx"
)

START_INDEX = 0

SERPER_URL = (
    "https://google.serper.dev/search"
)

SAVE_EVERY = 1


# ==========================================================
# LOAD API KEY
# ==========================================================

load_dotenv()

SERPER_API_KEY = os.getenv(
    "SERPER_API_KEY"
)

if not SERPER_API_KEY:

    raise ValueError(
        "SERPER_API_KEY not found in .env"
    )


# ==========================================================
# INVALID / MISSING PHONE VALUES
# ==========================================================

MISSING_PHONE_VALUES = {
    "",
    "nan",
    "none",
    "null"
}


# ==========================================================
# PHONE PATTERN
# ==========================================================

PHONE_PATTERN = re.compile(
    r"""
    (?<!\d)
    (?:
        \+91[\s\-()]*
    )?
    (?:
        [6-9]\d{2}
        [\s\-()]*
        \d{3}
        [\s\-()]*
        \d{4}
        |
        0\d{2,4}
        [\s\-()]*
        \d{5,8}
    )
    (?!\d)
    """,
    re.VERBOSE
)


# ==========================================================
# CLEAN VALUE
# ==========================================================

def clean_value(value):

    if pd.isna(value):
        return ""

    return str(value).strip()


# ==========================================================
# CHECK WHETHER PHONE IS MISSING
# ==========================================================

def phone_is_missing(value):

    value = clean_value(
        value
    ).lower()

    return value in MISSING_PHONE_VALUES


# ==========================================================
# NORMALIZE PHONE
# ==========================================================

def normalize_phone(
    raw_phone
):

    if not raw_phone:
        return None

    raw_phone = str(
        raw_phone
    ).strip()


    # ------------------------------------------------------
    # phonenumbers validation
    # ------------------------------------------------------

    try:

        parsed = phonenumbers.parse(
            raw_phone,
            "IN"
        )

        if phonenumbers.is_valid_number(
            parsed
        ):

            return phonenumbers.format_number(
                parsed,
                phonenumbers.PhoneNumberFormat.E164
            )

    except Exception:

        pass


    # ------------------------------------------------------
    # digits fallback
    # ------------------------------------------------------

    digits = re.sub(
        r"\D",
        "",
        raw_phone
    )


    # +91XXXXXXXXXX
    if (
        len(digits) == 12
        and
        digits.startswith("91")
    ):

        mobile = digits[2:]

        if mobile.startswith(
            (
                "6",
                "7",
                "8",
                "9"
            )
        ):

            return "+91" + mobile


    # 10 digit mobile
    if (
        len(digits) == 10
        and
        digits.startswith(
            (
                "6",
                "7",
                "8",
                "9"
            )
        )
    ):

        return "+91" + digits


    return None


# ==========================================================
# EXTRACT PHONE NUMBERS
# ==========================================================

def extract_phones(
    text
):

    if not text:

        return []


    phones = []


    matches = PHONE_PATTERN.findall(
        text
    )


    for candidate in matches:

        phone = normalize_phone(
            candidate
        )


        if (
            phone
            and
            phone not in phones
        ):

            phones.append(
                phone
            )


    return phones


# ==========================================================
# NORMALIZE TEXT
# ==========================================================

def normalize_text(
    text
):

    text = str(text).lower()


    for char in [
        ",",
        ".",
        "-",
        "_",
        "&",
        "/",
        "'",
        '"',
        "(",
        ")",
        ":",
        "|"
    ]:

        text = text.replace(
            char,
            " "
        )


    return " ".join(
        text.split()
    )


# ==========================================================
# BUSINESS NAME TOKENS
# ==========================================================

def get_name_tokens(
    shop_name
):

    ignored = {

        "the",
        "and",
        "shop",
        "store",
        "stores",
        "bakery",
        "bakers",
        "super",
        "market",
        "mart",
        "chennai",
        "salem",
        "madurai",
        "coimbatore",
        "india"

    }


    normalized = normalize_text(
        shop_name
    )


    return [
        word
        for word in normalized.split()
        if len(word) >= 3
        and word not in ignored
    ]


# ==========================================================
# SERPER SEARCH
# ==========================================================

def serper_search(
    shop_name,
    city
):

    query = (
        f'"{shop_name}" '
        f'"{city}" '
        f'phone'
    )


    headers = {

        "X-API-KEY":
            SERPER_API_KEY,

        "Content-Type":
            "application/json"

    }


    payload = {

        "q":
            query,

        "gl":
            "in",

        "hl":
            "en",

        "num":
            10

    }


    response = requests.post(

        SERPER_URL,

        headers=headers,

        json=payload,

        timeout=30

    )


    response.raise_for_status()


    return (
        query,
        response.json()
    )


# ==========================================================
# FIND PHONE FROM SERPER
# ==========================================================

def find_phone(
    data,
    shop_name,
    city
):

    texts = []


    # ------------------------------------------------------
    # Knowledge graph
    # ------------------------------------------------------

    knowledge_graph = data.get(
        "knowledgeGraph",
        {}
    )


    if knowledge_graph:

        texts.append(
            str(
                knowledge_graph
            )
        )


    # ------------------------------------------------------
    # Answer box / AI-related result content
    # ------------------------------------------------------

    answer_box = data.get(
        "answerBox",
        {}
    )


    if answer_box:

        texts.append(
            str(
                answer_box
            )
        )


    # ------------------------------------------------------
    # Organic results
    # ------------------------------------------------------

    for result in data.get(
        "organic",
        []
    ):

        texts.append(
            str(
                result
            )
        )


    combined_text = "\n".join(
        texts
    )


    phones = extract_phones(
        combined_text
    )


    if not phones:

        return []


    # ------------------------------------------------------
    # Score candidates by business context
    # ------------------------------------------------------

    normalized_text = normalize_text(
        combined_text
    )


    name_tokens = get_name_tokens(
        shop_name
    )


    city_token = normalize_text(
        city
    )


    scored = []


    for phone in phones:

        phone_digits = phone.replace(
            "+91",
            ""
        )


        position = normalized_text.find(
            phone_digits
        )


        if position < 0:

            position = normalized_text.find(
                phone
            )


        if position < 0:

            continue


        start = max(
            0,
            position - 700
        )


        end = min(
            len(normalized_text),
            position + 700
        )


        nearby = normalized_text[
            start:end
        ]


        name_matches = sum(

            1

            for token in name_tokens

            if token in nearby

        )


        city_match = (
            city_token
            and
            city_token in nearby
        )


        score = (
            name_matches * 3
            +
            (2 if city_match else 0)
        )


        scored.append(
            (
                score,
                phone
            )
        )


    scored.sort(
        key=lambda item: item[0],
        reverse=True
    )


    # ------------------------------------------------------
    # Conservative acceptance
    # ------------------------------------------------------

    if scored:

        best_score, best_phone = (
            scored[0]
        )


        if best_score >= 3:

            return [
                best_phone
            ]


    return []


# ==========================================================
# LOAD MASTER
# ==========================================================

print()
print("=" * 70)
print("PHASE 9.8 - SERPER PHONE ENRICHMENT")
print("=" * 70)


df = pd.read_excel(
    MASTER_FILE
)


print()
print(
    "Total master rows:",
    len(df)
)


# ==========================================================
# REQUIRED COLUMNS
# ==========================================================

required_columns = [
    "shop_name",
    "city",
    "phone"
]


for column in required_columns:

    if column not in df.columns:

        raise ValueError(
            f"Missing required column: {column}"
        )


# ==========================================================
# BACKUP
# ==========================================================

print()
print(
    "Creating backup..."
)


df.to_excel(
    BACKUP_FILE,
    index=False
)


print(
    "Backup:",
    BACKUP_FILE
)


# ==========================================================
# BUILD ONLY MISSING-PHONE LIST
# ==========================================================

pending_indices = []


for index in df.index:

    if index < START_INDEX:

        continue


    phone = df.loc[
        index,
        "phone"
    ]


    # ------------------------------------------------------
    # ONLY blank / NOT FOUND
    # ------------------------------------------------------

    if phone_is_missing(
        phone
    ):

        pending_indices.append(
            index
        )


print()
print(
    "Starting index:",
    START_INDEX
)

print(
    "Rows requiring phone check:",
    len(pending_indices)
)


# ==========================================================
# PROCESS
# ==========================================================

for position, index in enumerate(
    pending_indices,
    start=1
):

    shop_name = clean_value(
        df.loc[
            index,
            "shop_name"
        ]
    )


    city = clean_value(
        df.loc[
            index,
            "city"
        ]
    )


    print()
    print("=" * 70)

    print(
        f"[{position}/{len(pending_indices)}]"
    )

    print(
        "Index:",
        index
    )

    print(
        "Business:",
        shop_name
    )

    print(
        "City:",
        city
    )


    if not shop_name or not city:

        df.loc[
            index,
            "phone"
        ] = "NOT FOUND"

        print(
            "Invalid business/city -> NOT FOUND"
        )

        df.to_excel(
            MASTER_FILE,
            index=False
        )

        continue


    # ======================================================
    # SERPER
    # ======================================================

    try:

        query, data = serper_search(
            shop_name,
            city
        )


        print(
            "Query:",
            query
        )


        phones = find_phone(
            data,
            shop_name,
            city
        )


        if phones:

            df.loc[
                index,
                "phone"
            ] = phones[0]


            print(
                "PHONE FOUND:",
                phones[0]
            )


        else:

            df.loc[
                index,
                "phone"
            ] = "NOT FOUND"


            print(
                "PHONE: NOT FOUND"
            )


    except Exception as e:

        print(
            "Serper error:",
            e
        )


        # Keep retryable as NOT FOUND
        df.loc[
            index,
            "phone"
        ] = "NOT FOUND"


    # ======================================================
    # SAVE AFTER EACH ROW
    # ======================================================

    df.to_excel(
        MASTER_FILE,
        index=False
    )


    print(
        "Progress saved."
    )


    time.sleep(
        1
    )


# ==========================================================
# FINAL
# ==========================================================

df.to_excel(
    MASTER_FILE,
    index=False
)


print()
print("=" * 70)

print(
    "PHASE 9.8 COMPLETED"
)

print("=" * 70)

print(
    "Updated master:",
    MASTER_FILE
)

print(
    "Backup:",
    BACKUP_FILE
)

print("=" * 70)