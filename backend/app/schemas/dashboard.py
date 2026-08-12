from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class EventIngest(BaseModel):
    """
    Payload for POST /events, used by external agents (e.g. the
    resume-scanner agent) to record an event into the shared dashboard.
    """

    agent: str = Field(min_length=1)
    decision: Literal["allow", "review", "block"]
    input_text: str = Field(min_length=1)
    source_name: str | None = None
    input_type: Literal["text", "image", "pdf"] = "text"
    risk_score: int = Field(default=0, ge=0, le=100)
    risk_level: str = "safe"
    attack_categories: list[str] = Field(default_factory=list)
    judge_escalated: bool = False
    qr_detected: bool | None = None
    user_query: str | None = None


class EventCreated(BaseModel):
    id: int


class HistoryItem(BaseModel):
    id: int
    created_at: datetime
    agent: str
    event_type: str | None
    source_name: str | None
    input_type: str | None
    input_preview: str | None
    user_query: str | None
    response_preview: str | None
    decision: str | None
    risk_score: int | None
    risk_level: str | None
    judge_escalated: bool
    llm_status: str | None
    attack_categories: list[str] = Field(default_factory=list)
    qr_detected: bool | None = None


class EventDetail(HistoryItem):
    full_report: dict[str, Any] = Field(default_factory=dict)


class Totals(BaseModel):
    total_events: int
    total_scans: int
    total_chats: int
    total_blocked: int
    total_reviewed: int
    total_allowed: int


class DecisionRates(BaseModel):
    allow: float
    review: float
    block: float


class CategoryCount(BaseModel):
    category: str
    count: int


class DetectionMethod(BaseModel):
    catched_by_rules: int
    detected_by_llm_escalation: int


class JudgeStats(BaseModel):
    completed: int
    error: int
    skipped: int
    escalated: int


class ActivityPoint(BaseModel):
    date: str
    scans: int
    chats: int
    blocked: int
    risk: float


class DashboardSummary(BaseModel):
    totals: Totals
    decision_rates: DecisionRates
    attack_categories: list[CategoryCount]
    detection_method: DetectionMethod
    judge_stats: JudgeStats
    activity_over_time: list[ActivityPoint]
    recent: list[HistoryItem]


class HistoryResponse(BaseModel):
    items: list[HistoryItem]
    total: int
    limit: int
    offset: int