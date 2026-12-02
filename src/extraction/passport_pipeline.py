
from src.extraction.document_extractor import extract_document_text
from src.extraction.field_extractor import extract_passport_fields
from src.extraction.mrz_extractor import extract_mrz

from src.validation.field_validation import (
    validate_passport_fields,
    compare_passport_with_mrz
)

from src.validation.mrz_validation import validate_td3_mrz
from src.schemas.passport_schema import PassportSchema


def process_passport(file_path: str) -> dict:
    """Complete passport extraction and validation pipeline."""

    # 1. Extract text from uploaded document
    text = extract_document_text(file_path)

    # 2. Extract passport fields
    fields = extract_passport_fields(text)

    # 3. Convert fields into structured Pydantic data
    structured_passport = PassportSchema(**fields)

    # 4. Extract MRZ information
    mrz = extract_mrz(text)

    # 5. Validate passport fields
    field_validation = validate_passport_fields(fields)

    # 6. Validate MRZ check digits
    mrz_validation = None

    if mrz["mrz_found"]:
        mrz_validation = validate_td3_mrz(
            mrz["line1"],
            mrz["line2"]
        )

    # 7. Compare passport fields with MRZ information
    mrz_comparison = compare_passport_with_mrz(
        fields,
        mrz
    )

    # 8. Return complete results
    return {
        "extracted_text": text,
        "passport_fields": fields,
        "structured_data": structured_passport.model_dump(),
        "mrz_data": mrz,
        "field_validation": field_validation,
        "mrz_validation": mrz_validation,
        "mrz_comparison": mrz_comparison
    }
