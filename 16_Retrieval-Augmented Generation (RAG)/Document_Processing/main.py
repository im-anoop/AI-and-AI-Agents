
# Import the document loader.
from document_loader import load_document

# Import the text cleaning function.
from text_cleaner import clean_text

# Import Path for file operations.
from pathlib import Path


print("=" * 65)
print("             RAG DOCUMENT PROCESSING SYSTEM")
print("=" * 65)


# Define the documents folder.
DOCUMENTS_FOLDER = Path("documents")


# Supported document extensions.
SUPPORTED_FORMATS = {
    ".pdf",
    ".docx",
    ".txt"
}


# Check whether the documents folder exists.
if not DOCUMENTS_FOLDER.exists():

    print("\nDocuments folder not found.")

    exit()


# Get all supported files from the folder.
document_files = [
    file_path
    for file_path in DOCUMENTS_FOLDER.iterdir()
    if file_path.is_file()
    and file_path.suffix.lower() in SUPPORTED_FORMATS
]


print(f"\nTotal documents found: {len(document_files)}")


# Store all processed document records.
processed_documents = []


# Process every document.
for file_path in document_files:

    print("\n" + "-" * 65)

    print(f"Processing: {file_path.name}")

    try:

        # STEP 1: Load the document.
        extracted_pages = load_document(file_path)

        # STEP 2: Process every extracted page or document.
        for page_data in extracted_pages:

            # Extract original text.
            original_text = page_data["text"]

            # Clean extracted text.
            cleaned_text = clean_text(original_text)

            # Skip empty content.
            if not cleaned_text:
                continue

            # Preserve the cleaned text and metadata.
            processed_record = {
                "text": cleaned_text,
                "metadata": page_data["metadata"]
            }

            processed_documents.append(processed_record)

            print(
                f"\nSource: {page_data['metadata']['source']}"
            )

            print(
                f"Extracted characters: {len(cleaned_text)}"
            )

            print("\nExtracted Content:")

            print(cleaned_text[:500])

        print("\nDocument processed successfully!")

    except Exception as error:

        print(f"\nError processing {file_path.name}: {error}")


# Display final summary.
print("\n" + "=" * 65)

print("             PROCESSING SUMMARY")

print("=" * 65)

print(f"Total files found: {len(document_files)}")

print(f"Total processed records: {len(processed_documents)}")

print("\nDocument processing completed!")
