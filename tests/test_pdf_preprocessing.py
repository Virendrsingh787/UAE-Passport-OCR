
import pytest
import fitz

from src.preprocessing.pdf_preprocessing import process_pdf


def test_text_pdf(tmp_path):

    pdf_path = tmp_path / "sample.pdf"

    doc = fitz.open()

    page = doc.new_page()

    page.insert_text(
        (50, 50),
        "UNITED ARAB EMIRATES PASSPORT DOCUMENT"
    )

    doc.save(pdf_path)
    doc.close()

    result = process_pdf(str(pdf_path))

    assert result[0]["type"] == "text"
    assert "PASSPORT" in result[0]["content"]


def test_scanned_pdf(tmp_path):

    pdf_path = tmp_path / "scanned.pdf"

    doc = fitz.open()
    doc.new_page()
    doc.save(pdf_path)
    doc.close()

    result = process_pdf(str(pdf_path))

    assert result[0]["type"] == "image"
    assert isinstance(result[0]["content"], bytes)


def test_missing_pdf():

    with pytest.raises(FileNotFoundError):
        process_pdf("missing.pdf")


def test_invalid_extension(tmp_path):

    file_path = tmp_path / "sample.txt"
    file_path.write_text("sample")

    with pytest.raises(ValueError):
        process_pdf(str(file_path))
