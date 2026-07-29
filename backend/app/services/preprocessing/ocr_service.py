from pathlib import Path
import cv2
import easyocr

from app.schemas.ocr_result import OCRResult

# Load the OCR model only once when the application starts
reader = easyocr.Reader(["en"])

def preprocess_image(image_path: str):
    """
    Preprocess an image to improve OCR accuracy.
    """

    image = cv2.imread(image_path)

    if image is None:
        raise FileNotFoundError(f"Unable to read image: {image_path}")

    # Convert to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Remove noise
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # Apply adaptive thresholding
    threshold = cv2.adaptiveThreshold(
        blurred,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        11,
        2
    )

    return threshold

def extract_text_from_image(image_path: str) -> OCRResult:
    """
    Extract text from an image using EasyOCR.

    Args:
        image_path (str): Path to the input image.

    Returns:
        OCRResult: Contains extracted text, confidence score,
                   number of detected text lines, and success status.
    """

    image = Path(image_path)

    # Check if the image exists
    if not image.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    # Perform OCR
    processed_image = preprocess_image(str(image))

    results = reader.readtext(processed_image)

    # If no text is detected
    if not results:
        return OCRResult(
            extracted_text="",
            confidence=0.0,
            lines_detected=0,
            success=False,
        )

    # Extract only the recognized text
    extracted_text = " ".join(result[1] for result in results)

    # Calculate average confidence
    average_confidence = (
        sum(result[2] for result in results) / len(results)
    )

    # Return structured response
    return OCRResult(
        extracted_text=extracted_text,
        confidence=round(average_confidence, 3),
        lines_detected=len(results),
        success=True,
    )