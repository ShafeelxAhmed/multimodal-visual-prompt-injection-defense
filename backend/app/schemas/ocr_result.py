from pydantic import BaseModel


class OCRResult(BaseModel):
    extracted_text: str
    confidence: float
    lines_detected: int
    success: bool