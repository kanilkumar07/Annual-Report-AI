
import json
import os
import re
import unicodedata

from config import CLEANED_JSON_FOLDER, CLEANED_TEXT_FOLDER, EXTRACTED_JSON_FOLDER


def clean_page_text(text):
    if not isinstance(text, str):
        text = str(text or "")

    text = unicodedata.normalize("NFKC", text)

    text = "".join(
        char for char in text
        if char in "\n\t"
        or not unicodedata.category(char).startswith("C")
    )

    text = re.sub(
        r"(?<=\w)-\s*\n\s*(?=\w)",
        "",
        text
    )

    text = re.sub(r"[ \t]+", " ", text)

    lines = [line.strip() for line in text.splitlines()]

    cleaned_lines = []
    previous_blank = False

    for line in lines:
        if line:
            cleaned_lines.append(line)
            previous_blank = False
        elif not previous_blank:
            cleaned_lines.append("")
            previous_blank = True

    return "\n".join(cleaned_lines).strip()


def clean_extracted_pdf(filename):

    if not filename or os.path.basename(filename) != filename:
        raise ValueError("Invalid filename.")

    base_name = os.path.splitext(filename)[0]

    input_json = os.path.join(
        EXTRACTED_JSON_FOLDER,
        f"{base_name}_extracted.json"
    )

    if not os.path.isfile(input_json):
        raise FileNotFoundError(
            "Extracted JSON not found. Extract the PDF first."
        )

    with open(input_json, "r", encoding="utf-8") as file:
        extracted_data = json.load(file)

    pages = extracted_data.get("pages", [])

    if not pages:
        raise ValueError("No extracted page data found.")

    cleaned_pages = []
    total_characters = 0

    for page in pages:

        original_text = page.get("text", "")
        cleaned_text = clean_page_text(original_text)

        cleaned_pages.append({
            "page_number": page.get("page_number"),
            "text": cleaned_text,
            "original_characters": len(original_text),
            "cleaned_characters": len(cleaned_text),
            "extraction_method": page.get(
                "extraction_method",
                "unknown"
            )
        })

        total_characters += len(cleaned_text)

    combined_text = []

    for page in cleaned_pages:
        combined_text.append(
            f"PAGE {page['page_number']}\n\n{page['text']}"
        )

    final_text = "\n\n".join(combined_text)

    output_txt = os.path.join(
        CLEANED_TEXT_FOLDER,
        f"{base_name}_cleaned.txt"
    )

    output_json = os.path.join(
        CLEANED_JSON_FOLDER,
        f"{base_name}_cleaned.json"
    )

    with open(output_txt, "w", encoding="utf-8") as file:
        file.write(final_text)

    cleaned_data = {
        "filename": filename,
        "total_pages": len(cleaned_pages),
        "total_cleaned_characters": total_characters,
        "pages": cleaned_pages
    }

    with open(output_json, "w", encoding="utf-8") as file:
        json.dump(
            cleaned_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    return {
        "filename": filename,
        "total_pages": len(cleaned_pages),
        "total_cleaned_characters": total_characters,
        "cleaned_text_file": os.path.basename(output_txt),
        "cleaned_json_file": os.path.basename(output_json),
        "pages": cleaned_pages
    }
