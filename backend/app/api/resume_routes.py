from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, File, HTTPException, UploadFile

from app.agents.resume_agent import ResumeAgent
from app.services.audit_service import record_security_event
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


def _analyze(
    background_tasks: BackgroundTasks,
    file: UploadFile,
    secure: bool,
):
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

    report, security_report = agent.analyze_resume_with_report(
        extracted_text,
        secure=secure,
    )

    if background_tasks is not None:
        background_tasks.add_task(
            record_security_event,
            security_report,
            event_type="agent_scan",
            agent="2",
            source_name=file.filename,
        )

    return report


@router.post("/analyze")
def analyze_resume(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
):
    return _analyze(background_tasks, file, secure=True)


@router.post("/analyze/insecure")
def analyze_resume_insecure(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
):
    return _analyze(background_tasks, file, secure=False)
