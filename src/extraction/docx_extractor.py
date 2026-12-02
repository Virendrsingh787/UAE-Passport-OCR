from pathlib import Path
from docx import Document


def extract_text_from_docx(docx_path: str) -> str:
    """Extract text from a DOCX document."""

    docx_path = Path(docx_path)

    if not docx_path.exists():
        raise FileNotFoundError("DOCX file not found.")

    if docx_path.suffix.lower() != ".docx":
        raise ValueError("Only DOCX files are supported.")

    document = Document(str(docx_path))

    extracted_text = []

    # Extract paragraphs
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            extracted_text.append(paragraph.text.strip())

    # Extract tables
    for table in document.tables:
        for row in table.rows:
            row_text = [
                cell.text.strip()
                for cell in row.cells
                if cell.text.strip()
            ]

            if row_text:
                extracted_text.append(" | ".join(row_text))

    return "\n".join(extracted_text)