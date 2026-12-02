
from pathlib import Path


def route_document(file_name: str) -> dict:
    """
    Identify document type and return
    the appropriate processing method.
    """

    extension = Path(file_name).suffix.lower()

    routes = {
        ".jpg": "image_ocr",
        ".jpeg": "image_ocr",
        ".png": "image_ocr",
        ".pdf": "pdf_extractor",
        ".doc": "doc_extractor",
        ".docx": "docx_extractor"
    }

    if extension not in routes:
        raise ValueError("Unsupported document format.")

    return {
        "file_name": file_name,
        "extension": extension,
        "processor": routes[extension]
    }
