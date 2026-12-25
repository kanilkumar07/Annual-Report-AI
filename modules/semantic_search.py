
import json
import os

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from config import CHUNKS_FOLDER

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def semantic_search(filename, question, top_k=3):

    safe_filename = os.path.basename(filename)

    if not safe_filename.lower().endswith(".pdf"):
        raise ValueError("Invalid PDF filename.")

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    base_name = os.path.splitext(safe_filename)[0]

    processed_folder = os.path.dirname(CHUNKS_FOLDER)

    faiss_folder = os.path.join(
        processed_folder,
        "faiss"
    )

    embeddings_folder = os.path.join(
        processed_folder,
        "embeddings"
    )

    index_path = os.path.join(
        faiss_folder,
        f"{base_name}_faiss.index"
    )

    metadata_path = os.path.join(
        embeddings_folder,
        f"{base_name}_embedding_metadata.json"
    )

    if not os.path.exists(index_path):
        raise FileNotFoundError("FAISS index not found.")

    if not os.path.exists(metadata_path):
        raise FileNotFoundError("Embedding metadata not found.")

    # Load FAISS index
    index = faiss.read_index(index_path)

    # Load chunk metadata
    with open(metadata_path, "r", encoding="utf-8") as file:
        metadata = json.load(file)

    items = metadata.get("items", [])

    if index.ntotal != len(items):
        raise ValueError("FAISS index and metadata do not match.")

    # Load embedding model
    model = SentenceTransformer(MODEL_NAME)

    # Convert question into embedding
    question_embedding = model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    question_embedding = np.asarray(
        question_embedding,
        dtype=np.float32
    )

    # Search relevant chunks
    search_count = min(top_k, index.ntotal)

    scores, indices = index.search(
        question_embedding,
        search_count
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):

        if idx < 0:
            continue

        item = items[int(idx)]

        results.append({
            "chunk_index": int(idx),
            "similarity_score": round(float(score), 4),
            "text": item.get("text", ""),
            "metadata": item.get("metadata", {})
        })

    return results
