from docx import Document
from src.extraction.docx_extractor import extract_text_from_docx

# Create a sample DOCX document
doc = Document()

doc.add_heading("PASSPORT", level=1)
doc.add_paragraph("Name: JOHN SMITH")
doc.add_paragraph("Nationality: UAE")

# Save test document
doc.save("data/input/test_passport.docx")

# Extract text
text = extract_text_from_docx("data/input/test_passport.docx")

print("\nExtracted DOCX Text:")
print(text)

assert "PASSPORT" in text
assert "JOHN SMITH" in text
assert "UAE" in text

print("\nAll DOCX extraction tests passed!")