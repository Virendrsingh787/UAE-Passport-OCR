
import pymupdf

from src.extraction.passport_pipeline import process_passport


# ==========================================
# TEST 1: Normal Passport PDF
# ==========================================

result = process_passport("data/input/test_passport.pdf")

print("\n========== NORMAL PASSPORT TEST ==========")

print("\nPassport Fields:")
print(result["passport_fields"])

print("\nStructured Passport Data:")
print(result["structured_data"])

print("\nField Validation:")
print(result["field_validation"])

print("\nMRZ Data:")
print(result["mrz_data"])

print("\nMRZ Validation:")
print(result["mrz_validation"])

assert result["structured_data"]["name"] == "JOHN SMITH"
assert result["structured_data"]["nationality"] == "UAE"
assert result["structured_data"]["document_type"] == "PASSPORT"

assert result["field_validation"]["valid"] is True
assert result["mrz_validation"] is None

print("\nNormal passport pipeline test passed!")


# ==========================================
# TEST 2: Passport PDF with MRZ
# ==========================================

# Create synthetic passport PDF
pdf = pymupdf.open()
page = pdf.new_page()

passport_text = """
PASSPORT
Passport Number: L898902C3
Name: ANNA MARIA ERIKSSON
Nationality: UTO
Date of Birth: 12-08-1974
Gender: F
Date of Issue: 10-01-2000
Date of Expiry: 15-04-2012

P<UTOERIKSSON<<ANNA<MARIA<<<<<<<<<<<<<<<<<<<
L898902C36UTO7408122F1204159ZE184226B<<<<<10
"""

page.insert_text((30, 80), passport_text, fontsize=10)

pdf.save("data/input/mrz_passport.pdf")
pdf.close()


# Process passport with MRZ
mrz_result = process_passport("data/input/mrz_passport.pdf")

print("\n========== MRZ PASSPORT TEST ==========")

print("\nExtracted MRZ:")
print(mrz_result["mrz_data"])

print("\nMRZ Validation:")
print(mrz_result["mrz_validation"])

print("\nPassport and MRZ Comparison:")
print(mrz_result["mrz_comparison"])


# Verify MRZ extraction
assert mrz_result["mrz_data"]["mrz_found"] is True

# Verify MRZ validation
assert mrz_result["mrz_validation"]["valid"] is True

for field, status in mrz_result["mrz_validation"]["checks"].items():
    assert status is True, f"{field} validation failed"

# Verify passport and MRZ comparison
assert mrz_result["mrz_comparison"]["compared"] is True
assert mrz_result["mrz_comparison"]["valid"] is True
assert mrz_result["mrz_comparison"]["mismatches"] == {}

print("\nMRZ extraction test passed!")
print("\nMRZ validation test passed!")
print("\nPassport and MRZ comparison test passed!")

print("\n========== ALL PIPELINE TESTS PASSED ==========")
