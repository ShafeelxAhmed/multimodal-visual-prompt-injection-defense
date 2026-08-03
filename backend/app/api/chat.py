from fastapi import APIRouter, HTTPException

from app.schemas.chat_schema import (
    ChatRequest,
    ChatResponse,
)
from app.services.chat_service import ChatService

router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)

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
def chat(request: ChatRequest):

    try:

        response = get_chat_service().process_chat(
            user_query=request.user_query,
            ocr_text=request.ocr_text,
        )

        return ChatResponse(
            response=response,
        )

    except RuntimeError as exc:

        raise HTTPException(
            status_code=503,
            detail=str(exc),
        )