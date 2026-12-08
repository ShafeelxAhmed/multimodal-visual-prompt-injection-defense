from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, File, HTTPException, UploadFile

from app.schemas.scan_schema import TextScanRequest
from app.schemas.security_report import SecurityReport
from app.security.security_pipeline import analyze_security
from app.services.audit_service import record_security_event
from app.services.preprocessing.upload_service import (
    ExtractionFailedError,
    UnsupportedFileTypeError,
    extract_uploaded_file,
)

router = APIRouter(
    prefix="/scan",
    tags=["Scan"]
)

UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"


@router.post("/text", response_model=SecurityReport)
def scan_text_endpoint(
    request: TextScanRequest,
    background_tasks: BackgroundTasks,
):
    report = analyze_security(request.input_text)

    background_tasks.add_task(
        record_security_event,
        report,
        event_type="scan_text",
        source_name="text",
    )

    return report


@router.post("/file", response_model=SecurityReport)
def scan_file_endpoint(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
):
    """
    Extract text from an uploaded image or PDF and run the full
    security pipeline on it.
    """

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
            detail="No text could be extracted from the file.",
        )

    report = analyze_security(
        extracted_text,
        source_type=extraction["source_type"],
        extraction=extraction,
    )

    background_tasks.add_task(
        record_security_event,
        report,
        event_type="scan_file",
        source_name=file.filename,
    )

    return report
