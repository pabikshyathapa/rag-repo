
import pytest
import pymupdf

from app.services.document_service import extract_text


def test_extract_text_from_txt():
    content = b"Hello, this is a test document."

    result = extract_text(content, ".txt")

    assert result == "Hello, this is a test document."


def test_extract_text_from_txt_with_extra_spaces():
    content = b"   Hello World   "

    result = extract_text(content, ".txt")

    assert result == "Hello World"


def test_extract_text_from_empty_txt():
    content = b""

    result = extract_text(content, ".txt")

    assert result == ""


def test_extract_text_from_pdf():
    # Create a PDF in memory
    pdf_document = pymupdf.open()
    page = pdf_document.new_page()
    page.insert_text((72, 72), "Hello from PDF!")

    pdf_bytes = pdf_document.tobytes()
    pdf_document.close()

    result = extract_text(pdf_bytes, ".pdf")

    assert "Hello from PDF!" in result


def test_extract_text_from_empty_pdf():
    # Create a valid PDF with an empty page
    pdf_document = pymupdf.open()
    pdf_document.new_page()

    pdf_bytes = pdf_document.tobytes()
    pdf_document.close()

    result = extract_text(pdf_bytes, ".pdf")

    assert result == ""


def test_extract_text_unsupported_file_type():
    content = b"Some content"

    with pytest.raises(ValueError):
        extract_text(content, ".docx")


def test_extract_text_invalid_pdf():
    content = b"This is not a valid PDF file."

    with pytest.raises(Exception):
        extract_text(content, ".pdf")
