
from src.extraction.document_extractor import extract_document_text
from src.extraction.field_extractor import extract_passport_fields
from src.extraction.mrz_extractor import extract_mrz
from src.extraction.mrz_ocr import recognize_mrz

from src.validation.field_validation import (
    validate_passport_fields,
    compare_passport_with_mrz
)

from src.validation.mrz_validation import validate_td3_mrz
from src.schemas.passport_schema import PassportSchema


def process_passport(file_path: str) -> dict:

    # 1. Extract document text
    text = extract_document_text(file_path)

    # 2. Extract passport fields
    fields = extract_passport_fields(text)

    # 3. Create structured data
    structured_passport = PassportSchema(**fields)

    # 4. Extract MRZ
    mrz = extract_mrz(text)

    mrz_validation = None

    if mrz.get("mrz_found"):
        try:
            mrz_validation = validate_td3_mrz(
                mrz["line1"],
                mrz["line2"]
            )
        except ValueError:
            mrz_validation = {"valid": False, "checks": {}}

    # 5. MRZ fallback if normal recognition fails
    if not mrz.get("mrz_found") or not (
        mrz_validation and mrz_validation.get("valid")
    ):

        fallback_mrz = recognize_mrz(file_path)

        if fallback_mrz.get("mrz_found"):

            mrz = fallback_mrz

            mrz_validation = validate_td3_mrz(
                mrz["line1"],
                mrz["line2"]
            )

    # 6. Validate passport fields
    field_validation = validate_passport_fields(fields)

    # 7. Compare passport and MRZ
    mrz_comparison = compare_passport_with_mrz(
        fields,
        mrz
    )

    if mrz_comparison.get("compared"):
        mrz_comparison["valid"] = (
            mrz_comparison["valid"]
            and bool(
                mrz_validation
                and mrz_validation.get("valid")
            )
        )

    # 8. Return final output
    return {
        "extracted_text": text,
        "passport_fields": fields,
        "structured_data": structured_passport.model_dump(),
        "mrz_data": mrz,
        "field_validation": field_validation,
        "mrz_validation": mrz_validation,
        "mrz_comparison": mrz_comparison
    }
