
from modules.groq_client import generate_response
from modules.semantic_search import semantic_search


def ask_question(filename, question, top_k=3):
    """
    Retrieves relevant PDF chunks and generates
    an answer using Groq.
    """

    if not filename or not question.strip():
        raise ValueError("Filename and question are required.")

    # Step 1: Retrieve relevant chunks from FAISS
    search_results = semantic_search(
        filename=filename,
        question=question,
        top_k=top_k
    )

    if not search_results:
        return {
            "answer": "No relevant information found in the PDF.",
            "sources": []
        }

    # Step 2: Prepare context from retrieved chunks
    context_parts = []
    sources = []

    for result in search_results:
        metadata = result.get("metadata", {})
        page_number = metadata.get("page_number", "Unknown")

        context_parts.append(
            f"""
            Source Page: {page_number}
            Content:
            {result.get("text", "")}
            """
        )

        sources.append({
            "page_number": page_number,
            "chunk_index": result.get("chunk_index"),
            "similarity_score": result.get("similarity_score")
        })

    context = "\n\n".join(context_parts)

    # Step 3: Build RAG prompt
    prompt = f"""
You are an AI assistant that answers questions
about company annual reports.

STRICT RULES:
1. Answer only using the provided PDF context.
2. Do not invent financial figures or facts.
3. If the answer is not available in the context,
   clearly say that the information was not found.
4. Explain financial information in simple English.
5. Mention the relevant PDF page number in your answer.
6. Keep the answer clear and well structured.

PDF CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""

    # Step 4: Generate answer using Groq
    answer = generate_response(prompt)

    return {
        "answer": answer,
        "sources": sources
    }
