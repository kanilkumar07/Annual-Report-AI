
import json
import os

from config import CHUNKS_FOLDER, CLEANED_JSON_FOLDER

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150


def split_text_into_chunks(text):
    """
    Divide text into chunks with overlapping characters.
    """

    text = text.strip()

    if not text:
        return []

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:

        end = min(start + CHUNK_SIZE, text_length)

        # Try to end at a word boundary
        if end < text_length:
            boundary = text.rfind(" ", start, end)

            if boundary > start:
                end = boundary

        chunk_text = text[start:end].strip()

        if chunk_text:
            chunks.append(chunk_text)

        if end >= text_length:
            break

        # Move forward while keeping overlap
        next_start = max(end - CHUNK_OVERLAP, start + 1)

        start = next_start

    return chunks


def create_chunks(filename):
    """
    Read cleaned PDF JSON, create chunks,
    and save chunks with metadata.
    """

    if not filename or os.path.basename(filename) != filename:
        raise ValueError("Invalid filename.")

    if not filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are supported.")

    base_name = os.path.splitext(filename)[0]

    input_json = os.path.join(
        CLEANED_JSON_FOLDER,
        f"{base_name}_cleaned.json"
    )

    if not os.path.isfile(input_json):
        raise FileNotFoundError(
            "Cleaned JSON not found. Please clean the PDF first."
        )

    with open(input_json, "r", encoding="utf-8") as file:
        cleaned_data = json.load(file)

    pages = cleaned_data.get("pages", [])

    if not pages:
        raise ValueError("No cleaned pages found.")

    all_chunks = []
    chunk_counter = 1

    for page in pages:

        page_number = page.get("page_number")
        page_text = page.get("text", "")
        extraction_method = page.get(
            "extraction_method",
            "unknown"
        )

        page_chunks = split_text_into_chunks(page_text)

        for chunk_text in page_chunks:

            chunk_id = f"{base_name}_chunk_{chunk_counter:04d}"

            chunk_data = {
                "chunk_id": chunk_id,
                "chunk_number": chunk_counter,
                "text": chunk_text,
                "metadata": {
                    "filename": filename,
                    "page_number": page_number,
                    "extraction_method": extraction_method,
                    "chunk_size": len(chunk_text),
                    "chunk_overlap": CHUNK_OVERLAP
                }
            }

            all_chunks.append(chunk_data)
            chunk_counter += 1

    output_json = os.path.join(
        CHUNKS_FOLDER,
        f"{base_name}_chunks.json"
    )

    output_data = {
        "filename": filename,
        "total_pages": len(pages),
        "total_chunks": len(all_chunks),
        "chunk_size": CHUNK_SIZE,
        "chunk_overlap": CHUNK_OVERLAP,
        "chunks": all_chunks
    }

    with open(output_json, "w", encoding="utf-8") as file:
        json.dump(
            output_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    return {
        "filename": filename,
        "total_pages": len(pages),
        "total_chunks": len(all_chunks),
        "chunk_size": CHUNK_SIZE,
        "chunk_overlap": CHUNK_OVERLAP,
        "chunks_file": os.path.basename(output_json),
        "chunks": all_chunks
    }
