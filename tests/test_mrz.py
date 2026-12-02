
from src.extraction.mrz_extractor import extract_mrz

sample_mrz = """
P<UTOERIKSSON<<ANNA<MARIA<<<<<<<<<<<<<<<<<<<
L898902C36UTO7408122F1204159ZE184226B<<<<<10
"""

result = extract_mrz(sample_mrz)

print("\nMRZ Extraction Result:")
print(result)

assert result["mrz_found"] is True
assert result["passport_number"] == "L898902C3"
assert result["nationality"] == "UTO"
assert result["date_of_birth"] == "740812"
assert result["gender"] == "F"
assert result["expiry_date"] == "120415"

print("\nMRZ extraction test passed!")
