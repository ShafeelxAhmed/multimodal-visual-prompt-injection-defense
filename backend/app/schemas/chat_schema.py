from pydantic import BaseModel


class ChatRequest(BaseModel):
    """
    Incoming request from the frontend.
    """

    user_query: str
    ocr_text: str


class ChatResponse(BaseModel):
    """
    Response returned to the frontend.
    """

    response: str