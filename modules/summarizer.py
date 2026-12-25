import json
import os
import re
from collections import Counter

from config import CHUNKS_FOLDER, SUMMARIES_FOLDER

STOP_WORDS = {
    "the", "is", "are", "was", "were", "a", "an", "and", "or",
    "of", "to", "in", "for", "on", "with", "by", "as", "at",
    "from", "that", "this", "these", "those", "it", "its",
    "be", "been", "being", "has", "have", "had", "not", "but",
    "we", "our", "their", "they", "them", "which", "who", "will",
    "would", "can", "could", "may", "might", "shall", "should",
    "than", "then", "also", "such", "other", "more", "most",
    "into", "over", "under", "about", "during", "through",
    "company", "annual", "report"
}


def split_into_sentences(text):
    """Split text into meaningful sentences."""

    text = re.sub(r"\s+", " ", text).strip()

    if not text:
        return []

    sentences = re.split(r"(?<=[.!?])\s+", text)

    return [
        sentence.strip()
        for sentence in sentences
        if len(sentence.strip()) >= 30
    ]


def tokenize(text):
    """Convert sentence into lowercase words."""

    words = re.findall(r"\b[a-zA-Z][a-zA-Z0-9'-]*\b", text.lower())

    return [
        word for word in words
        if word not in STOP_WORDS and len(word) > 2
    ]


def create_summary(filename):
    """Generate an extractive summary from PDF chunks."""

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
            "Chunks file not found. Generate text chunks first."
        )

    with open(chunks_path, "r", encoding="utf-8") as file:
        chunk_data = json.load(file)

    chunks = chunk_data.get("chunks", [])

    if not chunks:
        raise ValueError("No text chunks available for summarization.")

    all_sentences = []
    seen_sentences = set()

    # Collect sentences and remove duplicates caused by chunk overlap
    for chunk in chunks:

        chunk_text = chunk.get("text", "")
        metadata = chunk.get("metadata", {})

        sentences = split_into_sentences(chunk_text)

        for sentence in sentences:

            normalized = re.sub(
                r"\W+",
                " ",
                sentence.lower()
            ).strip()

            if normalized and normalized not in seen_sentences:

                seen_sentences.add(normalized)

                all_sentences.append({
                    "text": sentence,
                    "page_number": metadata.get("page_number"),
                    "extraction_method": metadata.get(
                        "extraction_method", "normal"
                    )
                })

    if not all_sentences:
        raise ValueError(
            "Not enough readable sentences found in the PDF."
        )

    # Calculate word frequency
    word_frequency = Counter()

    for item in all_sentences:
        words = tokenize(item["text"])
        word_frequency.update(words)

    if not word_frequency:
        raise ValueError(
            "Unable to identify meaningful words for summarization."
        )

    max_frequency = max(word_frequency.values())

    # Score each sentence
    scored_sentences = []

    for index, item in enumerate(all_sentences):

        words = tokenize(item["text"])

        if not words:
            continue

        score = sum(
            word_frequency[word] / max_frequency
            for word in words
        )

        # Avoid giving very long sentences an unfair advantage
        score = score / (len(words) ** 0.5)

        scored_sentences.append({
            "text": item["text"],
            "page_number": item["page_number"],
            "extraction_method": item["extraction_method"],
            "score": round(score, 4),
            "original_position": index
        })

    if not scored_sentences:
        raise ValueError("Summary could not be generated.")

    # Select a reasonable number of important sentences
    total_sentences = len(scored_sentences)

    summary_count = max(5, round(total_sentences * 0.08))
    summary_count = min(summary_count, 20, total_sentences)

    selected = sorted(
        scored_sentences,
        key=lambda item: item["score"],
        reverse=True
    )[:summary_count]

    # Restore original document order
    selected.sort(key=lambda item: item["original_position"])

    summary_text = "\n\n".join(
        item["text"] for item in selected
    )

    # Summary statistics
    original_text = " ".join(
        item["text"] for item in all_sentences
    )

    original_words = len(original_text.split())
    summary_words = len(summary_text.split())

    reduction_percentage = 0

    if original_words:
        reduction_percentage = round(
            (1 - summary_words / original_words) * 100,
            2
        )

    result = {
        "filename": safe_filename,
        "summary_type": "Extractive Summarization",
        "total_chunks": len(chunks),
        "total_sentences": total_sentences,
        "summary_sentences": len(selected),
        "original_words": original_words,
        "summary_words": summary_words,
        "reduction_percentage": reduction_percentage,
        "summary": summary_text,
        "key_sentences": [
            {
                "text": item["text"],
                "page_number": item["page_number"],
                "extraction_method": item["extraction_method"],
                "score": item["score"]
            }
            for item in selected
        ]
    }

    # Save JSON output
    json_path = os.path.join(
        SUMMARIES_FOLDER,
        f"{base_name}_summary.json"
    )

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(result, file, indent=4, ensure_ascii=False)

    # Save TXT output
    text_path = os.path.join(
        SUMMARIES_FOLDER,
        f"{base_name}_summary.txt"
    )

    with open(text_path, "w", encoding="utf-8") as file:
        file.write("ANNUAL REPORT SUMMARY\n")
        file.write("=" * 50 + "\n\n")
        file.write(summary_text)
        file.write("\n\n")
        file.write(f"Original Words: {original_words}\n")
        file.write(f"Summary Words: {summary_words}\n")
        file.write(
            f"Reduction: {reduction_percentage}%\n"
        )

    result["json_file"] = json_path
    result["text_file"] = text_path

    return result