
# Import the document loader.
from document_loader import load_document
# Import the text cleaning function.
from text_cleaner import clean_text

# Import the chunking function.
from chunking import split_text_into_chunks

# Import the retrieval function.
from retrieval import retrieve_documents

# Import Path for file operations.
from pathlib import Path


print("=" * 65)
print("          RAG CHUNKING AND RETRIEVAL SYSTEM")
print("=" * 65)


# --------------------------------------------------
# STEP 1: DOCUMENT CONFIGURATION
# --------------------------------------------------

DOCUMENTS_FOLDER = Path("documents")

SUPPORTED_FORMATS = {
    ".pdf",
    ".docx",
    ".txt"
}


# Store all generated chunks.
all_chunks = []


# --------------------------------------------------
# STEP 2: LOAD AND PROCESS DOCUMENTS
# --------------------------------------------------

print("\n[STEP 1] DOCUMENT PROCESSING")

document_files = [
    file_path
    for file_path in DOCUMENTS_FOLDER.iterdir()
    if file_path.is_file()
    and file_path.suffix.lower() in SUPPORTED_FORMATS
]

print(f"\nDocuments found: {len(document_files)}")


for file_path in document_files:

    print(f"\nProcessing: {file_path.name}")

    try:

        # Load the document.
        extracted_pages = load_document(file_path)

        # Process each extracted page or document.
        for page_data in extracted_pages:

            # Extract and clean text.
            text = clean_text(page_data["text"])

            if not text:
                continue

            # --------------------------------------------------
            # STEP 3: CHUNKING
            # --------------------------------------------------

            chunks = split_text_into_chunks(text)

            print(f"Generated chunks: {len(chunks)}")

            # Attach metadata to every chunk.
            for chunk_index, chunk in enumerate(chunks):

                chunk_record = {
                    "id": (
                        f"{file_path.stem}_"
                        f"{page_data['metadata'].get('page', 'all')}_"
                        f"{chunk_index}"
                    ),

                    "text": chunk,

                    "metadata": {
                        **page_data["metadata"],
                        "chunk_index": chunk_index
                    }
                }

                all_chunks.append(chunk_record)

    except Exception as error:

        print(f"Error: {error}")


# --------------------------------------------------
# STEP 4: DISPLAY GENERATED CHUNKS
# --------------------------------------------------

print("\n" + "=" * 65)

print("[STEP 2] GENERATED DOCUMENT CHUNKS")

print("=" * 65)


for chunk in all_chunks:

    print("\nChunk ID:", chunk["id"])

    print("Source:", chunk["metadata"]["source"])

    print("Chunk Index:", chunk["metadata"]["chunk_index"])

    print("Content:", chunk["text"])

    print("-" * 65)


# --------------------------------------------------
# STEP 5: USER QUERY
# --------------------------------------------------

print("\n[STEP 3] DOCUMENT RETRIEVAL")

query = input("\nEnter your question: ")

# Retrieve relevant chunks.
results = retrieve_documents(
    query=query,
    chunks=[item["text"] for item in all_chunks],
    top_k=3
)


# --------------------------------------------------
# STEP 6: DISPLAY RETRIEVAL RESULTS
# --------------------------------------------------

print("\n[RETRIEVED RESULTS]")

if results:

    for index, result in enumerate(results, start=1):

        print(f"\nResult {index}")

        print("Score:", result["score"])

        print("Content:", result["chunk"])

else:

    print("No matching document chunks found.")


# --------------------------------------------------
# FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 65)

print("Total Documents:", len(document_files))

print("Total Generated Chunks:", len(all_chunks))

print("Total Retrieved Chunks:", len(results))

print("\nRAG Chunking and Retrieval Completed!")
