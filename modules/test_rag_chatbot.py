
import os
import sys

from groq import APIError

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)
sys.path.insert(0, PROJECT_ROOT)

from modules.rag_chatbot import ask_question

FILENAME = "NexaTech_Solutions_Annual_Report_2024_25.pdf"


def test_chatbot():
    print("=" * 55)
    print("ANNUAL REPORT AI - RAG CHATBOT TEST")
    print("=" * 55)

    questions = [
        "What was the company's revenue in 2024-25?",
        "What was the net profit in 2024-25?",
        "How many employees does the company have?"
    ]

    for question in questions:
        print("\nQUESTION:")
        print(question)

        try:
            result = ask_question(
                filename=FILENAME,
                question=question,
                top_k=3
            )

            print("\nAI ANSWER:")
            print(result["answer"])

            print("\nSOURCES:")
            for source in result["sources"]:
                print(
                    f"Page: {source['page_number']} | "
                    f"Chunk: {source['chunk_index']} | "
                    f"Score: {source['similarity_score']}"
                )

        except (
            OSError,
            ValueError,
            RuntimeError,
            KeyError,
            APIError
        ) as error:
            print("\nTEST FAILED:")
            print(error)

        print("\n" + "-" * 55)


if __name__ == "__main__":
    test_chatbot()
