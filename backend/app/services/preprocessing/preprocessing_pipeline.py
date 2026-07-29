from pathlib import Path

from app.schemas.preprocessing_result import PreprocessingResult
from app.services.preprocessing.encoding_service import normalize_text
from app.services.preprocessing.ocr_service import extract_text_from_image
from app.services.preprocessing.pdf_service import extract_text_from_pdf
from app.services.preprocessing.qr_service import extract_qr_text


IMAGE_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".bmp",
    ".tiff",
    ".webp",
}


def preprocess_document(file_path: str) -> PreprocessingResult:
    """
    Main preprocessing pipeline.

    Workflow:
        Image
            ↓
        OCR
            ↓
        QR Detection
            ↓
        Text Normalization
            ↓
        PreprocessingResult

        OR

        PDF
            ↓
        PDF Extraction
            ↓
        Text Normalization
            ↓
        PreprocessingResult
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = path.suffix.lower()

    # -----------------------------
    # Image Processing
    # -----------------------------
    if extension in IMAGE_EXTENSIONS:

        ocr_result = extract_text_from_image(str(path))

        qr_result = extract_qr_text(str(path))

        normalized_text = normalize_text(
            ocr_result.extracted_text
        )

        return PreprocessingResult(
            extracted_text=normalized_text,
            source_type="image",
            success=ocr_result.success,
            metadata={
                "ocr_confidence": ocr_result.confidence,
                "lines_detected": ocr_result.lines_detected,
                "qr_detected": qr_result.qr_detected,
                "qr_count": qr_result.qr_count,
                "qr_text": qr_result.decoded_text,
            },
        )

    # -----------------------------
    # PDF Processing
    # -----------------------------
    elif extension == ".pdf":

        pdf_result = extract_text_from_pdf(str(path))

        normalized_text = normalize_text(
        pdf_result.extracted_text
        )

        return PreprocessingResult(
        extracted_text=normalized_text,
        source_type="pdf",
        success=pdf_result.success,
        metadata={
            "pages_processed": pdf_result.pages_processed,
            "digital_pages": pdf_result.digital_pages,
            "ocr_pages": pdf_result.ocr_pages,
        },
        )

        return PreprocessingResult(
            extracted_text=normalized_text,
            source_type="pdf",
            success=pdf_result.success,
            metadata={
                "pages_processed": pdf_result.pages_processed,
                "digital_pages": pdf_result.digital_pages,
                "ocr_pages": pdf_result.ocr_pages,
            },
        )

    # -----------------------------
    # Unsupported File
    # -----------------------------
    else:

        raise ValueError(
            f"Unsupported file type: {extension}"
        )