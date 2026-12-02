
from src.extraction.passport_pipeline import process_passport

result = process_passport("data/input/complete_passport.pdf")

fields = result["structured_data"]

print("\nComplete Passport Information:")
print(fields)

assert fields["document_type"] == "PASSPORT"
assert fields["name"] == "JOHN SMITH"
assert fields["passport_number"] == "A1234567"
assert fields["nationality"] == "ARE"
assert fields["date_of_birth"] == "15-05-1995"
assert fields["gender"] == "M"
assert fields["place_of_birth"] == "DUBAI"
assert fields["date_of_issue"] == "10-01-2024"
assert fields["date_of_expiry"] == "10-01-2034"

assert result["field_validation"]["valid"] is True

print("\nAll passport fields extracted successfully!")
