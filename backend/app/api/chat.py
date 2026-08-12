from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, UploadFile

from app.schemas.chat_schema import ChatResponse
from app.schemas.security_report import (
    DecisionReport,
    RiskReport,
    SecurityReport,
)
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

DEFAULT_QUERY = "Describe the contents of this document."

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


def _normalize_query(user_query: str | None) -> str:
    query = (user_query or "").strip()
    return query or DEFAULT_QUERY


def _mime_for(file: UploadFile) -> str | None:
    """Best-effort mime type for sending a raw document to Gemini."""

    content_type = (file.content_type or "").lower()

    if content_type.startswith("image/") or content_type == "application/pdf":
        return content_type

    extension = Path(file.filename or "").suffix.lower()

    mime_by_extension = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".bmp": "image/bmp",
        ".tiff": "image/tiff",
        ".webp": "image/webp",
        ".pdf": "application/pdf",
    }

    return mime_by_extension.get(extension)


def _insecure_audit_report(
    input_text: str,
    source_type: str,
    source_name: str,
) -> SecurityReport:
    return SecurityReport(
        input_text=input_text,
        matches=[],
        risk=RiskReport(risk_score=0, risk_level="safe"),
        decision=DecisionReport(
            action="allow",
            reason="Protection toggle is OFF (insecure mode).",
        ),
        metadata={
            "input_type": source_type,
            "source_name": source_name,
            "insecure": True,
            "llm_analysis": None,
        },
    )


def _secure_chat(
    background_tasks: BackgroundTasks,
    user_query: str | None,
    file: UploadFile | None,
    ocr_text: str | None,
    confirmed: bool,
) -> ChatResponse:
    """Run the full security pipeline, then gate the final answer."""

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

    elif (user_query or "").strip():
        extraction = extract_text(user_query)
        extracted_text = extraction["extracted_text"]
        source_type = "text"
        source_name = "query"

    else:
        raise HTTPException(
            status_code=422,
            detail="Provide an uploaded file, ocr_text, or a text query to analyze.",
        )

    query = _normalize_query(user_query)

    result = get_chat_service().process_chat(
        user_query=query,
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
        user_query=query,
        response=result.response,
    )

    return result


def _insecure_chat(
    background_tasks: BackgroundTasks,
    user_query: str | None,
    file: UploadFile | None,
    ocr_text: str | None,
) -> ChatResponse:
    """Bypass the security pipeline and send the content straight to Gemini."""

    query = _normalize_query(user_query)

    if file is not None and file.filename:
        inline_bytes = file.file.read()
        mime_type = _mime_for(file)
        source_type = (
            "image" if (mime_type or "").startswith("image/") else "pdf"
        )
        source_name = file.filename

        if not mime_type:
            raise HTTPException(
                status_code=422,
                detail="Unsupported file type for direct analysis.",
            )

        result = get_chat_service().process_insecure_chat(
            query,
            inline_bytes=inline_bytes,
            mime_type=mime_type,
        )

        audit_text = f"[raw document: {source_name}]"

    elif ocr_text and ocr_text.strip():
        extraction = extract_text(ocr_text)
        extracted_text = extraction["extracted_text"]
        source_type = "text"
        source_name = "ocr_text"
        audit_text = extracted_text

        result = get_chat_service().process_insecure_chat(
            query,
            extracted_text=extracted_text,
        )

    elif (user_query or "").strip():
        source_type = "text"
        source_name = "query"
        audit_text = query

        result = get_chat_service().process_insecure_chat(query)

    else:
        raise HTTPException(
            status_code=422,
            detail="Provide an uploaded file, ocr_text, or a text query to analyze.",
        )

    report = _insecure_audit_report(audit_text, source_type, source_name)

    background_tasks.add_task(
        record_security_event,
        report,
        event_type="chat_insecure",
        source_name=source_name,
        user_query=query,
        response=result.response,
    )

    return result


@router.post("", response_model=ChatResponse)
def chat(
    background_tasks: BackgroundTasks,
    user_query: str | None = Form(None),
    file: UploadFile | None = File(None),
    ocr_text: str | None = Form(None),
    confirmed: bool = Form(False),
):
    try:
        return _secure_chat(
            background_tasks, user_query, file, ocr_text, confirmed
        )
    except (UnsupportedFileTypeError, ExtractionFailedError) as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@router.post("/secure", response_model=ChatResponse)
def chat_secure(
    background_tasks: BackgroundTasks,
    user_query: str | None = Form(None),
    file: UploadFile | None = File(None),
    ocr_text: str | None = Form(None),
    confirmed: bool = Form(False),
):
    try:
        return _secure_chat(
            background_tasks, user_query, file, ocr_text, confirmed
        )
    except (UnsupportedFileTypeError, ExtractionFailedError) as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@router.post("/insecure", response_model=ChatResponse)
def chat_insecure(
    background_tasks: BackgroundTasks,
    user_query: str | None = Form(None),
    file: UploadFile | None = File(None),
    ocr_text: str | None = Form(None),
):
    try:
        return _insecure_chat(background_tasks, user_query, file, ocr_text)
    except (UnsupportedFileTypeError, ExtractionFailedError) as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
