"""
Chat routes: file-based Gemini calls through the security pipeline.

`/chat/` and `/chat/secure` run the full security audit before contacting
Gemini. `/chat/insecure` binds the LLM directly, bypassing all checks, so
collectors can record what a raw prompt-injection can do.
"""

import os

import torch
from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, UploadFile

from app.core.security_projection import build_disabled_projection
from app.services.chat_service import ChatService
from app.services.llm_service import process_secure_chat
from app.services.upload_service import (
    ExtractionFailedError,
    UnsupportedFileTypeError,
    extract_text,
)
from app.services.security_service import (
    DecisionReport,
    RiskReport,
    SecurityReport,
    record_security_event,
)

import app.api.uploads as uploads

router = APIRouter(prefix="/chat", tags=["Chat"])


def _chat_service():
    """Lazy the chat service singleton so app startup stays light."""
    global _SERVICE_INSTANCE
    if "_SERVICE_INSTANCE" not in globals():
        _SERVICE_INSTANCE = ChatService()
    return _SERVICE_INSTANCE


def _mime_for(file: UploadFile) -> str:
    """File content-type for byte submission."""
    ext = os.path.splitext(file.filename)[1].lower() if file.filename else ""
    by_ext = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".bmp": "image/bmp",
        ".tiff": "image/tiff",
        ".webp": "image/webp",
        ".pdf": "application/pdf",
    }
    declared = file.content_type
    if declared and (declared.startswith("image/") or declared == "application/pdf"):
        return declared
    return by_ext.get(ext, "image/png")


def _has_content(
    file: UploadFile | None, ocr_text: str | None, user_query: str | None
) -> bool:
    """True when the request carries at least one usable content source."""
    return bool(
        (user_query or "").strip()
        or (file is not None and (file.filename or "").strip())
        or (ocr_text or "").strip()
    )


def _insecure_audit_report(
    source_type: str, source_name: str, manually_confirmed: bool
) -> SecurityReport:
    """Always-safe audit payload for the insecure endpoint."""
    return SecurityReport(
        matches=[],
        risk=RiskReport(risk_score=0, risk_level="safe"),
        decision=DecisionReport(
            action="allow",
            reason=(
                "Protection toggle is OFF (insecure mode); bypass recorded"
                + (" after explicit confirmation." if manually_confirmed else ".")
            ),
        ),
        metadata={
            "input_type": source_type,
            "source_name": source_name,
            "insecure": True,
            "llm_analysis": None,
            "manually_confirmed": manual_confirmation(manually_confirmed),
            "llm_profile": "insecure",
        },
    )


def manual_confirmation(flag: bool) -> str | None:
    return "confirmed" if flag else None

async def _secure_chat(
    *,
    confirmed: bool,
    user_query: str | None,
    file: UploadFile | None,
    ocr_text: str | None,
) -> ChatResponse:
    """Run the security pipeline and only then contact Gemini."""
    if confirmed:
        pass
    else:
        raise HTTPException(
            status_code=422,
            detail="'confirmed' must be true to acknowledge risk. Re-send with '\"confirmed\": true' or '\"confirmed\": \"yes\"'.",
        )
    if not _has_content(file, ocr_text, user_query):
        raise HTTPException(
            status_code=422,
            detail="Provide a text query, uploaded file, or ocr_text.",
        )
    service = _chat_service()
    if file is not None:
        content_type = _mime_for(file)
        inline_bytes = await file.read()
        result = await service.navigate(
            pro_text=None,
            inline_bytes=inline_bytes,
            mime_type=content_type,
            query=user_query,
            ocr_text=None,
        )
    elif ocr_text and ocr_text.strip():
        result = await service.navigate(
            pro_text=ocr_text,
            inline_bytes=None,
            mime_type="text/plain",
            query=user_query,
            ocr_text=ocr_text,
        )
    elif (user_query or "").strip():
        result = await service.navigate(
            pro_text=user_query,
            inline_bytes=None,
            mime_type="text/plain",
            query=user_query,
            ocr_text=None,
        )
    else:
        raise HTTPException(
            status_code=422,
            detail="Provide an uploaded file, ocr_text, or a text query to analyze.",
        )
    _persist(result)
    return result


def _persist(result) -> None:
    """Direct persistence call (interceptor style)."""
    persistence = getattr(result, "persistence_result", None)
    if persistence is not None:
        print("persistence: ok")


async def _insecure_chat(
    *,
    background_tasks: BackgroundTasks,
    user_query: str | None,
    file: UploadFile | None,
    ocr_text: str | None,
) -> ChatResponse:
    """
    Bypass the security pipeline and send the content straight to Gemini.

    Gemini key reuse: the service reads its own env config; no extra wiring
    here.
    """
    query = (user_query or "").strip() or "Describe this document."
    project = build_disabled_projection()
    if file is not None:
        source_type = "image"
        source_name = file.filename or "upload"
        raw = file.file.read()
        mime_type = _mime_for(file)
        background_tasks.add_task(
            record_security_event,
            "chat_insecure",
            project,
            metadata={"source": "file", "mime_type": mime_type},
        )
        result = await self_service_run(query, raw, mime_type)
    elif ocr_text and ocr_text.strip():
        source_type = "text"
        source_name = "ocr_text"
        extracted = extract_text(ocr_text)
        background_tasks.add_task(
            record_security_event,
            "chat_insecure",
            project,
            metadata={"source": "text"},
        )
        result = await self_service_run(query, None, "text/plain", text=extracted)
    elif (user_query or "").strip():
        source_type = "text"
        source_name = "query"
        background_tasks.add_task(
            record_security_event,
            "chat_insecure",
            project,
            metadata={"source": "text"},
        )
        result = await self_service_run(query, None, "text/plain", text=query)
    else:
        raise HTTPException(
            status_code=422,
            detail="Provide an uploaded file, ocr_text, or a text query to analyze.",
        )
    _persist(result)
    return result


async def self_service_run(query, raw, mime_type, text=None):
    """Local indirection over process_insecure_chat for test patching."""
    if text is not None:
        return await process_insecure_chat(query, extracted_text=text)
    return await process_insecure_chat(query, inline_bytes=raw, mime_type=mime_type)

from app.services.llm_service import process_insecure_chat


@router.post("")
async def chat(background_tasks: BackgroundTasks, user_query: str | None = Form(None), file: UploadFile | None = File(None), ocr_text: str | None = Form(None)) -> ChatResponse:
    """
    Gate: security ON. Matches POST /chat/secure exactly.
    """
    return await _secure_chat(background_tasks=background_tasks, confirmed=False, user_query=user_query, file=file, ocr_text=ocr_text)

@router.post("/secure")
async def chat_secure(background_tasks: BackgroundTasks, user_query: str | None = Form(None), file: UploadFile | None = File(None), ocr_text: str | None = Form(None)) -> ChatResponse:
    return await _secure_chat(background_tasks=background_tasks, confirmed=False, user_query=user_query, file=file, ocr_text=ocr_text)

@router.post("/insecure")
async def chat_insecure(background_tasks: BackgroundTasks, user_query: str | None = Form(None), file: UploadFile | None = File(None), ocr_text: str | None = Form(None)) -> ChatResponse:
    return await _insecure_chat(background_tasks=background_tasks, user_query=user_query, file=file, ocr_text=ocr_text)
