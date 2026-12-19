from pathlib import Path
from typing import List

from pypdf import PdfReader


class PDFExtractionError(ValueError):
    pass


def extract_pdf_pages(file_path: str | Path) -> List[dict]:
    path = Path(file_path)
    if not path.exists():
        raise PDFExtractionError("The PDF file could not be found.")

    try:
        reader = PdfReader(str(path), strict=False)
        pages = []
        for index, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            pages.append({"page_number": index, "text": text})
        if not pages:
            raise PDFExtractionError("The PDF contains no readable pages.")
        if not any(page["text"].strip() for page in pages):
            raise PDFExtractionError(
                "The PDF contains no extractable text. OCR is not supported."
            )
        return pages
    except PDFExtractionError:
        raise
    except Exception as exc:
        raise PDFExtractionError("The uploaded PDF is corrupted or unreadable.") from exc
