
import io
import json
import os

import fitz
import pytesseract
from PIL import Image, UnidentifiedImageError
from pytesseract import TesseractError

from config import EXTRACTED_JSON_FOLDER, EXTRACTED_TEXT_FOLDER, UPLOAD_FOLDER

# Windows Tesseract installation path
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

if os.path.exists(TESSERACT_PATH):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH


def extract_with_ocr(page):
    """
    Convert PDF page into image and extract text using OCR.
    """

    pix = page.get_pixmap(
        matrix=fitz.Matrix(300 / 72, 300 / 72),
        alpha=False
    )

    image_bytes = pix.tobytes("png")

    image = Image.open(io.BytesIO(image_bytes))

    extracted_text = pytesseract.image_to_string(
        image,
        lang="eng"
    )

    return extracted_text.strip()


def extract_pdf_text(filename):
    """
    Extract text from normal and scanned PDF files.
    Uses OCR when selectable text is unavailable.
    """

    if not filename or os.path.basename(filename) != filename:
        raise ValueError("Invalid filename.")

    if not filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are supported.")

    pdf_path = os.path.join(UPLOAD_FOLDER, filename)

    if not os.path.isfile(pdf_path):
        raise FileNotFoundError("PDF file not found.")

    base_name = os.path.splitext(filename)[0]

    extracted_pages = []
    total_characters = 0
    ocr_pages = 0

    try:
        with fitz.open(pdf_path) as pdf:

            if pdf.page_count == 0:
                raise ValueError("PDF contains no pages.")

            for page_index, page in enumerate(pdf):

                page_number = page_index + 1

                text = page.get_text("text").strip()

                extraction_method = "normal"

                if not text:
                    try:
                        text = extract_with_ocr(page)
                        extraction_method = "ocr"
                        ocr_pages += 1

                    except pytesseract.TesseractNotFoundError as error:
                        raise RuntimeError(
                            "Tesseract OCR is not installed or its "
                            "installation path is incorrect. "
                            "Install Tesseract and check its path."
                        ) from error

                    except (TesseractError, OSError, ValueError,
                            UnidentifiedImageError) as error:
                        raise RuntimeError(
                            f"OCR failed on page {page_number}: {error}"
                        ) from error

                if not text:
                    text = "[No readable text found on this page]"

                extracted_pages.append({
                    "page_number": page_number,
                    "text": text,
                    "extraction_method": extraction_method
                })

                total_characters += len(text)

    except (fitz.FileDataError, fitz.EmptyFileError, OSError) as error:
        raise RuntimeError(
            f"Could not read PDF: {error}"
        ) from error

    # Combine all pages
    combined_text = []

    for page in extracted_pages:
        combined_text.append(
            f"PAGE {page['page_number']}\n\n{page['text']}"
        )

    final_text = "\n\n".join(combined_text)

    output_txt = os.path.join(
        EXTRACTED_TEXT_FOLDER,
        f"{base_name}_extracted.txt"
    )

    output_json = os.path.join(
        EXTRACTED_JSON_FOLDER,
        f"{base_name}_extracted.json"
    )

    # Save TXT
    with open(output_txt, "w", encoding="utf-8") as file:
        file.write(final_text)

    # Save JSON
    extracted_data = {
        "filename": filename,
        "total_pages": len(extracted_pages),
        "total_characters": total_characters,
        "ocr_pages": ocr_pages,
        "pages": extracted_pages
    }

    with open(output_json, "w", encoding="utf-8") as file:
        json.dump(
            extracted_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    return {
        "filename": filename,
        "total_pages": len(extracted_pages),
        "total_characters": total_characters,
        "characters": total_characters,
        "ocr_pages": ocr_pages,
        "text_file": os.path.basename(output_txt),
        "json_file": os.path.basename(output_json),
        "pages": extracted_pages
    }
