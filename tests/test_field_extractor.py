
from src.extraction.field_extractor import extract_passport_fields

sample_text = """
PASSPORT
Passport Number: A1234567
Name: JOHN SMITH
Nationality: UAE
Date of Birth: 15-05-1995
Gender: M
Place of Birth: DUBAI
Date of Issue: 10-01-2024
Date of Expiry: 10-01-2034
"""

result = extract_passport_fields(sample_text)

print("\nExtracted Passport Information:")
print(result)

assert result["document_type"] == "PASSPORT"
assert result["passport_number"] == "A1234567"
assert result["name"] == "JOHN SMITH"
assert result["nationality"] == "UAE"
assert result["date_of_birth"] == "15-05-1995"
assert result["gender"] == "M"
assert result["place_of_birth"] == "DUBAI"
assert result["date_of_issue"] == "10-01-2024"
assert result["date_of_expiry"] == "10-01-2034"

print("\nAll field extraction tests passed!")
