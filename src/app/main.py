
from fastapi import FastAPI, UploadFile, File, HTTPException
from pathlib import Path
import shutil

from src.ingestion.file_validator import validate_file
from src.extraction.passport_pipeline import process_passport

app = FastAPI(
    title="UAE Passport OCR API",
    description="Passport information extraction and validation system",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "UAE Passport OCR API is running",
        "status": "success"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/upload")
async def upload_passport(file: UploadFile = File(...)):
    upload_dir = Path("data/input")
    upload_dir.mkdir(parents=True, exist_ok=True)

    file_path = upload_dir / Path(file.filename).name

    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        validate_file(file.filename, file_path.read_bytes())
        result = process_passport(str(file_path))

        return {
            "status": "success",
            "filename": file.filename,
            "passport_data": result["structured_data"],
            "field_validation": result["field_validation"],
            "mrz_data": result["mrz_data"],
            "mrz_validation": result["mrz_validation"],
            "mrz_comparison": result["mrz_comparison"]
        }

    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error))

    finally:
        await file.close()
