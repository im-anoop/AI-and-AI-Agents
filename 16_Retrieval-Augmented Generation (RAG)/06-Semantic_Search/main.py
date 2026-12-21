
from pathlib import Path

from document_loader import load_document
from text_cleaner import clean_text
from chunking import split_text_into_chunks

from embedding_service import (
    generate_embeddings,
    generate_query_embedding
)

from vector_store import (
    clear_existing_documents,
    add_documents,
    search_documents
)


# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

DOCUMENTS_DIR = BASE_DIR / "documents"

TOP_K = 3

# This is an initial demonstration threshold, not a
# universal relevance rule. Tune it using test questions.
MIN_SIMILARITY = 0.35


print("=" * 65)
print("          RAG SEMANTIC SEARCH SYSTEM")
print("=" * 65)


# ---------------------------------------------------------
# STEP 1: DOCUMENT PROCESSING
# ---------------------------------------------------------

print("\n[STEP 1] DOCUMENT PROCESSING")

supported_extensions = {".txt", ".pdf", ".docx"}

document_files = [
    file_path
    for file_path in DOCUMENTS_DIR.iterdir()
    if file_path.is_file()
    and file_path.suffix.lower() in supported_extensions
]

print(f"\nDocuments found: {len(document_files)}")

if not document_files:
    print("No supported documents found.")
    raise SystemExit


# Store all generated chunks with their metadata.
all_chunks = []


for file_path in document_files:

    print(f"\nProcessing: {file_path.name}")

    # Extract text and metadata from the document.
    document_records = load_document(file_path)

    document_chunk_count = 0

    for page_data in document_records:

        # Clean extracted document text.
        cleaned_text = clean_text(page_data["text"])

        if not cleaned_text:
            continue

        # Split document text into smaller chunks.
        chunks = split_text_into_chunks(cleaned_text)

        for chunk_index, chunk in enumerate(chunks):

            # Create a unique ID for every chunk.
            chunk_id = (
                f"{file_path.stem}_"
                f"{page_data['metadata'].get('page', 1)}_"
                f"{chunk_index}"
            )

            # Preserve source and page information.
            chunk_record = {
                "id": chunk_id,
                "text": chunk,
                "metadata": {
                    **page_data["metadata"],
                    "chunk_index": chunk_index
                }
            }

            all_chunks.append(chunk_record)

            document_chunk_count += 1

    print(f"Generated chunks: {document_chunk_count}")


if not all_chunks:
    print("\nNo readable document chunks were generated.")
    raise SystemExit


# ---------------------------------------------------------
# STEP 2: GENERATE DOCUMENT EMBEDDINGS
# ---------------------------------------------------------

print("\n" + "=" * 65)
print("[STEP 2] GENERATING DOCUMENT EMBEDDINGS")
print("=" * 65)

# Extract only the text from each chunk.
chunk_texts = [
    record["text"]
    for record in all_chunks
]

print("\nGenerating embeddings...")

# Convert all document chunks into numerical vectors.
document_embeddings = generate_embeddings(chunk_texts)

print(f"Total embeddings generated: {len(document_embeddings)}")

if document_embeddings:
    print(
        "Embedding dimensions: "
        f"{len(document_embeddings[0])}"
    )


# ---------------------------------------------------------
# STEP 3: STORE EMBEDDINGS IN CHROMADB
# ---------------------------------------------------------

print("\n" + "=" * 65)
print("[STEP 3] VECTOR DATABASE STORAGE")
print("=" * 65)

# Clear previous records so every execution indexes
# the current version of the source documents.
clear_existing_documents()

# Store chunks, metadata and embeddings.
add_documents(
    chunk_records=all_chunks,
    embeddings=document_embeddings
)


# ---------------------------------------------------------
# STEP 4: SEMANTIC SEARCH
# ---------------------------------------------------------

print("\n" + "=" * 65)
print("[STEP 4] SEMANTIC SEARCH")
print("=" * 65)

query = input("\nEnter your question: ").strip()

if not query:
    print("Please enter a valid question.")
    raise SystemExit


# Convert the user's question into an embedding.
query_embedding = generate_query_embedding(query)

print("\nSearching for semantically similar documents...")


# Retrieve the most similar document chunks.
retrieved_results = search_documents(
    query_embedding=query_embedding,
    top_k=TOP_K
)


# Filter results using the demonstration threshold.
relevant_results = [
    result
    for result in retrieved_results
    if result["similarity"] >= MIN_SIMILARITY
]


# ---------------------------------------------------------
# STEP 5: DISPLAY RETRIEVED RESULTS
# ---------------------------------------------------------

print("\n" + "=" * 65)
print("[STEP 5] RETRIEVED RESULTS")
print("=" * 65)


if not relevant_results:

    print("\nNo sufficiently relevant documents found.")

else:

    for index, result in enumerate(relevant_results, start=1):

        print(f"\nResult {index}")

        print(
            f"Similarity: "
            f"{result['similarity']:.4f}"
        )

        print(
            f"Cosine Distance: "
            f"{result['distance']:.4f}"
        )

        print(
            f"Source: "
            f"{result['metadata'].get('source', 'Unknown')}"
        )

        print(
            f"Page: "
            f"{result['metadata'].get('page', 'Unknown')}"
        )

        print(f"Content: {result['text']}")

        print("-" * 65)


# ---------------------------------------------------------
# STEP 6: APPLICATION SUMMARY
# ---------------------------------------------------------

print("\n" + "=" * 65)
print("SEMANTIC SEARCH SUMMARY")
print("=" * 65)

print(f"Total Documents: {len(document_files)}")

print(f"Total Generated Chunks: {len(all_chunks)}")

print(f"Total Retrieved Candidates: {len(retrieved_results)}")

print(f"Total Relevant Chunks: {len(relevant_results)}")

print("\nRAG Semantic Search Completed!")
