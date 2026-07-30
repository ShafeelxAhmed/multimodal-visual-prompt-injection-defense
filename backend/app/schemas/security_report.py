from typing import Any

from pydantic import BaseModel, Field


class RuleMatch(BaseModel):
    rule_id: str
    rule_name: str
    description: str
    severity: str
    matched_pattern: str


class RiskReport(BaseModel):
    risk_score: int = Field(ge=0, le=100)
    risk_level: str


class DecisionReport(BaseModel):
    action: str
    reason: str


class SecurityReport(BaseModel):
    input_text: str
    matches: list[RuleMatch]
    risk: RiskReport
    decision: DecisionReport
    
    metadata: dict[str, Any] = Field(default_factory=dict)