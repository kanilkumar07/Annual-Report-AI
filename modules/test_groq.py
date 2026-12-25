
import os
import sys

from groq import APIError

# Add project root to Python path
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)
sys.path.insert(0, PROJECT_ROOT)

from modules.groq_client import generate_response


def test_groq():
    print("Testing Groq API Connection...")
    print("-" * 40)

    prompt = """
    Explain what an annual report is
    in simple English in 3 points.
    """

    try:
        response = generate_response(prompt)

        print("\nGROQ API RESPONSE")
        print("-" * 40)
        print(response)

        print("\nGroq API connection successful!")

    except (APIError, ValueError, OSError, RuntimeError) as error:
        print("\nGroq API test failed!")
        print("Error:", error)


if __name__ == "__main__":
    test_groq()
