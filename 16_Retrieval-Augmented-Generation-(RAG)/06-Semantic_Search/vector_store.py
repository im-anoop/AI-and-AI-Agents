
import chromadb


# PersistentClient saves the vector database on your computer.
# The database will remain available between program executions.
client = chromadb.PersistentClient(
    path="./chroma_db"
)


# Create a collection using cosine distance.
# Lower cosine distance means greater similarity.
collection = client.get_or_create_collection(
    name="semantic_search_documents",
    metadata={
        "hnsw:space": "cosine"
    }
)


def clear_existing_documents():
    """
    Remove existing records before re-indexing documents.

    This prevents old chunks from remaining in the database
    when the source documents have changed.
    """

    existing_records = collection.get(
        include=["metadatas"]
    )

    existing_ids = existing_records["ids"]

    if existing_ids:
        collection.delete(ids=existing_ids)


def add_documents(chunk_records, embeddings):
    """
    Store document chunks, metadata and their embeddings.
    """

    ids = [
        record["id"]
        for record in chunk_records
    ]

    documents = [
        record["text"]
        for record in chunk_records
    ]

    metadatas = [
        record["metadata"]
        for record in chunk_records
    ]

    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings
    )

    print(f"Documents stored in ChromaDB: {len(ids)}")


def search_documents(query_embedding, top_k=3):
    """
    Search ChromaDB using the user's query embedding.

    ChromaDB returns the nearest document chunks
    according to cosine distance.
    """

    total_documents = collection.count()

    if total_documents == 0:
        return []

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, total_documents),
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    retrieved_results = []

    # ChromaDB returns nested lists because it supports
    # multiple queries in one request.
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    for document, metadata, distance in zip(
        documents,
        metadatas,
        distances
    ):

        # For cosine distance:
        # similarity = 1 - distance
        similarity = 1 - distance

        retrieved_results.append({
            "text": document,
            "metadata": metadata,
            "distance": distance,
            "similarity": similarity
        })

    return retrieved_results
