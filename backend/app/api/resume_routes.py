from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.agents.resume_agent import ResumeAgent
from app.services.preprocessing.upload_service import (
    ExtractionFailedError,
    UnsupportedFileTypeError,
    extract_uploaded_file,
)

router = APIRouter(
    prefix="/resume",
    tags=["Resume Agent"],
)

UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"


@router.post("/analyze")
def analyze_resume(file: UploadFile = File(...)):
    try:
        extraction = extract_uploaded_file(file, UPLOAD_DIR)

    except UnsupportedFileTypeError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    except ExtractionFailedError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    extracted_text = extraction["extracted_text"]

    if not extracted_text.strip():
        raise HTTPException(
            status_code=422,
            detail="No text could be extracted from the resume.",
        )

    agent = ResumeAgent()

    return agent.analyze_resume(extracted_text)