def extract_text(input_text: str) -> dict:
    return {
        "extracted_text": input_text,
        "source_type": "text",
        "status": "pass_through"
    }