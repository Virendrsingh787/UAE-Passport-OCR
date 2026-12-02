
from pathlib import Path
from io import BytesIO
import zipfile


# Maximum upload size: 10 MB
MAX_FILE_SIZE = 10 * 1024 * 1024


# Supported file extensions
SUPPORTED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".pdf",
    ".doc",
    ".docx"
}


def validate_file(file_name: str, file_content: bytes) -> dict:
    """
    Validate uploaded passport document.

    Checks:
    1. File name and extension
    2. Empty file
    3. File size
    4. Actual file signature
    """

    # Check filename
    if not file_name or Path(file_name).name != file_name:
        raise ValueError("Invalid file name.")

    # Check empty file
    if not file_content:
        raise ValueError("Uploaded file is empty.")

    # Check file size
    if len(file_content) > MAX_FILE_SIZE:
        raise ValueError("File size exceeds 10 MB limit.")

    # Check extension
    extension = Path(file_name).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError("Unsupported file format.")

    # Check actual file content
    if extension in {".jpg", ".jpeg"}:
        valid = file_content.startswith(b"\xff\xd8\xff")

    elif extension == ".png":
        valid = file_content.startswith(
            b"\x89PNG\r\n\x1a\n"
        )

    elif extension == ".pdf":
        valid = file_content.startswith(b"%PDF-")

    elif extension == ".doc":
        valid = file_content.startswith(
            bytes.fromhex("D0CF11E0A1B11AE1")
        )

    elif extension == ".docx":
        valid = zipfile.is_zipfile(
            BytesIO(file_content)
        )

        if valid:
            with zipfile.ZipFile(BytesIO(file_content)) as doc:
                valid = (
                    "[Content_Types].xml" in doc.namelist()
                    and "word/document.xml" in doc.namelist()
                )

    else:
        valid = False

    if not valid:
        raise ValueError(
            "File content does not match its extension."
        )

    return {
        "valid": True,
        "file_name": file_name,
        "extension": extension,
        "file_size_kb": round(len(file_content) / 1024, 2),
        "message": "File validation successful."
    }
