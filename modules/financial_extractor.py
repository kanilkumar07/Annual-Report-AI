
import csv
import json
import os
import re

from config import CHUNKS_FOLDER, FINANCIAL_DATA_FOLDER

FINANCIAL_METRICS = {
    "Revenue": [
        "total revenue",
        "revenue from operations",
        "sales revenue",
        "net sales",
        "turnover",
        "revenue"
    ],
    "Operating Expenses": [
        "total operating expenses",
        "operating expenses",
        "total expenses",
        "total expenditure"
    ],
    "Profit Before Tax": [
        "profit before tax",
        "profit before taxation",
        "earnings before tax",
        "pbt"
    ],
    "Net Profit": [
        "profit after tax",
        "profit for the year",
        "profit for the period",
        "net profit",
        "net income"
    ],
    "Total Assets": [
        "total assets",
        "assets total"
    ],
    "Total Liabilities": [
        "total liabilities",
        "total liability",
        "liabilities total"
    ],
    "Cash and Cash Equivalents": [
        "cash and cash equivalents",
        "cash equivalents"
    ],
    "Total Equity": [
        "total equity",
        "shareholders' equity",
        "shareholders equity",
        "total shareholders funds"
    ],
    "Operating Cash Flow": [
        "cash flow from operating activities",
        "net cash generated from operating activities",
        "net cash from operating activities",
        "operating cash flow"
    ],
    "EBITDA": [
        "earnings before interest, tax, depreciation and amortization",
        "ebitda"
    ],
    "Earnings Per Share": [
        "basic earnings per share",
        "diluted earnings per share",
        "earnings per share",
        "eps"
    ]
}


NUMBER = (
    r"\(?-?\d{1,3}(?:,\d{2,3})*(?:\.\d+)?\)?"
    r"|\(?-?\d+(?:\.\d+)?\)?"
)


def normalize_text(text):
    """Normalize extracted PDF text."""

    text = str(text or "")
    text = text.replace("\u2013", "-")
    text = text.replace("\u2014", "-")
    text = text.replace("\u00a0", " ")
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def clean_number(value):
    """Convert financial number into float."""

    value = value.strip().replace(",", "")

    if value.startswith("(") and value.endswith(")"):
        value = "-" + value[1:-1]

    try:
        return float(value)
    except ValueError:
        return None


def get_currency(text):
    """Detect currency from text."""

    patterns = [
        (r"\bINR\b|₹|\bRs\.?", "INR"),
        (r"\bUSD\b|\$", "USD"),
        (r"\bEUR\b|€", "EUR"),
        (r"\bGBP\b|£", "GBP")
    ]

    for pattern, currency in patterns:
        if re.search(pattern, text, re.IGNORECASE):
            return currency

    return "Not specified"


def get_unit(text):
    """Detect financial unit from text."""

    patterns = [
        (r"\bcrores?\b|\bcr\.?\b", "Crore"),
        (r"\blakhs?\b", "Lakh"),
        (r"\bmillions?\b|\bmn\b", "Million"),
        (r"\bbillions?\b|\bbn\b", "Billion"),
        (r"\bthousands?\b", "Thousand")
    ]

    for pattern, unit in patterns:
        if re.search(pattern, text, re.IGNORECASE):
            return unit

    return "Not specified"


def get_financial_years(text):
    """Detect two financial years from page text."""

    years = re.findall(
        r"\b(?:FY\s*)?(20\d{2})\s*[-/]\s*(\d{2,4})\b",
        text,
        re.IGNORECASE
    )

    detected_years = []

    for start, end in years:

        if len(end) == 2:
            year = f"{start}-{end}"
        else:
            year = f"{start}-{end}"

        if year not in detected_years:
            detected_years.append(year)

    if len(detected_years) >= 2:
        return detected_years[0], detected_years[1]

    return "Current Year", "Previous Year"


def get_metric_patterns():
    """Return metric aliases, longest first."""

    patterns = []

    for metric, aliases in FINANCIAL_METRICS.items():
        for alias in aliases:
            patterns.append((metric, alias))

    patterns.sort(
        key=lambda item: len(item[1]),
        reverse=True
    )

    return patterns


