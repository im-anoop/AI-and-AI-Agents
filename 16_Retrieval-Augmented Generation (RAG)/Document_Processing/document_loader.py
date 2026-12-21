
# Import Path to work with file paths and extensions.
from pathlib import Path

# Import PyMuPDF to read PDF documents.
import pymupdf

# Import Document to read Word documents.
from docx import Document


# --------------------------------------------------
# PDF DOCUMENT LOADER
# --------------------------------------------------

def load_pdf(file_path):

    # Open the PDF document.
    pdf_document = fitz.open(file_path)

    # Store extracted page information.
    pages = []

    # Iterate through every page.
    for page_number, page in enumerate(pdf_document):

        # Extract text from the current page.
        page_text = page.get_text("text")

        # Store page content with metadata.
        pages.append({
            "text": page_text,
            "metadata": {
                "source": Path(file_path).name,
                "file_type": "pdf",
                "page": page_number + 1
            }
        })

    # Close the PDF file.
    pdf_document.close()

    return pages


# --------------------------------------------------
# WORD DOCUMENT LOADER
# --------------------------------------------------

def load_docx(file_path):

    # Open the Word document.
    document = Document(file_path)

    # Extract paragraphs containing text.
    paragraphs = [
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]

    # Combine paragraphs into one text string.
    extracted_text = "\n".join(paragraphs)

    # Return extracted content and metadata.
    return [{
        "text": extracted_text,
        "metadata": {
            "source": Path(file_path).name,
            "file_type": "docx"
        }
    }]


# --------------------------------------------------
# TEXT DOCUMENT LOADER
# --------------------------------------------------

def load_txt(file_path):

    # Read the text file using UTF-8 encoding.
    with open(file_path, "r", encoding="utf-8") as file:

        extracted_text = file.read()

    # Return extracted content and metadata.
    return [{
        "text": extracted_text,
        "metadata": {
            "source": Path(file_path).name,
            "file_type": "txt"
        }
    }]


# --------------------------------------------------
# GENERIC DOCUMENT LOADER
# --------------------------------------------------

def load_document(file_path):

    # Get the file extension.
    extension = Path(file_path).suffix.lower()

    # Select the appropriate loader.
    if extension == ".pdf":

        return load_pdf(file_path)

    elif extension == ".docx":

        return load_docx(file_path)

    elif extension == ".txt":

        return load_txt(file_path)

    else:

        raise ValueError(
            f"Unsupported document format: {extension}"
        )
