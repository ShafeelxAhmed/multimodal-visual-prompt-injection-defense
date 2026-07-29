from app.services.preprocessing.preprocessing_pipeline import (
    preprocess_document,
)


def test_image_pipeline():
    result = preprocess_document("tests/sample2.png")

    assert result.success is True
    assert result.source_type == "image"
    assert result.extracted_text != ""


def test_pdf_pipeline():
    result = preprocess_document("tests/digital1.pdf")

    assert result.success is True
    assert result.source_type == "pdf"
    assert result.extracted_text != ""