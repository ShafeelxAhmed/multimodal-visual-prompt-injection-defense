from fastapi import APIRouter, HTTPException
from app.services.chat_service import ChatService
chat_service = ChatService()
from app.schemas.chat_schema import (
    ChatRequest,
    ChatResponse,
)
from app.services.secure_llm_service import (
    SecureLLMService,
)

router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)

secure_llm = SecureLLMService()


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest):

    try:

        response = chat_service.process_chat(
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