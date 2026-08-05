from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, Column, DateTime, Integer, String, Text

from app.database.session import Base


def utcnow() -> datetime:
    """Naive UTC timestamp so SQLite date math stays consistent."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class SecurityEvent(Base):
    """
    A single recorded security scan or chat, tagged with an agent.

    agent="1" is our own defense/chat agent. External agents (e.g. the
    resume-scanner agent) record events as agent="2" through POST /events.
    """

    __tablename__ = "security_events"

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=utcnow, index=True)

    agent = Column(String(32), default="1", index=True)
    event_type = Column(String(32), index=True)

    source_name = Column(String(255))
    input_type = Column(String(32))
    input_preview = Column(Text)
    user_query = Column(Text)
    response_preview = Column(Text)

    decision = Column(String(16), index=True)
    risk_score = Column(Integer)
    risk_level = Column(String(16))
    judge_escalated = Column(Boolean, default=False)
    llm_status = Column(String(16))
    attack_categories = Column(JSON, default=list)
    qr_detected = Column(Boolean, nullable=True)

    full_report = Column(JSON)
