# Annual Report AI Tool

An AI-powered web application that analyzes company annual reports (PDFs), extracts financial information, generates summaries, and answers questions using Retrieval-Augmented Generation (RAG).

## Features

- PDF Upload and Validation
- PDF Text Extraction
- Text Cleaning and Preprocessing
- Intelligent Text Chunking
- Automatic PDF Summarization
- Financial Data Extraction
- Text Embeddings Generation
- FAISS Vector Database
- Semantic Search
- AI-powered Question Answering using Groq API
- Interactive Flask Dashboard

## Technologies Used

**Programming Language:** Python

**Backend:** Flask

**Frontend:** HTML, CSS, JavaScript, Bootstrap

**PDF Processing:** PyMuPDF, pdfplumber

**Data Processing:** Pandas, NumPy

**AI and NLP:** Sentence Transformers, LangChain, Groq API

**Vector Database:** FAISS

**Testing:** Pytest, Ruff

## Project Structure

```text
Annual_Report_AI/
│
├── app.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
│
├── modules/
│   ├── embedding_generator.py
│   ├── faiss_store.py
│   ├── financial_extractor.py
│   ├── groq_client.py
│   ├── pdf_parser.py
│   ├── pdf_upload.py
│   ├── rag_chatbot.py
│   ├── semantic_search.py
│   ├── summarizer.py
│   ├── text_chunker.py
│   └── text_cleaner.py
│
├── templates/
├── static/
├── tests/
└── data/
```

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Annual_Report_AI
```

### 2. Create virtual environment

```bash
python -m venv venv
```

### 3. Activate virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root.

Add your Groq API credentials:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_working_model_id
```

Never upload your actual `.env` file or API key to GitHub.

### 6. Run the application

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000
```

## Testing

Run automated tests:

```bash
pytest -v
```

Run code quality checks:

```bash
ruff check .
```

## How It Works

1. Upload a company annual report in PDF format.
2. Extract and preprocess the PDF text.
3. Divide the extracted text into smaller chunks.
4. Generate embeddings using Sentence Transformers.
5. Store and search vectors using FAISS.
6. Retrieve relevant information using semantic search.
7. Generate answers using Groq API and RAG.
8. Display answers and source references through the dashboard.

## Important Notes

- A valid Groq API key is required for AI-powered responses.
- The embedding model may download automatically during first use.
- FAISS indexes and processed PDF files are generated locally.
- OCR functionality requires a separate Tesseract OCR installation if scanned PDFs are processed.
- Groq API usage is subject to its applicable rate limits.

## License

This project is available for educational and learning purposes. Add a suitable open-source license before distributing it.