def extract_table_values(text, page_number):
    """Extract financial table rows and inherit page-level metadata."""

    text = normalize_text(text)

    results = []

    # Read common currency and unit from the entire page.
    page_currency = get_currency(text)
    page_unit = get_unit(text)

    current_year, previous_year = get_financial_years(text)

    for metric, alias in get_metric_patterns():

        pattern = re.compile(
            r"(?<![a-z])"
            + re.escape(alias)
            + r"(?![a-z])"
            + r"\s*[:\-]?\s*"
            + r"(?P<current>" + NUMBER + r")"
            + r"\s+"
            + r"(?P<previous>" + NUMBER + r")",
            re.IGNORECASE
        )

        for match in pattern.finditer(text):

            current_value = clean_number(
                match.group("current")
            )

            previous_value = clean_number(
                match.group("previous")
            )

            if current_value is None or previous_value is None:
                continue

            # Ignore year-like numbers.
            if (
                1900 <= current_value <= 2100
                or 1900 <= previous_value <= 2100
            ):
                continue

            start = max(0, match.start() - 100)
            end = min(len(text), match.end() + 100)

            context = text[start:end]

            # Prefer local metadata, otherwise inherit page metadata.
            local_currency = get_currency(context)
            local_unit = get_unit(context)

            currency = (
                local_currency
                if local_currency != "Not specified"
                else page_currency
            )

            unit = (
                local_unit
                if local_unit != "Not specified"
                else page_unit
            )

            results.append({
                "metric": metric,
                "current_year": current_year,
                "current_year_value": current_value,
                "previous_year": previous_year,
                "previous_year_value": previous_value,
                "currency": currency,
                "unit": unit,
                "matched_keyword": alias,
                "page_number": page_number,
                "context": context.strip(),
                "extraction_method": "financial_table"
            })

    return results


def extract_financial_data(filename):
    """Extract structured financial data from PDF chunks."""

    safe_filename = os.path.basename(filename)

    if not safe_filename.lower().endswith(".pdf"):
        raise ValueError("Invalid PDF filename.")

    base_name = os.path.splitext(safe_filename)[0]

    chunks_path = os.path.join(
        CHUNKS_FOLDER,
        f"{base_name}_chunks.json"
    )

    if not os.path.exists(chunks_path):
        raise FileNotFoundError(
            "Chunks file not found. Generate text chunks first."
        )

    with open(chunks_path, "r", encoding="utf-8") as file:
        chunk_data = json.load(file)

    chunks = chunk_data.get("chunks", [])

    if not chunks:
        raise ValueError(
            "No chunks available for financial extraction."
        )

    # Combine text page-wise and avoid repeated chunks.
    page_texts = {}

    for chunk in chunks:

        chunk_text = normalize_text(
            chunk.get("text", "")
        )

        metadata = chunk.get("metadata", {})
        page_number = metadata.get("page_number", "Unknown")

        if not chunk_text:
            continue

        page_texts.setdefault(page_number, [])

        if chunk_text not in page_texts[page_number]:
            page_texts[page_number].append(chunk_text)

    extracted_data = {
        metric: [] for metric in FINANCIAL_METRICS
    }

    seen_records = set()

    for page_number, texts in page_texts.items():

        page_text = " ".join(texts)

        matches = extract_table_values(
            page_text,
            page_number
        )

        for match in matches:

            record_key = (
                match["metric"],
                match["current_year_value"],
                match["previous_year_value"],
                str(page_number)
            )

            if record_key in seen_records:
                continue

            seen_records.add(record_key)

            extracted_data[match["metric"]].append(match)

    detected_metrics = sum(
        1 for records in extracted_data.values()
        if records
    )

    total_values_detected = sum(
        len(records) * 2
        for records in extracted_data.values()
    )

    result = {
        "filename": safe_filename,
        "total_chunks_scanned": len(chunks),
        "total_metrics": len(FINANCIAL_METRICS),
        "total_metrics_detected": detected_metrics,
        "total_matches": total_values_detected,
        "financial_data": extracted_data
    }

    os.makedirs(FINANCIAL_DATA_FOLDER, exist_ok=True)

    # Save JSON.
    json_path = os.path.join(
        FINANCIAL_DATA_FOLDER,
        f"{base_name}_financial_data.json"
    )

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(
            result,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Save CSV.
    csv_path = os.path.join(
        FINANCIAL_DATA_FOLDER,
        f"{base_name}_financial_data.csv"
    )

    with open(
        csv_path,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "Financial Metric",
            "Current Financial Year",
            "Current Year Value",
            "Previous Financial Year",
            "Previous Year Value",
            "Currency",
            "Unit",
            "Page Number",
            "Matched Keyword",
            "Source Context"
        ])

        for metric, records in extracted_data.items():

            for record in records:

                writer.writerow([
                    metric,
                    record["current_year"],
                    record["current_year_value"],
                    record["previous_year"],
                    record["previous_year_value"],
                    record["currency"],
                    record["unit"],
                    record["page_number"],
                    record["matched_keyword"],
                    record["context"]
                ])

    result["json_file"] = json_path
    result["csv_file"] = csv_path

    return result
