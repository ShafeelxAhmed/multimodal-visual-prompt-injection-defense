from pydantic import BaseModel

from app.schemas.security_report import SecurityReport


class ChatRequest(BaseModel):
    """
    Legacy JSON request shape.

    The /chat endpoint now accepts multipart form data (user_query,
    optional file, optional ocr_text, confirmed) so the frontend can
    upload images/PDFs directly. This model is kept for compatibility.
    """

    user_query: str
    ocr_text: str = ""
    confirmed: bool = False


class ChatResponse(BaseModel):
    """
    Response returned to the frontend.

    When an input is blocked the response is a refusal and no LLM call
    is made. When an input is flagged for review the response asks the
    user to confirm before the final LLM generates an answer.
    """

    response: str
    decision: str = "allow"
    needs_confirmation: bool = False
    blocked: bool = False
    security_report: SecurityReport | None = None
