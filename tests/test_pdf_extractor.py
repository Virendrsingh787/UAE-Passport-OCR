import pymupdf

from src.extraction.pdf_extractor import extract_text_from_pdf

# Create a sample searchable PDF
pdf = pymupdf.open()

page = pdf.new_page()
page.insert_text(
    (50, 50),
    "PASSPORT\nName: JOHN SMITH\nNationality: UAE"
)

pdf.save("data/input/test_passport.pdf")
pdf.close()

# Extract text
text = extract_text_from_pdf("data/input/test_passport.pdf")

print("\nExtracted PDF Text:")
print(text)

assert "PASSPORT" in text
assert "JOHN SMITH" in text
assert "UAE" in text

print("\nAll PDF extraction tests passed!")