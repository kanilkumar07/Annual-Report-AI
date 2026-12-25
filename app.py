
import os

import fitz
from flask import (
    Flask,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)
from groq import APIError
from werkzeug.exceptions import HTTPException
from werkzeug.utils import secure_filename

from config import ALLOWED_EXTENSIONS, MAX_CONTENT_LENGTH, SECRET_KEY, UPLOAD_FOLDER
from modules.financial_extractor import extract_financial_data
from modules.pdf_parser import extract_pdf_text
from modules.rag_chatbot import ask_question
from modules.summarizer import create_summary
from modules.text_chunker import create_chunks
from modules.text_cleaner import clean_extracted_pdf

app = Flask(__name__)

app.secret_key = SECRET_KEY
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def get_safe_pdf_path(filename):
    safe_filename = secure_filename(filename)

    if not safe_filename or safe_filename != filename:
        abort(404)

    if not safe_filename.lower().endswith(".pdf"):
        abort(404)

    file_path = os.path.join(UPLOAD_FOLDER, safe_filename)

    if not os.path.isfile(file_path):
        abort(404)

    return safe_filename, file_path


@app.route("/")
def index():
    uploaded_files = sorted([
        filename
        for filename in os.listdir(UPLOAD_FOLDER)
        if filename.lower().endswith(".pdf")
    ])

    return render_template(
        "index.html",
        files=uploaded_files,
        uploaded_files=uploaded_files
    )


@app.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        flash("Please select a PDF file.")
        return redirect(url_for("index"))

    file = request.files["file"]

    if file.filename == "":
        flash("No file selected.")
        return redirect(url_for("index"))

    if not allowed_file(file.filename):
        flash("Only PDF files are allowed.")
        return redirect(url_for("index"))

    filename = secure_filename(file.filename)

    if not filename:
        flash("Invalid filename.")
        return redirect(url_for("index"))

    file_path = os.path.join(UPLOAD_FOLDER, filename)

    try:
        pdf_bytes = file.read()

        if not pdf_bytes.startswith(b"%PDF"):
            flash("The uploaded file is not a valid PDF.")
            return redirect(url_for("index"))

        with fitz.open(stream=pdf_bytes, filetype="pdf") as pdf:
            if pdf.page_count == 0:
                flash("The PDF has no pages.")
                return redirect(url_for("index"))

        with open(file_path, "wb") as output_file:
            output_file.write(pdf_bytes)

        flash("PDF uploaded successfully.")

    except (OSError, ValueError, fitz.FileDataError) as error:
        flash(f"Upload failed: {error}")

    return redirect(url_for("index"))


@app.route("/extract/<filename>")
def extract_file(filename):
    safe_filename, _ = get_safe_pdf_path(filename)

    try:
        result = extract_pdf_text(safe_filename)

        return render_template(
            "extraction_result.html",
            result=result,
            cleaned=False,
            chunked=False
        )

    except (OSError, ValueError, RuntimeError) as error:
        return f"Text extraction failed: {error}", 400


@app.route("/clean/<filename>")
def clean_file(filename):
    safe_filename, _ = get_safe_pdf_path(filename)

    try:
        result = clean_extracted_pdf(safe_filename)

        return render_template(
            "extraction_result.html",
            result=result,
            cleaned=True,
            chunked=False
        )

    except (OSError, ValueError, RuntimeError) as error:
        return f"Text cleaning failed: {error}", 400


@app.route("/chunk/<filename>")
def chunk_file(filename):
    safe_filename, _ = get_safe_pdf_path(filename)

    try:
        result = create_chunks(safe_filename)

        return render_template(
            "extraction_result.html",
            result=result,
            cleaned=False,
            chunked=True
        )

    except (OSError, ValueError, RuntimeError) as error:
        return f"Text chunking failed: {error}", 400


@app.route("/summarize/<filename>")
def summarize_file(filename):
    safe_filename, _ = get_safe_pdf_path(filename)

    try:
        result = create_summary(safe_filename)

        return render_template(
            "summary_result.html",
            result=result
        )

    except (OSError, ValueError, RuntimeError) as error:
        return f"Summarization failed: {error}", 400


@app.route("/financial/<filename>")
def financial_file(filename):
    safe_filename, _ = get_safe_pdf_path(filename)

    try:
        result = extract_financial_data(safe_filename)

        return render_template(
            "financial_result.html",
            result=result
        )

    except (OSError, ValueError, RuntimeError) as error:
        return f"Financial data extraction failed: {error}", 400


# RAG CHATBOT API ROUTE

@app.route("/ask", methods=["POST"])
def chat():
    try:
        data = request.get_json(silent=True) or {}

        filename = data.get("filename", "").strip()
        question = data.get("question", "").strip()

        if not filename or not question:
            return jsonify({
                "success": False,
                "error": "PDF filename and question are required."
            }), 400

        safe_filename, _ = get_safe_pdf_path(filename)

        result = ask_question(
            filename=safe_filename,
            question=question,
            top_k=3
        )

        return jsonify({
            "success": True,
            "answer": result["answer"],
            "sources": result["sources"]
        })

    except HTTPException:
        raise

    except (OSError, ValueError, RuntimeError, APIError) as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


@app.errorhandler(413)
def file_too_large(error):
    return "File too large. Maximum allowed size is 50 MB.", 413


if __name__ == "__main__":
    app.run(debug=True)
