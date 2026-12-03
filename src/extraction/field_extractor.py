
import re


def extract_passport_fields(text: str) -> dict:
    """Extract passport fields from OCR text."""

    fields = {}

    # 1. Normalize OCR output
    lines = [
        re.sub(r"\s+", " ", line).strip()
        for line in text.splitlines()
        if line.strip()
    ]

    clean_text = "\n".join(lines)

    # 2. Document type
    if "PASSPORT" in clean_text.upper():
        fields["document_type"] = "PASSPORT"

    # 3. Name extraction with OCR noise filtering
    for index, line in enumerate(lines):

        if re.fullmatch(
            r"\s*/?\s*(?:Full\s+Name|Name)\s*[/:\-]?\s*",
            line,
            re.IGNORECASE
        ):

            for candidate in lines[index + 1:index + 5]:

                candidate = candidate.strip()

                # Stop at the next field label
                if re.search(
                    r"\b(?:Nationality|Date|Gender|Sex|Passport)\b",
                    candidate,
                    re.IGNORECASE
                ):
                    break

                # Accept plausible multi-word English names
                if re.fullmatch(
                    r"[A-Za-z]+(?:[ '\-]+[A-Za-z]+)+",
                    candidate
                ):
                    fields["name"] = candidate.upper()
                    break

            break

    # 4. Passport number
    
    # 4. Passport number extraction
    # Support alphanumeric passport numbers

    passport_pattern = (
        r"(?=[A-Z0-9]*\d)[A-Z0-9]{6,9}"
    )

    # First search near the passport number label
    for index, line in enumerate(lines):

        if re.search(
            r"Passport\s*(?:No\.?|Number)",
            line,
            re.IGNORECASE
        ):

            for candidate in lines[index + 1:index + 6]:

                candidate = candidate.strip().upper()

                if re.fullmatch(
                    passport_pattern,
                    candidate
                ):
                    fields["passport_number"] = candidate
                    break

            if "passport_number" in fields:
                break

    # Fallback for existing UAE passport layouts
    if "passport_number" not in fields:

        passport_match = re.search(
            r"\b[A-Z]\d{7,9}\b",
            clean_text,
            re.IGNORECASE
        )

        if passport_match:
            fields["passport_number"] = (
                passport_match.group(0).upper()
            )


    # 5. Nationality code
    country_code_match = re.search(
        r"Country\s+Code(.*?)(?:Name\s*/|Name\b)",
        clean_text,
        re.IGNORECASE | re.DOTALL
    )

    if country_code_match:

        code_match = re.search(
            r"\b[A-Z]{3}\b",
            country_code_match.group(1),
            re.IGNORECASE
        )

        if code_match:
            fields["nationality"] = (
                code_match.group(0).upper()
            )

    # 6. Date extraction
    dates = re.findall(
        r"\b\d{1,2}\s+[A-Z]{3}\s+\d{4}\b",
        clean_text,
        re.IGNORECASE
    )

    if len(dates) >= 1:
        fields["date_of_birth"] = dates[0].upper()

    if len(dates) >= 2:
        fields["date_of_issue"] = dates[1].upper()

    if len(dates) >= 3:
        fields["date_of_expiry"] = dates[2].upper()

    # 7. Gender extraction
    gender_match = re.search(
        r"(?m)^\s*([MFX])\s*$",
        clean_text,
        re.IGNORECASE
    )

    if gender_match:
        fields["gender"] = (
            gender_match.group(1).upper()
        )

    # 8. Helper function for location fields
    def extract_location(label_pattern):

        for index, line in enumerate(lines):

            if re.fullmatch(
                label_pattern,
                line,
                re.IGNORECASE
            ):

                for candidate in lines[index + 1:index + 7]:

                    candidate = candidate.strip(" /:-")

                    # Stop at another field label
                    if re.search(
                        r"\b(?:Date|Nationality|Gender|Sex|"
                        r"Passport|Issuing Authority|Place of Birth)\b",
                        candidate,
                        re.IGNORECASE
                    ):
                        break

                    # Ignore standalone gender values
                    if candidate.upper() in {"M", "F", "X"}:
                        continue

                    # Ignore dates, numbers and OCR symbols
                    if not re.fullmatch(
                        r"[A-Z][A-Z '\-]{2,}",
                        candidate
                    ):
                        continue

                    return candidate.upper()

        return None

    # 9. Place of birth
    place_of_birth = extract_location(
        r"\s*/?\s*Place\s+of\s+Birth\s*[/:\-]?\s*"
    )

    if place_of_birth:
        fields["place_of_birth"] = place_of_birth

    # 10. Issuing authority
    issuing_authority = extract_location(
        r"\s*/?\s*Issuing\s+Authority\s*[/:\-]?\s*"
    )

    if issuing_authority:
        fields["issuing_authority"] = issuing_authority

    return fields
