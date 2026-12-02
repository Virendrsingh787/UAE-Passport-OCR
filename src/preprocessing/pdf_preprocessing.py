
import pymupdf
from pathlib import Path


def process_pdf(pdf_path: str):
    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError("PDF file not found.")

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    extracted_pages = []

    with pymupdf.open(pdf_path) as pdf:

        if pdf.page_count == 0:
            raise ValueError("PDF contains no pages.")

        if pdf.page_count > 20:
            raise ValueError("PDF exceeds 20-page limit.")

        for page_number, page in enumerate(pdf):

            text = page.get_text("text").strip()

            if len(text) >= 20:
                extracted_pages.append({
                    "page": page_number + 1,
                    "type": "text",
                    "content": text
                })

            else:
                pix = page.get_pixmap(
                    matrix=pymupdf.Matrix(2, 2),
                    alpha=False
                )

                image_bytes = pix.tobytes("png")

                extracted_pages.append({
                    "page": page_number + 1,
                    "type": "image",
                    "content": image_bytes
                })

    return extracted_pages
