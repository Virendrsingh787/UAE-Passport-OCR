import cv2
import numpy as np
import pymupdf

from src.extraction.pdf_extractor import extract_text_from_pdf

# Create a synthetic passport image
image = np.ones((700, 1000, 3), dtype=np.uint8) * 255

cv2.putText(image, "PASSPORT", (100, 120),
            cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 0), 3)

cv2.putText(image, "Name: JOHN SMITH", (100, 250),
            cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 0), 2)

cv2.putText(image, "Nationality: UAE", (100, 350),
            cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 0), 2)

# Save image temporarily
cv2.imwrite("data/input/scanned_test.png", image)

# Create a scanned PDF containing the image
pdf = pymupdf.open()
page = pdf.new_page(width=600, height=800)

page.insert_image(
    pymupdf.Rect(0, 0, 600, 800),
    filename="data/input/scanned_test.png"
)

pdf.save("data/input/scanned_passport.pdf")
pdf.close()

# Extract text using PDF extraction + OCR
text = extract_text_from_pdf("data/input/scanned_passport.pdf")

print("\nScanned PDF OCR Output:")
print(text)

assert "PASSPORT" in text.upper()
assert "JOHN SMITH" in text.upper()
assert "UAE" in text.upper()

print("\nScanned PDF OCR test passed!")