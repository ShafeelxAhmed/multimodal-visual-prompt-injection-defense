from app.services.preprocessing.upload_service import (
    ExtractionFailedError,
    UnsupportedFileTypeError,
    extract_uploaded_file,
)

__all__ = [
    "ExtractionFailedError",
    "UnsupportedFileTypeError",
    "extract_text",
    "extract_uploaded_file",
]


def extract_text(input_text: str) -> dict:
    return {
        "extracted_text": input_text,
        "source_type": "text",
        "status": "pass_through",
    }
