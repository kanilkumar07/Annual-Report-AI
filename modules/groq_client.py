
import os

from dotenv import load_dotenv
from groq import Groq

# Load environment variables from project root
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

API_KEY = os.getenv("GROQ_API_KEY")
MODEL_NAME = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)


def get_groq_client():

    if not API_KEY:
        raise ValueError(
            "GROQ_API_KEY missing. Check your .env file."
        )

    return Groq(api_key=API_KEY)


def generate_response(prompt):

    client = get_groq_client()

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
        max_completion_tokens=1024
    )

    return response.choices[0].message.content
