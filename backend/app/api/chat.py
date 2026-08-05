from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, UploadFile

from app.schemas.chat_schema import ChatResponse
from app.security.text_extractor import extract_text
from app.services.audit_service import record_security_event
from app.services.chat_service import ChatService
from app.services.preprocessing.upload_service import (
    ExtractionFailedError,
    UnsupportedFileTypeError,
    extract_uploaded_file,
)

router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)

UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"

_chat_service: ChatService | None = None


def get_chat_service() -> ChatService:
    """
    Lazily construct the chat service.

    The service chain (ChatService -> SecureLLMService -> LLMService)
    requires a GEMINI_API_KEY. Constructing it only when the endpoint
    is called keeps importing this module safe in test environments
    that do not have a real API key.
    """

    global _chat_service

    if _chat_service is None:
        _chat_service = ChatService()

    return _chat_service


@router.post("", response_model=ChatResponse)
def chat(
    background_tasks: BackgroundTasks,
    user_query: str = Form(...),
    file: UploadFile | None = File(None),
    ocr_text: str | None = Form(None),
    confirmed: bool = Form(False),
):

    try:

        if file is not None and file.filename:
            extraction = extract_uploaded_file(file, UPLOAD_DIR)
            extracted_text = extraction["extracted_text"]
            source_type = extraction["source_type"]
            source_name = file.filename

        elif ocr_text and ocr_text.strip():
            extraction = extract_text(ocr_text)
            extracted_text = extraction["extracted_text"]
            source_type = "text"
            source_name = "ocr_text"

        else:
            raise HTTPException(
                status_code=422,
                detail="Provide an uploaded file or ocr_text to analyze.",
            )

        result = get_chat_service().process_chat(
            user_query=user_query,
            extracted_text=extracted_text,
            source_type=source_type,
            extraction=extraction,
            confirmed=confirmed,
        )

        background_tasks.add_task(
            record_security_event,
            result.security_report,
            event_type="chat",
            source_name=source_name,
            user_query=user_query,
            response=result.response,
        )

        return result

    except (UnsupportedFileTypeError, ExtractionFailedError) as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        )

    except RuntimeError as exc:

        raise HTTPException(
            status_code=503,
            detail=str(exc),
        )
