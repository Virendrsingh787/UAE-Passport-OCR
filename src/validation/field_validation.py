
import re
from datetime import datetime


def parse_passport_date(value: str):
    """Convert passport date text into a datetime object."""

    if not value:
        return None

    try:
        return datetime.strptime(
            value.strip().upper(), "%d %b %Y"
        )
    except ValueError:
        return None


def validate_passport_fields(fields: dict) -> dict:
    """Validate extracted passport information."""

    errors = []

    # Passport number validation
    passport_number = fields.get("passport_number")

    if passport_number and not re.fullmatch(
        r"[A-Z0-9]{6,9}", passport_number.upper()
    ):
        errors.append("Invalid passport number format.")

    # Gender validation
    gender = fields.get("gender")

    if gender and gender.upper() not in {"M", "F", "X"}:
        errors.append("Invalid gender value.")

    # Nationality validation
    nationality = fields.get("nationality")

    if nationality and not re.fullmatch(
        r"[A-Z]{3}", nationality.upper()
    ):
        errors.append("Nationality must be a 3-letter code.")

    # Date validation
    date_fields = [
        "date_of_birth",
        "date_of_issue",
        "date_of_expiry"
    ]

    parsed_dates = {}

    for field in date_fields:
        value = fields.get(field)

        if value:
            parsed_date = parse_passport_date(value)

            if parsed_date:
                parsed_dates[field] = parsed_date
            else:
                errors.append(
                    f"Invalid date format: {field}"
                )

    # Date consistency validation
    dob = parsed_dates.get("date_of_birth")
    issue = parsed_dates.get("date_of_issue")
    expiry = parsed_dates.get("date_of_expiry")

    if dob and issue and dob >= issue:
        errors.append(
            "Date of birth must be before issue date."
        )

    if issue and expiry and expiry <= issue:
        errors.append(
            "Expiry date must be after issue date."
        )

    return {
        "valid": len(errors) == 0,
        "errors": errors
    }


def compare_passport_with_mrz(fields: dict, mrz: dict) -> dict:
    """Compare extracted passport fields with MRZ information."""

    if not mrz.get("mrz_found"):
        return {
            "compared": False,
            "message": "MRZ information is unavailable.",
            "matches": {},
            "mismatches": {}
        }

    # Safely normalize text values
    comparisons = {
        "passport_number": (
            str(fields.get("passport_number") or "").upper(),
            str(mrz.get("passport_number") or "").upper()
        ),
        "nationality": (
            str(fields.get("nationality") or "").upper(),
            str(mrz.get("nationality") or "").upper()
        ),
        "gender": (
            str(fields.get("gender") or "").upper(),
            str(mrz.get("gender") or "").upper()
        )
    }

    # Convert normal passport dates into MRZ YYMMDD format
    for field, mrz_field in [
        ("date_of_birth", "date_of_birth"),
        ("date_of_expiry", "expiry_date")
    ]:

        normal_date = parse_passport_date(
            fields.get(field)
        )

        if normal_date:
            normal_date = normal_date.strftime("%y%m%d")
        else:
            normal_date = ""

        comparisons[field] = (
            normal_date,
            str(mrz.get(mrz_field) or "")
        )

    matches = {}
    mismatches = {}

    # Compare passport information with MRZ
    for field, (normal_value, mrz_value) in comparisons.items():

        if not normal_value or not mrz_value:
            continue

        if normal_value == mrz_value:
            matches[field] = normal_value
        else:
            mismatches[field] = {
                "passport_value": normal_value,
                "mrz_value": mrz_value
            }

    return {
        "compared": True,
        "valid": len(mismatches) == 0,
        "matches": matches,
        "mismatches": mismatches
    }
