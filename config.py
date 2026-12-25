import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_FOLDER = os.path.join(BASE_DIR, "data")
UPLOAD_FOLDER = os.path.join(DATA_FOLDER, "uploads")
PROCESSED_FOLDER = os.path.join(DATA_FOLDER, "processed")

EXTRACTED_TEXT_FOLDER = os.path.join(PROCESSED_FOLDER, "extracted_text")
EXTRACTED_JSON_FOLDER = os.path.join(PROCESSED_FOLDER, "extracted_json")

CLEANED_TEXT_FOLDER = os.path.join(PROCESSED_FOLDER, "cleaned_text")
CLEANED_JSON_FOLDER = os.path.join(PROCESSED_FOLDER, "cleaned_json")

CHUNKS_FOLDER = os.path.join(PROCESSED_FOLDER, "chunks")
SUMMARIES_FOLDER = os.path.join(PROCESSED_FOLDER, "summaries")
FINANCIAL_DATA_FOLDER = os.path.join(PROCESSED_FOLDER, "financial_data")

ALLOWED_EXTENSIONS = {"pdf"}
MAX_CONTENT_LENGTH = 50 * 1024 * 1024

SECRET_KEY = "annual-report-ai-development-key"

REQUIRED_FOLDERS = [
    UPLOAD_FOLDER,
    PROCESSED_FOLDER,
    EXTRACTED_TEXT_FOLDER,
    EXTRACTED_JSON_FOLDER,
    CLEANED_TEXT_FOLDER,
    CLEANED_JSON_FOLDER,
    CHUNKS_FOLDER,
    SUMMARIES_FOLDER,
    FINANCIAL_DATA_FOLDER,
]

for folder in REQUIRED_FOLDERS:
    os.makedirs(folder, exist_ok=True)