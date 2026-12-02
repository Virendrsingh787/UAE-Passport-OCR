
import re


def extract_passport_fields(text: str) -> dict:
    """Extract passport information from OCR text."""

    fields = {}

    patterns = {
        "name": r"(?:Full\s+Name|Name)\s*[:\-]?\s*(.+)",
        "passport_number": r"Passport\s*(?:No\.?|Number)\s*[:\-]?\s*([A-Z0-9]+)",
        "nationality": r"Nationality\s*[:\-]?\s*(.+)",
        "date_of_birth": r"(?:Date\s+of\s+Birth|DOB)\s*[:\-]?\s*(.+)",
        "gender": r"(?:Gender|Sex)\s*[:\-]?\s*(.+)",
        "place_of_birth": r"Place\s+of\s+Birth\s*[:\-]?\s*(.+)",
        "date_of_issue": r"Date\s+of\s+Issue\s*[:\-]?\s*(.+)",
        "date_of_expiry": r"(?:Date\s+of\s+Expiry|Expiry\s+Date)\s*[:\-]?\s*(.+)"
    }

    if "PASSPORT" in text.upper():
        fields["document_type"] = "PASSPORT"

    for field, pattern in patterns.items():
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)

        if match:
            fields[field] = match.group(1).strip()

    return fields
