"""
POST /events: ingest endpoint for external agents.

Our own scan/chat endpoints already record their events internally.
External agents (e.g. the resume-scanner agent) call this endpoint with
their scan result tagged as their own agent id so the shared dashboard
can show combined ("All") stats.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.security_event import SecurityEvent
from app.schemas.dashboard import EventCreated, EventIngest
from app.services.audit_service import preview_text

router = APIRouter(
    prefix="/events",
    tags=["Events"],
)


@router.post("", response_model=EventCreated, status_code=201)
def create_event(payload: EventIngest, db: Session = Depends(get_db)):

    event = SecurityEvent(
        agent=payload.agent,
        event_type="agent_scan",
        source_name=payload.source_name,
        input_type=payload.input_type,
        input_preview=preview_text(payload.input_text),
        user_query=preview_text(payload.user_query),
        decision=payload.decision,
        risk_score=payload.risk_score,
        risk_level=payload.risk_level,
        judge_escalated=payload.judge_escalated,
        attack_categories=payload.attack_categories,
        qr_detected=payload.qr_detected,
        full_report={},
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    return EventCreated(id=event.id)
