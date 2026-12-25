
import requests

URL = "http://127.0.0.1:5000/ask"

payload = {
    "filename": "NexaTech_Solutions_Annual_Report_2024_25.pdf",
    "question": "What was the company's revenue in 2024-25?"
}

print("Testing Flask Chatbot API...")
print("-" * 45)

try:
    response = requests.post(
        URL,
        json=payload,
        timeout=120
    )

    print("Status Code:", response.status_code)

    result = response.json()

    if result.get("success"):
        print("\nAI ANSWER:")
        print(result["answer"])

        print("\nSOURCES:")
        for source in result["sources"]:
            print(
                f"Page: {source['page_number']} | "
                f"Chunk: {source['chunk_index']}"
            )

        print("\nAPI TEST SUCCESSFUL!")

    else:
        print("\nAPI ERROR:")
        print(result.get("error"))

except requests.exceptions.RequestException as error:
    print("\nConnection Error:", error)
