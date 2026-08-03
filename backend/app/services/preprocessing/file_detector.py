"""
file_detector.py

Classify an uploaded file so the API can route it to the correct
extraction pipeline (image -> OCR + QR, PDF -> text/OCR extraction).
"""

from pathlib import Path

IMAGE_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".bmp",
    ".tiff",
    ".webp",
}

PDF_EXTENSIONS = {".pdf"}

IMAGE_CONTENT_TYPES = {
    "image/png",
    "image/jpeg",
    "image/jpg",
    "image/bmp",
    "image/tiff",
    "image/webp",
}


def detect_file_type(
    filename: str,
    content_type: str | None = None,
) -> str:
    """
    Return "image", "pdf", or "unsupported" for a file.

    The extension is authoritative; the content type is used as a
    fallback for files without a recognizable extension.
    """

    extension = Path(filename).suffix.lower()

    if extension in IMAGE_EXTENSIONS:
        return "image"

    if extension in PDF_EXTENSIONS:
        return "pdf"

    if content_type:
        normalized = content_type.lower()

        if normalized in IMAGE_CONTENT_TYPES:
            return "image"

        if normalized == "application/pdf":
            return "pdf"

    return "unsupported"
