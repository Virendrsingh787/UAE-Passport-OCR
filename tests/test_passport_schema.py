from src.schemas.passport_schema import PassportSchema

passport = PassportSchema(
    document_type="PASSPORT",
    name="JOHN SMITH",
    passport_number="A1234567",
    nationality="UAE",
    date_of_birth="15-05-1995",
    gender="M",
    place_of_birth="DUBAI",
    date_of_issue="10-01-2024",
    date_of_expiry="10-01-2034"
)

print("\nStructured Passport Data:")
print(passport.model_dump())

assert passport.name == "JOHN SMITH"
assert passport.nationality == "UAE"

print("\nPassport schema test passed!")