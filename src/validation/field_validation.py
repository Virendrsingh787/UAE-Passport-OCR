
import re
from datetime import datetime


def parse_passport_date(value: str):

    if not value:
        return None

    for date_format in (
        "%d %b %Y",
        "%d-%m-%Y",
        "%d/%m/%Y",
        "%Y-%m-%d"
    ):
        try:
            return datetime.strptime(
                value.strip().upper(),
                date_format
            )
        except ValueError:
            continue

    return None


def validate_passport_fields(fields: dict):

    errors = []

    required_fields = [
        "name",
        "passport_number",
        "nationality",
        "gender",
        "date_of_birth",
        "date_of_issue",
        "date_of_expiry"
    ]

    # Check missing fields
    for field in required_fields:
        if not fields.get(field):
            errors.append(f"Missing required field: {field}")

    # Name validation
    name = fields.get("name")

    if name and not re.fullmatch(
        r"[A-Za-z][A-Za-z '\-]*", name
    ):
        errors.append("Invalid name format.")

    # Passport number validation
    passport_number = fields.get("passport_number")

    if passport_number and not re.fullmatch(
        r"(?=[A-Z0-9]*\d)[A-Z0-9]{6,9}",
        passport_number.upper()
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
        errors.append("Invalid nationality code.")

    # Date validation
    parsed_dates = {}

    for field in [
        "date_of_birth",
        "date_of_issue",
        "date_of_expiry"
    ]:

        value = fields.get(field)

        if value:
            parsed_date = parse_passport_date(value)

            if parsed_date:
                parsed_dates[field] = parsed_date
            else:
                errors.append(f"Invalid date format: {field}")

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
        "valid": not errors,
        "errors": errors
    }


def compare_passport_with_mrz(fields: dict, mrz: dict):

    if not mrz.get("mrz_found"):
        return {
            "compared": False,
            "valid": False,
            "message": "MRZ information is unavailable.",
            "matches": {},
            "mismatches": {}
        }

    def normalize(value):
        return str(value or "").strip().upper()

    comparisons = {
        "passport_number": (
            normalize(fields.get("passport_number")),
            normalize(mrz.get("passport_number")).rstrip("<")
        ),
        "nationality": (
            normalize(fields.get("nationality")),
            normalize(mrz.get("nationality"))
        ),
        "gender": (
            normalize(fields.get("gender")),
            normalize(mrz.get("gender"))
        )
    }

    for field, mrz_field in [
        ("date_of_birth", "date_of_birth"),
        ("date_of_expiry", "expiry_date")
    ]:

        normal_date = parse_passport_date(fields.get(field))

        comparisons[field] = (
            normal_date.strftime("%y%m%d")
            if normal_date else "",
            normalize(mrz.get(mrz_field))
        )

    matches = {}
    mismatches = {}

    for field, (normal_value, mrz_value) in comparisons.items():

        if normal_value and mrz_value and normal_value == mrz_value:

            matches[field] = normal_value

        else:

            mismatches[field] = {
                "passport_value": normal_value or None,
                "mrz_value": mrz_value or None
            }

    return {
        "compared": True,
        "valid": len(matches) == len(comparisons),
        "matches": matches,
        "mismatches": mismatches
    }
