from pathlib import Path


def extract_document_text(file_path: str) -> str:
    """Automatically extract text based on document type."""

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError("Document not found.")

    extension = file_path.suffix.lower()

    if extension in {".jpg", ".jpeg", ".png"}:
        from src.extraction.image_ocr import extract_text_from_image
        return extract_text_from_image(str(file_path))

    elif extension == ".pdf":
        from src.extraction.pdf_extractor import extract_text_from_pdf
        return extract_text_from_pdf(str(file_path))

    elif extension == ".docx":
        from src.extraction.docx_extractor import extract_text_from_docx
        return extract_text_from_docx(str(file_path))

    elif extension == ".doc":
        raise ValueError(
            "Legacy DOC format is not supported yet. "
            "Please convert it to DOCX."
        )

    else:
        raise ValueError("Unsupported document format.")