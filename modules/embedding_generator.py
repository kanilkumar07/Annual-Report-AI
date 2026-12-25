
import json
import os

import numpy as np
from sentence_transformers import SentenceTransformer

from config import CHUNKS_FOLDER

# Lightweight multilingual embedding model.
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def generate_embeddings(filename):
    """Generate embeddings for all text chunks of a PDF."""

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
            "Chunks file not found. Generate PDF chunks first."
        )

    with open(chunks_path, "r", encoding="utf-8") as file:
        chunk_data = json.load(file)

    chunks = chunk_data.get("chunks", [])

    if not chunks:
        raise ValueError("No text chunks available.")

    texts = [
        str(chunk.get("text", "")).strip()
        for chunk in chunks
    ]

    valid_items = [
        (text, chunk)
        for text, chunk in zip(texts, chunks)
        if text
    ]

    if not valid_items:
        raise ValueError("No valid text found for embeddings.")

    texts = [item[0] for item in valid_items]
    valid_chunks = [item[1] for item in valid_items]

    print("Loading embedding model...")

    model = SentenceTransformer(MODEL_NAME)

    print("Generating embeddings...")

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    embeddings = np.asarray(
        embeddings,
        dtype=np.float32
    )

    output_folder = os.path.join(
        os.path.dirname(CHUNKS_FOLDER),
        "embeddings"
    )

    os.makedirs(output_folder, exist_ok=True)

    embedding_path = os.path.join(
        output_folder,
        f"{base_name}_embeddings.npy"
    )

    metadata_path = os.path.join(
        output_folder,
        f"{base_name}_embedding_metadata.json"
    )

    np.save(embedding_path, embeddings)

    metadata = {
        "filename": safe_filename,
        "model_name": MODEL_NAME,
        "total_chunks": len(valid_chunks),
        "embedding_dimension": int(embeddings.shape[1]),
        "items": []
    }

    for index, chunk in enumerate(valid_chunks):

        metadata["items"].append({
            "chunk_index": index,
            "text": texts[index],
            "metadata": chunk.get("metadata", {})
        })

    with open(metadata_path, "w", encoding="utf-8") as file:
        json.dump(
            metadata,
            file,
            indent=4,
            ensure_ascii=False
        )

    return {
        "filename": safe_filename,
        "total_chunks": len(valid_chunks),
        "embedding_dimension": int(embeddings.shape[1]),
        "embedding_file": embedding_path,
        "metadata_file": metadata_path
    }
