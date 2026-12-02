
import cv2
import numpy as np
from pathlib import Path
from src.extraction.image_ocr import create_ocr_engine

# Create a synthetic image containing sample passport-like text
image = np.ones((400, 1000, 3), dtype=np.uint8) * 255

cv2.putText(
    image, "PASSPORT",
    (50, 100),
    cv2.FONT_HERSHEY_SIMPLEX,
    2, (0, 0, 0), 3
)

cv2.putText(
    image, "Name: JOHN SMITH",
    (50, 200),
    cv2.FONT_HERSHEY_SIMPLEX,
    1.5, (0, 0, 0), 2
)

cv2.putText(
    image, "Nationality: UAE",
    (50, 280),
    cv2.FONT_HERSHEY_SIMPLEX,
    1.5, (0, 0, 0), 2
)

test_path = Path("data/input/ocr_test.png")
test_path.parent.mkdir(parents=True, exist_ok=True)

cv2.imwrite(str(test_path), image)

# Initialize OCR
ocr = create_ocr_engine()

# Recognize text
results = ocr.predict(input=str(test_path))

print("\nOCR RESULTS:\n")

for result in results:
    data = result.json
    page_data = data.get("res", data)

    for text in page_data.get("rec_texts", []):
        print(text)