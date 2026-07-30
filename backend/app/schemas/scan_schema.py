from pydantic import BaseModel, Field


class TextScanRequest(BaseModel):
    input_text: str = Field(
        min_length=1,
        description="Text input that should be scanned for prompt injection patterns."
    )