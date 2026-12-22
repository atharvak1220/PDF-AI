"""Extract text and page metadata from a PDF."""

from pathlib import Path

from pypdf import PdfReader


def extract_pdf(pdf_path):
    """Return one record per non-empty page: text, source file, page number."""
    pdf_path = Path(pdf_path)

    if not pdf_path.is_file():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    reader = PdfReader(pdf_path)
    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()

        # Skip pages that have no extractable text.
        if not text or not text.strip():
            continue

        pages.append(
            {
                "text": text.strip(),
                "source_file": pdf_path.name,
                "page_number": page_number,
            }
        )

    if not pages:
        raise ValueError("No extractable text was found in the PDF.")

    return pages
