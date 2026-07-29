from pydantic import BaseModel


class QRResult(BaseModel):
    decoded_text: str
    qr_detected: bool
    qr_count: int