from pathlib import Path

from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from backend.ingestion.chunker import chunk_pages
from backend.ingestion.pdf_loader import PDFExtractionError, extract_pdf_pages
from backend.ingestion.text_cleaner import clean_text


def test_pdf_page_extraction(tmp_path: Path):
    pdf_path = tmp_path / "sample.pdf"
    writer = PdfWriter()
    page = writer.add_blank_page(width=200, height=200)
    content = DecodedStreamObject()
    content.set_data(
        b"BT /F1 12 Tf 72 72 Td (Methodology: a mixed-method study.) Tj ET"
    )
    page[NameObject("/Contents")] = content
    page[NameObject("/Resources")] = DictionaryObject(
        {
            NameObject("/Font"): DictionaryObject(
                {
                    NameObject("/F1"): DictionaryObject(
                        {
                            NameObject("/Type"): NameObject("/Font"),
                            NameObject("/Subtype"): NameObject("/Type1"),
                            NameObject("/BaseFont"): NameObject("/Helvetica"),
                        }
                    )
                }
            )
        }
    )
    writer.add_metadata({"/Title": "Sample"})
    with pdf_path.open("wb") as output:
        writer.write(output)

    pages = extract_pdf_pages(pdf_path)
    assert len(pages) == 1
    assert pages[0]["page_number"] == 1


def test_empty_pdf_has_controlled_error(tmp_path: Path):
    pdf_path = tmp_path / "empty.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    with pdf_path.open("wb") as output:
        writer.write(output)

    try:
        extract_pdf_pages(pdf_path)
        assert False, "Expected PDFExtractionError"
    except PDFExtractionError as exc:
        assert "extractable text" in str(exc)


def test_clean_text_normalizes_whitespace():
    assert clean_text("  Hello\n\n\n  world  ") == "Hello\n\nworld"


def test_chunk_overlap_and_metadata():
    text = " ".join(f"word{i}" for i in range(1000))
    chunks = chunk_pages(
        [{"page_number": 3, "text": text}],
        "doc_test",
        "paper.pdf",
    )
    assert len(chunks) > 1
    assert all(chunk["document_id"] == "doc_test" for chunk in chunks)
    assert all(chunk["filename"] == "paper.pdf" for chunk in chunks)
    assert all(chunk["page_number"] == 3 for chunk in chunks)
    assert len({chunk["chunk_id"] for chunk in chunks}) == len(chunks)
