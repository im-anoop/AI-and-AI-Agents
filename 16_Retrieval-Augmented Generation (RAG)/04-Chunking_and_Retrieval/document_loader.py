
from pathlib import Path
import pymupdf
from docx import Document


def load_txt(file_path):
    """Read text from a TXT file."""
    with open(file_path, "r", encoding="utf-8") as file:
        return [{
            "text": file.read(),
            "metadata": {
                "source": Path(file_path).name,
                "file_type": "txt",
                "page": 1
            }
        }]


def load_pdf(file_path):
    """Extract text page by page from a PDF."""
    records = []

    pdf_document = pymupdf.open(file_path)

    for page_number, page in enumerate(pdf_document, start=1):
        records.append({
            "text": page.get_text("text"),
            "metadata": {
                "source": Path(file_path).name,
                "file_type": "pdf",
                "page": page_number
            }
        })

    pdf_document.close()
    return records


def load_docx(file_path):
    """Extract paragraphs from a DOCX file."""
    document = Document(file_path)

    text = "\n".join(
        paragraph.text for paragraph in document.paragraphs
        if paragraph.text.strip()
    )

    return [{
        "text": text,
        "metadata": {
            "source": Path(file_path).name,
            "file_type": "docx",
            "page": 1
        }
    }]


def load_document(file_path):
    """Identify the file type and call the appropriate loader."""
    extension = Path(file_path).suffix.lower()

    if extension == ".txt":
        return load_txt(file_path)

    elif extension == ".pdf":
        return load_pdf(file_path)

    elif extension == ".docx":
        return load_docx(file_path)

    else:
        raise ValueError(f"Unsupported file format: {extension}")
