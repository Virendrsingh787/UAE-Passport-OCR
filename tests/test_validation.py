
from src.validation.mrz_validation import (
    calculate_check_digit,
    validate_check_digit
)

# Test 1: Passport number
assert calculate_check_digit("L898902C3") == "6"

# Test 2: Date of birth
assert calculate_check_digit("740812") == "2"

# Test 3: Expiry date
assert calculate_check_digit("120415") == "9"

# Test 4: Valid check digit
assert validate_check_digit("L898902C3", "6") is True

# Test 5: Invalid check digit
assert validate_check_digit("L898902C3", "5") is False

print("All MRZ validation tests passed!")
