
def calculate_check_digit(value: str) -> str:
    """Calculate ICAO MRZ check digit."""

    weights = [7, 3, 1]
    total = 0

    for index, char in enumerate(value):
        if char.isdigit():
            char_value = int(char)
        elif char.isalpha():
            char_value = ord(char) - ord("A") + 10
        elif char == "<":
            char_value = 0
        else:
            raise ValueError(f"Invalid MRZ character: {char}")

        total += char_value * weights[index % 3]

    return str(total % 10)


def validate_check_digit(value: str, check_digit: str) -> bool:
    """Compare calculated and provided check digits."""

    return calculate_check_digit(value) == check_digit


def validate_td3_mrz(line1: str, line2: str) -> dict:
    """Validate a two-line TD3 passport MRZ."""

    line1 = line1.strip().upper()
    line2 = line2.strip().upper()

    if len(line1) != 44 or len(line2) != 44:
        raise ValueError("TD3 MRZ must contain two lines of 44 characters.")

    if not line1.startswith("P"):
        raise ValueError("Invalid passport document code.")

    checks = {
        "passport_number": validate_check_digit(
            line2[0:9], line2[9]
        ),
        "date_of_birth": validate_check_digit(
            line2[13:19], line2[19]
        ),
        "expiry_date": validate_check_digit(
            line2[21:27], line2[27]
        ),
        "optional_data": validate_check_digit(
            line2[28:42], line2[42]
        ),
        "composite": validate_check_digit(
            line2[0:10] + line2[13:20] + line2[21:43],
            line2[43]
        )
    }

    return {
        "valid": all(checks.values()),
        "checks": checks
    }
