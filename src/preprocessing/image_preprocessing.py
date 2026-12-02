
import cv2
from pathlib import Path


def preprocess_image(image_path: str) -> dict:

    image_path = Path(image_path)

    # Check whether file exists
    if not image_path.exists():
        raise FileNotFoundError("Image file not found.")

    # Check image extension
    if image_path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
        raise ValueError("Unsupported image format.")

    # Read original image
    image = cv2.imread(str(image_path))

    if image is None:
        raise ValueError("Unable to read image.")

    # 1. Convert to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # 2. Remove noise
    denoised = cv2.medianBlur(gray, 3)

    # 3. Improve contrast
    clahe = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8)
    )

    enhanced = clahe.apply(denoised)

    # 4. Apply adaptive thresholding
    threshold = cv2.adaptiveThreshold(
        enhanced,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        10
    )

    return {
        "original": image,
        "grayscale": gray,
        "denoised": denoised,
        "enhanced": enhanced,
        "threshold": threshold
    }
