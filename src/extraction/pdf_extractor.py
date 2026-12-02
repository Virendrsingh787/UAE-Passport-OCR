from src.preprocessing.pdf_preprocessing import process_pdf
from src.extraction.image_ocr import (
    create_ocr_engine,
    extract_text_from_image_bytes
)


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text from searchable and scanned PDF pages."""

    pages = process_pdf(pdf_path)

    extracted_text = []

    # Initialize OCR engine once
    ocr = None

    for page in pages:

        if page["type"] == "text":
            extracted_text.append(page["content"])

        elif page["type"] == "image":

            if ocr is None:
                ocr = create_ocr_engine()

            text = extract_text_from_image_bytes(
                page["content"],
                ocr=ocr
            )

            extracted_text.append(text)

    return "\n".join(extracted_text)