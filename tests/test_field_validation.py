
from src.validation.field_validation import validate_passport_fields

sample_fields = {
    "passport_number": "A1234567",
    "nationality": "ARE",
    "gender": "M",
    "date_of_birth": "15-05-1995",
    "date_of_issue": "10-01-2024",
    "date_of_expiry": "10-01-2034"
}

result = validate_passport_fields(sample_fields)

print("\nField Validation Result:")
print(result)

assert result["valid"] is True
assert result["errors"] == []

print("\nField validation test passed!")
