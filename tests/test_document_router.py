
import pytest

from src.ingestion.document_router import route_document


def test_image_routing():
    result = route_document("passport.jpg")
    assert result["processor"] == "image_ocr"


def test_pdf_routing():
    result = route_document("passport.pdf")
    assert result["processor"] == "pdf_extractor"


def test_docx_routing():
    result = route_document("passport.docx")
    assert result["processor"] == "docx_extractor"


def test_doc_routing():
    result = route_document("passport.doc")
    assert result["processor"] == "doc_extractor"


def test_unsupported_file():
    with pytest.raises(ValueError):
        route_document("passport.exe")
