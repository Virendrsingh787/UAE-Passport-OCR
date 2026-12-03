
import cv2
from pathlib import Path

from src.extraction.image_ocr import (
    create_ocr_engine,
    extract_text_from_image_bytes
)

from src.extraction.mrz_extractor import extract_mrz
from src.validation.mrz_validation import validate_td3_mrz


def recognize_mrz(file_path: str) -> dict:

    if Path(file_path).suffix.lower() not in {
        ".jpg", ".jpeg", ".png"
    }:
        return {"mrz_found": False}

    image = cv2.imread(str(file_path))

    if image is None:
        return {"mrz_found": False}

    height, width = image.shape[:2]

    # Focus on the lower passport region
    crop = image[int(height * 0.65):height, :]

    # Improve MRZ contrast
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

    clahe = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8)
    )

    enhanced = clahe.apply(gray)

    # Increase resolution when needed
    scale = min(2.0, 3500 / max(crop.shape[:2]))

    enhanced = cv2.resize(
        enhanced,
        None,
        fx=scale,
        fy=scale,
        interpolation=cv2.INTER_CUBIC
    )

    enhanced = cv2.cvtColor(
        enhanced,
        cv2.COLOR_GRAY2BGR
    )

    success, encoded = cv2.imencode(".png", enhanced)

    if not success:
        return {"mrz_found": False}

    # Reuse existing OCR engine
    ocr = create_ocr_engine()

    text = extract_text_from_image_bytes(
        encoded.tobytes(),
        ocr=ocr
    )

    mrz = extract_mrz(text)

    if mrz.get("mrz_found"):

        try:
            validation = validate_td3_mrz(
                mrz["line1"],
                mrz["line2"]
            )

            if validation["valid"]:
                mrz["recognition_source"] = "mrz_fallback"
                return mrz

        except ValueError:
            pass

    return {
        "mrz_found": False,
        "message": "Reliable MRZ recognition was unsuccessful."
    }
