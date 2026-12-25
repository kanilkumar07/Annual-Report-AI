
import os
import sys

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.insert(0, PROJECT_ROOT)

from modules.semantic_search import semantic_search

filename = "NexaTech_Solutions_Annual_Report_2024_25.pdf"

question = "What was the company's revenue in 2024-25?"

try:
    results = semantic_search(
        filename=filename,
        question=question,
        top_k=3
    )

    print("\nSEMANTIC SEARCH RESULTS")
    print("=" * 50)

    print("Question:", question)

    for number, result in enumerate(results, start=1):

        print(f"\nResult {number}")
        print("-" * 50)

        print("Chunk Index:", result["chunk_index"])
        print("Similarity Score:", result["similarity_score"])
        print("Text:", result["text"])
        print("Metadata:", result["metadata"])

except (OSError, ValueError, RuntimeError, KeyError) as error:
    print("\nSemantic Search Failed!")
    print("Error:", error)
