
import os
import sys

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.insert(0, PROJECT_ROOT)

from modules.embedding_generator import generate_embeddings

filename = "NexaTech_Solutions_Annual_Report_2024_25.pdf"

try:
    result = generate_embeddings(filename)

    print("\nEmbedding Generation Completed!")
    print("--------------------------------")
    print("Filename:", result["filename"])
    print("Total Chunks:", result["total_chunks"])
    print("Embedding Dimension:", result["embedding_dimension"])
    print("Embedding File:", result["embedding_file"])
    print("Metadata File:", result["metadata_file"])

except (OSError, ValueError, RuntimeError, KeyError) as error:
    print("\nEmbedding Generation Failed!")
    print("Error:", error)
