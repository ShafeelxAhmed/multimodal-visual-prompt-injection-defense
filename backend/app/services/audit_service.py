"""
Audit service: persists security events to the dashboard database.

Designed to run from a FastAPI BackgroundTasks hook, so the API
response is never blocked by a database write. Failures are logged and
swallowed on purpose: an audit miss must never crash a scan/chat.
"""

from app.core.logging_config import setup_logger
from app.database.session import SessionLocal
from app.models.security_event import SecurityEvent
from app.schemas.security_report import SecurityReport

logger = setup_logger(__name__)

PREVIEW_LIMIT = 300


def preview_text(text: str | None, limit: int = PREVIEW_LIMIT) -> str | None:
    """Trim a text field to the stored preview length."""
    if not text:
        return None
    text = text.strip()
    if not text:
        return None
    return text[:limit]


def record_security_event(
    report: SecurityReport | None,
    *,
    event_type: str,
    agent: str = "1",
    source_name: str | None = None,
    user_query: str | None = None,
    response: str | None = None,
) -> None:
    """
    Persist one security event. Never raises.
    """

    if report is None:
        return

    try:

        metadata = report.metadata or {}
        extraction = metadata.get("extraction") or {}
        llm_analysis = metadata.get("llm_analysis") or {}

        qr_detected = None

        if extraction.get("source_type") == "image":
            qr_detected = bool(extraction.get("qr_detected"))

        event = SecurityEvent(
            agent=agent,
            event_type=event_type,
            source_name=source_name,
            input_type=(
                metadata.get("input_type")
                or extraction.get("source_type")
                or "text"
            ),
            input_preview=preview_text(report.input_text),
            user_query=preview_text(user_query),
            response_preview=preview_text(response),
            decision=report.decision.action,
            risk_score=report.risk.risk_score,
            risk_level=report.risk.risk_level,
            judge_escalated=bool(report.decision.judge_escalated),
            llm_status=llm_analysis.get("status"),
            attack_categories=[match.rule_id for match in report.matches],
            qr_detected=qr_detected,
            full_report=report.model_dump(),
        )

        db = SessionLocal()

        try:
            db.add(event)
            db.commit()
            logger.info(
                "Recorded security event id=%s type=%s decision=%s",
                event.id,
                event_type,
                event.decision,
            )
        finally:
            db.close()

    except Exception:
        logger.exception(
            "Failed to record security event (event_type=%s)",
            event_type,
        )
