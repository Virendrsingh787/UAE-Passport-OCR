
from pathlib import Path
from functools import lru_cache
from paddleocr import PaddleOCR


@lru_cache(maxsize=1)
def create_ocr_engine():
    """Initialize PaddleOCR only once and reuse the instance."""

    print("Initializing PaddleOCR engine...")

    return PaddleOCR(
        lang="en",
        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        use_textline_orientation=False
    )


def extract_text_from_image(image_path: str, ocr=None) -> str:
    """Extract text from an image."""

    image_path = Path(image_path)

    if not image_path.exists():
        raise FileNotFoundError("Image file not found.")

    if image_path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
        raise ValueError("Unsupported image format.")

    if ocr is None:
        ocr = create_ocr_engine()

    results = ocr.predict(input=str(image_path))

    extracted_text = []

    for result in results:
        data = result.json
        page_data = data.get("res", data)
        extracted_text.extend(page_data.get("rec_texts", []))

    return "\n".join(extracted_text)


def extract_text_from_image_bytes(image_bytes: bytes, ocr=None) -> str:
    """Extract text from image bytes using PaddleOCR."""

    import cv2
    import numpy as np

    image_array = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

    if image is None:
        raise ValueError("Unable to decode image bytes.")

    if ocr is None:
        ocr = create_ocr_engine()

    results = ocr.predict(input=image)

    extracted_text = []

    for result in results:
        data = result.json
        page_data = data.get("res", data)
        extracted_text.extend(page_data.get("rec_texts", []))

    return "\n".join(extracted_text)
