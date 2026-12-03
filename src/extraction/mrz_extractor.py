
import re


def extract_mrz(text: str) -> dict:
    """Find and extract a standard two-line passport MRZ."""

    # 1. Normalize OCR text
    lines = [
        line.replace(" ", "").strip().upper()
        for line in text.splitlines()
    ]

    # 2. Find valid 44-character MRZ candidates
    mrz_lines = [
        line for line in lines
        if len(line) == 44
        and re.fullmatch(r"[A-Z0-9<]+", line)
    ]

    # 3. Check whether both MRZ lines are available
    if len(mrz_lines) < 2:
        return {
            "mrz_found": False,
            "message": "Two valid MRZ lines not found."
        }

    line1, line2 = mrz_lines[-2:]

    # 4. Correct observed nationality OCR error
    nationality = line2[10:13].replace("0", "O")

    # 5. Extract structured MRZ information
    return {
        "mrz_found": True,
        "line1": line1,
        "line2": line2,
        "document_code": line1[0:2],
        "surname_and_given_names": line1[5:44],
        "passport_number": line2[0:9],
        "nationality": nationality,
        "date_of_birth": line2[13:19],
        "gender": line2[20],
        "expiry_date": line2[21:27]
    }
