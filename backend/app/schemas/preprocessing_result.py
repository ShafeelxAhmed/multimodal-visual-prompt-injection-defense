from pydantic import BaseModel, Field


class PreprocessingResult(BaseModel):
    extracted_text: str
    source_type: str
    success: bool

    metadata: dict = Field(default_factory=dict)