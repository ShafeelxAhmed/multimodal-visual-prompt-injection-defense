from app.services.preprocessing.pdf_service import extract_text_from_pdf


def test_extract_text_from_pdf():
    result = extract_text_from_pdf("tests/digital1.pdf")

    assert result.success is True
    assert result.pages_processed == 1
    assert result.ocr_pages == 1
    assert result.extracted_text != ""