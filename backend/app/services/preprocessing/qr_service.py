from pathlib import Path

import cv2

from app.schemas.qr_result import QRResult


def extract_qr_text(image_path: str) -> QRResult:
    """
    Detect and decode QR codes from an image.
    """

    image = Path(image_path)

    if not image.exists():
        raise FileNotFoundError(
            f"Image not found: {image_path}"
        )

    img = cv2.imread(str(image))

    detector = cv2.QRCodeDetector()

    data, points, _ = detector.detectAndDecode(img)

    if points is None or not data:

        return QRResult(
            decoded_text="",
            qr_detected=False,
            qr_count=0,
        )

    return QRResult(
        decoded_text=data,
        qr_detected=True,
        qr_count=1,
    )