"""
upload_service.py

Extract normalized text from an uploaded image or PDF file. Shared by
the /scan/file and /chat endpoints so both run the same extraction
logic.
"""

import shutil
import uuid
from pathlib import Path

from app.services.preprocessing.file_detector import detect_file_type


class UnsupportedFileTypeError(Exception):
    """Raised when an upload is neither an image nor a PDF."""


class ExtractionFailedError(Exception):
    """Raised when text could not be extracted from an uploaded file."""


def extract_uploaded_file(file, upload_dir: Path) -> dict:
    """
    Save an upload to disk, run the preprocessing pipeline, and clean
    up the temporary file.

    Returns an extraction dict:
        {
            "extracted_text": str,
            "source_type": "image" | "pdf",
            "success": bool,
            ...preprocessing metadata...
        }
    """

    file_type = detect_file_type(file.filename, file.content_type)

    if file_type == "unsupported":
        raise UnsupportedFileTypeError(
            "Unsupported file type. Upload an image or PDF."
        )

    upload_dir.mkdir(parents=True, exist_ok=True)

    destination = upload_dir / (
        f"{uuid.uuid4().hex}_{Path(file.filename or 'upload').name}"
    )

    try:
        with destination.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        from app.services.preprocessing.preprocessing_pipeline import (
            preprocess_document,
        )

        preprocessing_result = preprocess_document(str(destination))

    finally:
        destination.unlink(missing_ok=True)

    extraction = {
        "extracted_text": preprocessing_result.extracted_text,
        "source_type": preprocessing_result.source_type,
        "success": preprocessing_result.success,
    }
    extraction.update(preprocessing_result.metadata)

    return extraction
