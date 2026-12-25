
import os
import sys

# Add project root to Python path
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.insert(0, PROJECT_ROOT)

from modules.faiss_store import create_faiss_index

filename = "NexaTech_Solutions_Annual_Report_2024_25.pdf"

try:
    result = create_faiss_index(filename)

    print("\nFAISS Index Creation Successful!")
    print("--------------------------------")
    print("Filename:", result["filename"])
    print("Total Vectors:", result["total_vectors"])
    print("Embedding Dimension:", result["embedding_dimension"])
    print("Index Type:", result["index_type"])
    print("Similarity Metric:", result["similarity_metric"])
    print("Index File:", result["index_file"])

except (OSError, ValueError, RuntimeError, KeyError) as error:
    print("\nFAISS Index Creation Failed!")
    print("Error:", error)
