from pathlib import Path
import tempfile

import fitz

from app.schemas.pdf_result import PDFResult
from app.services.preprocessing.ocr_service import extract_text_from_image


def extract_text_from_pdf(pdf_path: str) -> PDFResult:
    """
    Extract text from both digital and scanned PDFs.

    Workflow:
    1. Open the PDF.
    2. Process each page.
    3. If embedded text exists, extract it directly.
    4. Otherwise, convert the page to an image and perform OCR.
    5. Return a structured PDFResult.
    """

    pdf = Path(pdf_path)

    # Check if the PDF exists
    if not pdf.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    # Open PDF
    document = fitz.open(str(pdf))

    extracted_text = ""
    digital_pages = 0
    ocr_pages = 0

    # Store page count BEFORE closing the document
    pages_processed = document.page_count

    # Temporary folder for scanned pages
    with tempfile.TemporaryDirectory() as temp_dir:

        for page_number, page in enumerate(document):

            # Try extracting embedded text
            text = page.get_text().strip()

            if text:
                digital_pages += 1
                extracted_text += text + "\n"

            else:
                # Convert scanned page to image
                ocr_pages += 1

                pix = page.get_pixmap()

                image_path = (
                    Path(temp_dir)
                    / f"page_{page_number + 1}.png"
                )

                pix.save(str(image_path))

                # Reuse OCR service
                ocr_result = extract_text_from_image(str(image_path))

                extracted_text += (
                    ocr_result.extracted_text + "\n"
                )

    # Close PDF
    document.close()

    # Return structured result
    return PDFResult(
        extracted_text=extracted_text.strip(),
        pages_processed=pages_processed,
        digital_pages=digital_pages,
        ocr_pages=ocr_pages,
        success=True,
    )