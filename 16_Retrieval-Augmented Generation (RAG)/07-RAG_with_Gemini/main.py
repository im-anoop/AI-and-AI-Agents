import os
from pathlib import Path

from dotenv import load_dotenv

from chunking import split_text_into_chunks
from document_loader import SUPPORTED_EXTENSIONS, load_document
from embedding_service import generate_document_embeddings, generate_query_embedding
from gemini_service import generate_answer
from rag_prompt import build_rag_prompt
from vector_store import add_documents, clear_collection, search_documents

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DOCUMENTS_DIR = BASE_DIR / "documents"
TOP_K = 3


def index_documents() -> bool:
    """Load all supported files, chunk them, embed them and store them."""
    print("\n========== DOCUMENT INDEXING ==========")

    if not DOCUMENTS_DIR.exists():
        print(f"Documents folder not found: {DOCUMENTS_DIR}")
        return False

    all_chunks = []
    all_metadatas = []
    all_ids = []

    for file_path in sorted(DOCUMENTS_DIR.iterdir()):
        if not file_path.is_file() or file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        print(f"Processing: {file_path.name}")

        try:
            pages = load_document(file_path)
        except Exception as error:
            print(f"Could not read {file_path.name}: {error}")
            continue

        for page_record in pages:
            chunks = split_text_into_chunks(page_record["text"])

            for chunk_index, chunk in enumerate(chunks):
                all_chunks.append(chunk)
                all_metadatas.append({
                    "source": file_path.name,
                    "page": int(page_record["page"]),
                    "chunk_index": int(chunk_index),
                })
                all_ids.append(
                    f"{file_path.stem}_page_{page_record['page']}_chunk_{chunk_index}"
                )

    if not all_chunks:
        print("No text chunks found. Add a TXT, PDF or DOCX file to documents/.")
        return False

    print(f"Total chunks created: {len(all_chunks)}")
    print("Generating Gemini document embeddings...")

    embeddings = generate_document_embeddings(all_chunks)

    # Replace the previous index only after embeddings have been generated.
    clear_collection()
    add_documents(all_chunks, embeddings, all_metadatas, all_ids)

    print("Document indexing completed.")
    return True


def ask_question(question: str) -> None:
    """Retrieve relevant chunks and ask Gemini to answer from that context."""
    print("\n========== RETRIEVAL ==========")

    query_embedding = generate_query_embedding(question)
    results = search_documents(query_embedding, top_k=TOP_K)

    if not results:
        print("No indexed document chunks were found.")
        return

    retrieved_chunks = []

    for index, result in enumerate(results, start=1):
        metadata = result["metadata"]
        print(f"\nRetrieved chunk {index}")
        print(f"Source: {metadata.get('source', 'Unknown')}")
        print(f"Page: {metadata.get('page', 'N/A')}")
        print(f"Cosine distance: {result['distance']:.4f}")
        print(f"Content: {result['text']}")

        retrieved_chunks.append({
            "text": result["text"],
            "metadata": metadata,
        })

    prompt = build_rag_prompt(question, retrieved_chunks)

    print("\n========== GEMINI RESPONSE ==========")
    answer = generate_answer(prompt)
    print(f"\nAnswer: {answer}")


def main() -> None:
    print("=" * 55)
    print("          RAG DOCUMENT Q&A ASSISTANT")
    print("=" * 55)

    if not os.getenv("GEMINI_API_KEY"):
        print("GEMINI_API_KEY is missing. Create a .env file first.")
        return

    if not index_documents():
        return

    print("\nAsk questions about your documents.")
    print("Type 'exit' or 'quit' to close.")

    while True:
        question = input("\nYou: ").strip()

        if question.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break

        if not question:
            print("Please enter a question.")
            continue

        try:
            ask_question(question)
        except Exception as error:
            print(f"\nAn error occurred: {error}")
            print("Check your API key, model access and internet connection.")


if __name__ == "__main__":
    main()
