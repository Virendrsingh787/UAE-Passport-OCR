from unittest.mock import patch

from src.extraction.document_extractor import extract_document_text

# Test PDF extraction
with patch(
    "src.extraction.pdf_extractor.extract_text_from_pdf",
    return_value="PASSPORT\nName: JOHN SMITH"
):
    result = extract_document_text("data/input/test_passport.pdf")
    assert "JOHN SMITH" in result
    print("PDF routing passed!")

# Test DOCX extraction
with patch(
    "src.extraction.docx_extractor.extract_text_from_docx",
    return_value="PASSPORT\nName: JOHN SMITH"
):
    result = extract_document_text("data/input/test_passport.docx")
    assert "JOHN SMITH" in result
    print("DOCX routing passed!")

# Test image OCR routing
with patch(
    "src.extraction.image_ocr.extract_text_from_image",
    return_value="PASSPORT\nName: JOHN SMITH"
):
    result = extract_document_text("data/input/ocr_test.png")
    assert "JOHN SMITH" in result
    print("Image OCR routing passed!")

print("\nAll document extraction routing tests passed!")