
import pytest

from src.ingestion.file_validator import validate_file


def test_empty_file():
    with pytest.raises(ValueError):
        validate_file("passport.pdf", b"")


def test_unsupported_extension():
    with pytest.raises(ValueError):
        validate_file("passport.exe", b"some content")


def test_invalid_pdf():
    with pytest.raises(ValueError):
        validate_file("passport.pdf", b"not a pdf file")


def test_valid_pdf_signature():
    result = validate_file(
        "passport.pdf",
        b"%PDF-1.7\nsample content"
    )

    assert result["valid"] is True
    assert result["extension"] == ".pdf"


def test_file_too_large():
    content = b"A" * (10 * 1024 * 1024 + 1)

    with pytest.raises(ValueError):
        validate_file("passport.pdf", content)
