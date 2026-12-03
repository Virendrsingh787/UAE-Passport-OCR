"""
UAE Passport Extraction API

Run from the project root:
    uvicorn api.main:app --reload

Endpoints:
    GET  /api/health    -> {"status": "ok"}
    POST /api/extract   -> multipart upload (field name: "file"), returns JSON
    GET  /              -> the web frontend (api/static/index.html)
    GET  /docs          -> interactive API documentation (Swagger UI)
"""

import json
import logging
import sys
import tempfile
import time
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles


# ==========================================
# PROJECT IMPORTS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.ingestion.file_validator import validate_file
from src.extraction.passport_pipeline import process_passport


# ==========================================
# CONFIGURATION
# ==========================================

STATIC_DIR = Path(__file__).resolve().parent / "static"
ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".docx"}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB

logger = logging.getLogger("passport-api")

app = FastAPI(
    title="UAE Passport Extraction API",
    description="Extracts passport fields, reads the MRZ and cross-validates them.",
    version="1.0.0",
)


# ==========================================
# ROUTES
# ==========================================

@app.get("/api/health")
def health():
    return {"status": "ok"}


# A plain `def` (not `async def`) makes FastAPI run this in a worker thread,
# so the slow OCR pipeline does not block other requests.
@app.post("/api/extract")
def extract(file: UploadFile = File(...)):
    filename = file.filename or "upload"
    suffix = Path(filename).suffix.lower()

    # 1. Cheap checks first
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type '{suffix}'. "
                   f"Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}.",
        )

    file_bytes = file.file.read(MAX_UPLOAD_BYTES + 1)

    if not file_bytes:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    if len(file_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File is too large. Maximum size is {MAX_UPLOAD_BYTES // (1024 * 1024)} MB.",
        )

    # 2. Your existing file validation (any failure here is a client error)
    try:
        validate_file(filename, file_bytes)
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error))

    # 3. Run the pipeline on a temporary copy, and always delete it
    start = time.perf_counter()
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            temp_file.write(file_bytes)
            temp_path = Path(temp_file.name)

        pipeline_result = process_passport(str(temp_path))

    except Exception:
        logger.exception("Passport pipeline failed")
        raise HTTPException(
            status_code=500,
            detail="The document could not be processed. "
                   "Try a clearer, uncropped image of the photo page.",
        )
    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()

    result = {
        "passport_data": pipeline_result["passport_fields"],
        "field_validation": pipeline_result["field_validation"],
        "mrz_data": pipeline_result["mrz_data"],
        "mrz_validation": pipeline_result["mrz_validation"],
        "mrz_comparison": pipeline_result["mrz_comparison"],
    }

    # Make sure everything is JSON-safe (dates, numpy types, etc. become strings)
    result = json.loads(json.dumps(result, default=str))
    result["processing_time"] = round(time.perf_counter() - start, 2)
    return result


# ==========================================
# FRONTEND (must be mounted last)
# ==========================================

app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="web")
