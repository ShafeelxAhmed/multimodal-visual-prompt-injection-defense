from app.services.preprocessing.qr_service import extract_qr_text


def test_extract_qr_text():
    result = extract_qr_text("tests/qr_sample.png")

    assert result.qr_detected is True
    assert result.qr_count == 1
    assert result.decoded_text != ""