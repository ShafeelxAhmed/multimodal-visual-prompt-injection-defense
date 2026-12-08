from pydantic import BaseModel


class PDFResult(BaseModel):
    extracted_text: str
    pages_processed: int
    digital_pages: int
    ocr_pages: int
    success: bool