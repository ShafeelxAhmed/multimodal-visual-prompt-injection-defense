from app.services.preprocessing.ocr_service import extract_text_from_image


def test_extract_text_from_image():
    result = extract_text_from_image("tests/sample2.png")

    assert result.success is True
    assert result.extracted_text != ""
    assert result.lines_detected > 0
    assert result.confidence > 0