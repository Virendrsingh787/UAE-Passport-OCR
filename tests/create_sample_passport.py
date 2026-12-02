
import pymupdf

pdf = pymupdf.open()
page = pdf.new_page()

passport_text = """
PASSPORT

Passport Number: A1234567
Name: JOHN SMITH
Nationality: ARE
Date of Birth: 15-05-1995
Gender: M
Place of Birth: DUBAI
Date of Issue: 10-01-2024
Date of Expiry: 10-01-2034
"""

page.insert_text(
    (50, 80),
    passport_text,
    fontsize=12
)

pdf.save("data/input/complete_passport.pdf")
pdf.close()

print("Complete sample passport PDF created!")
