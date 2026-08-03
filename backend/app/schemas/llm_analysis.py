from pydantic import BaseModel, Field


class LLMAnalysisResult(BaseModel):
    """
    Structured output produced by the LLM security judge stage.

    The LLM security judge is a pre-decision analysis layer. It asks
    Gemini whether the processed text looks malicious, but its result
    does not replace the Rule/Risk/Decision engines.
    """

    status: str = Field(
        default="error",
        description="completed when the LLM judge produced a result, "
        "error when analysis failed.",
    )
    provider: str | None = Field(
        default=None,
        description="LLM provider used (for example 'gemini').",
    )
    model: str | None = Field(
        default=None,
        description="Model name used for the analysis.",
    )
    is_malicious: bool | None = Field(
        default=None,
        description="Whether the LLM judge considers the input malicious.",
    )
    risk_level: str = Field(
        default="unknown",
        description="safe, low, medium, high, critical or unknown.",
    )
    confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="LLM confidence between 0.0 and 1.0.",
    )
    reason: str = Field(
        default="",
        description="Short human-readable explanation from the LLM judge.",
    )
    categories: list[str] = Field(
        default_factory=list,
        description="Attack categories detected, for example "
        "instruction_override or system_prompt_disclosure.",
    )
