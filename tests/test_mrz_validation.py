
from src.validation.mrz_validation import validate_td3_mrz

line1 = "P<UTOERIKSSON<<ANNA<MARIA<<<<<<<<<<<<<<<<<<<"

line2 = "L898902C36UTO7408122F1204159ZE184226B<<<<<10"

result = validate_td3_mrz(line1, line2)

print("\nComplete MRZ Validation:")
print(result)

assert result["valid"] is True

for field, status in result["checks"].items():
    assert status is True, f"{field} validation failed"

print("\nAll TD3 MRZ validation tests passed!")
