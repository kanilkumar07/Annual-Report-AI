
import json
import os

import faiss
import numpy as np

from config import CHUNKS_FOLDER


def create_faiss_index(filename):
    """Create and save a FAISS index from generated embeddings."""

    safe_filename = os.path.basename(filename)

    if not safe_filename.lower().endswith(".pdf"):
        raise ValueError("Invalid PDF filename.")

    base_name = os.path.splitext(safe_filename)[0]

    # Embedding files location
    embeddings_folder = os.path.join(
        os.path.dirname(CHUNKS_FOLDER),
        "embeddings"
    )

    embedding_path = os.path.join(
        embeddings_folder,
        f"{base_name}_embeddings.npy"
    )

    metadata_path = os.path.join(
        embeddings_folder,
        f"{base_name}_embedding_metadata.json"
    )

    if not os.path.exists(embedding_path):
        raise FileNotFoundError(
            "Embeddings not found. Generate embeddings first."
        )

    if not os.path.exists(metadata_path):
        raise FileNotFoundError(
            "Embedding metadata not found."
        )

    # Load embeddings
    embeddings = np.load(embedding_path)
    embeddings = np.asarray(embeddings, dtype=np.float32)

    # Load metadata
    with open(metadata_path, "r", encoding="utf-8") as file:
        metadata = json.load(file)

    items = metadata.get("items", [])

    if embeddings.ndim != 2 or embeddings.shape[0] == 0:
        raise ValueError("Invalid or empty embeddings.")

    if embeddings.shape[0] != len(items):
        raise ValueError(
            "Embedding count and metadata count do not match."
        )

    # Create FAISS index
    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    # Add vectors
    index.add(embeddings)

    # Save FAISS index
    faiss_folder = os.path.join(
        os.path.dirname(CHUNKS_FOLDER),
        "faiss"
    )

    os.makedirs(faiss_folder, exist_ok=True)

    index_path = os.path.join(
        faiss_folder,
        f"{base_name}_faiss.index"
    )

    faiss.write_index(index, index_path)

    # Save index information
    index_info = {
        "filename": safe_filename,
        "total_vectors": int(index.ntotal),
        "embedding_dimension": int(dimension),
        "index_type": "IndexFlatIP",
        "similarity_metric": "Cosine Similarity",
        "index_file": index_path
    }

    info_path = os.path.join(
        faiss_folder,
        f"{base_name}_faiss_info.json"
    )

    with open(info_path, "w", encoding="utf-8") as file:
        json.dump(
            index_info,
            file,
            indent=4,
            ensure_ascii=False
        )

    return index_info
