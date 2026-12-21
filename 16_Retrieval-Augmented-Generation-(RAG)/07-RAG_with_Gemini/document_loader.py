from pathlib import Path

import pymupdf
from docx import Document


SUPPORTED_EXTENSIONS = {".txt", ".pdf", ".docx"}


def load_txt(file_path: Path) -> list[dict]:
    """Load a UTF-8 text file as one page-like record."""
    text = file_path.read_text(encoding="utf-8")
    return [{"text": text, "page": 1}]


def load_pdf(file_path: Path) -> list[dict]:
    """Extract selectable text from each PDF page (OCR is not included)."""
    records = []
    with pymupdf.open(file_path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text").strip()
            if text:
                records.append({"text": text, "page": page_number})
    return records


def load_docx(file_path: Path) -> list[dict]:
    """Extract non-empty paragraphs from a DOCX file."""
    document = Document(file_path)
    text = "\n".join(
        paragraph.text.strip()
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    )
    return [{"text": text, "page": 1}] if text else []


def load_document(file_path: str | Path) -> list[dict]:
    """Dispatch to the appropriate loader based on file extension."""
    path = Path(file_path)
    extension = path.suffix.lower()

    if extension == ".txt":
        return load_txt(path)
    if extension == ".pdf":
        return load_pdf(path)
    if extension == ".docx":
        return load_docx(path)

    raise ValueError(f"Unsupported file format: {extension}")
