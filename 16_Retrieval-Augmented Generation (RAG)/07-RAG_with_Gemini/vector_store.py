
import json
import math
from pathlib import Path

# Store the vector database as a JSON file inside the project.
BASE_DIR = Path(__file__).resolve().parent
DB_FILE = BASE_DIR / "vector_store.json"


def load_records():
    """Load previously saved document chunks and embeddings."""
    if not DB_FILE.exists():
        return []

    with open(DB_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_records(records):
    """Persist document chunks and embeddings to disk."""
    with open(DB_FILE, "w", encoding="utf-8") as file:
        json.dump(records, file, ensure_ascii=False)


# Load existing records when this module is imported.
records = load_records()


def clear_collection():
    """Clear all previously indexed documents."""
    global records

    records = []
    save_records(records)


def add_documents(chunks, embeddings, metadatas, ids):
    """Save document chunks, embeddings, metadata and IDs."""

    global records

    if not (
        len(chunks) == len(embeddings)
        == len(metadatas) == len(ids)
    ):
        raise ValueError("Chunks, embeddings, metadata and IDs must have equal lengths.")

    existing_ids = {record["id"] for record in records}

    for chunk, embedding, metadata, document_id in zip(
        chunks, embeddings, metadatas, ids
    ):
        record = {
            "id": document_id,
            "text": chunk,
            "embedding": embedding,
            "metadata": metadata
        }

        # Update an existing record or add a new one.
        if document_id in existing_ids:
            records = [
                item for item in records
                if item["id"] != document_id
            ]
        else:
            existing_ids.add(document_id)

        records.append(record)

    save_records(records)

    print(f"Stored {len(chunks)} chunks in local vector storage.")


def cosine_similarity(vector_a, vector_b):
    """Calculate cosine similarity between two embedding vectors."""

    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    norm_a = math.sqrt(sum(a * a for a in vector_a))
    norm_b = math.sqrt(sum(b * b for b in vector_b))

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return dot_product / (norm_a * norm_b)


def search_documents(query_embedding, top_k=3):
    """Find the most similar document chunks."""

    if top_k <= 0:
        return []

    results = []

    for record in records:

        similarity = cosine_similarity(
            query_embedding,
            record["embedding"]
        )

        # Cosine distance = 1 - cosine similarity.
        distance = 1.0 - similarity

        results.append({
            "text": record["text"],
            "metadata": record["metadata"],
            "distance": distance,
            "similarity": similarity
        })

    # Highest similarity comes first.
    results.sort(
        key=lambda item: item["similarity"],
        reverse=True
    )

    return results[:top_k]
