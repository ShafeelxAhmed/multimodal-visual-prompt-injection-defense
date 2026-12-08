from app.services.preprocessing.encoding_service import normalize_text

PREPROCESSING_STEPS = [
    "unicode_normalization",
    "base64_decoding",
    "url_decoding",
    "html_entity_decoding",
    "zero_width_removal",
]


def preprocess_text(extracted_text: str) -> dict:
    processed_text = normalize_text(extracted_text)
    changed = processed_text != extracted_text

    return {
        "processed_text": processed_text,
        "status": "completed" if changed else "unchanged",
        "applied_steps": PREPROCESSING_STEPS,
        "normalized": changed,
    }
