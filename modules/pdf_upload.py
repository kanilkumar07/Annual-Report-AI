
import os

import fitz
from werkzeug.utils import secure_filename

from config import ALLOWED_EXTENSIONS, UPLOAD_FOLDER


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )


def validate_pdf(file_path):
    """
    Validate PDF using PyMuPDF.
    Checks that the file is a readable PDF.
    """

    try:
        with fitz.open(file_path) as pdf:
            if len(pdf) == 0:
                return False, "PDF contains no pages."

        return True, "Valid PDF file."

    except (OSError, RuntimeError, ValueError):
        return False, "Invalid or corrupted PDF file."


def upload_pdf(file):
    """
    Save and validate uploaded PDF.
    """

    if not file or not file.filename:
        return False, "Please select a PDF file.", None

    if not allowed_file(file.filename):
        return False, "Only PDF files are allowed.", None

    filename = secure_filename(file.filename)

    if not filename:
        return False, "Invalid filename.", None

    file_path = os.path.join(UPLOAD_FOLDER, filename)

    # Avoid overwriting an existing report.
    name, extension = os.path.splitext(filename)
    counter = 1

    while os.path.exists(file_path):
        filename = f"{name}_{counter}{extension}"
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        counter += 1

    try:
        file.save(file_path)

        is_valid, message = validate_pdf(file_path)

        if not is_valid:
            os.remove(file_path)
            return False, message, None

        return True, message, filename

    except (OSError, RuntimeError, ValueError) as error:
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except OSError:
                pass

        return False, f"Upload failed: {error!s}", None
