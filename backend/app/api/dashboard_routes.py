"""
Dashboard analytics API (read only).

The full API contract for the frontend is in docs/dashboard.md.
"""

from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.security_event import SecurityEvent
from app.schemas.dashboard import (
    ActivityPoint,
    CategoryCount,
    DashboardSummary,
    DecisionRates,
    DetectionMethod,
    EventDetail,
    HistoryItem,
    HistoryResponse,
    JudgeStats,
    Totals,
)

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)

SCAN_EVENT_TYPES = ("scan_text", "scan_file", "agent_scan")


def _resolve_agent(agent: str | None) -> str | None:
    """Return the agent filter, or None when 'all'/omitted."""
    if not agent or agent == "all":
        return None
    return agent


def _to_history_item(event: SecurityEvent) -> HistoryItem:
    # DB stores naive UTC (utcnow). Expose as timezone-aware UTC so ISO
    # serializes with +00:00 / Z and frontend parses correctly as UTC,
    # not as local time (fixes 5:30h offset for IST).
    created = event.created_at
    if created is not None and created.tzinfo is None:
        created = created.replace(tzinfo=timezone.utc)
    return HistoryItem(
        id=event.id,
        created_at=created,
        agent=event.agent or "1",
        event_type=event.event_type,
        source_name=event.source_name,
        input_type=event.input_type,
        input_preview=event.input_preview,
        user_query=event.user_query,
        response_preview=event.response_preview,
        decision=event.decision,
        risk_score=event.risk_score,
        risk_level=event.risk_level,
        judge_escalated=bool(event.judge_escalated),
        llm_status=event.llm_status,
        attack_categories=event.attack_categories or [],
        qr_detected=event.qr_detected,
    )


def _count(db: Session, agent: str | None, *criteria) -> int:
    stmt = select(func.count(SecurityEvent.id))
    if agent:
        stmt = stmt.where(SecurityEvent.agent == agent)
    if criteria:
        stmt = stmt.where(*criteria)
    return db.execute(stmt).scalar_one()


def _rate(numerator: int, denominator: int) -> float:
    if denominator <= 0:
        return 0.0
    return round(numerator / denominator, 3)


def _activity_over_time(
    db: Session,
    agent: str | None,
    days: int,
) -> list[dict]:
    """Scans/chats/blocked per day for the last `days` days."""

    cutoff = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(
        days=days
    )

    stmt = select(
        func.date(SecurityEvent.created_at).label("day"),
        SecurityEvent.event_type,
        SecurityEvent.decision,
        SecurityEvent.risk_score,
        func.count(SecurityEvent.id).label("n"),
    ).where(SecurityEvent.created_at >= cutoff)
    if agent:
        stmt = stmt.where(SecurityEvent.agent == agent)
    stmt = stmt.group_by(
        func.date(SecurityEvent.created_at),
        SecurityEvent.event_type,
        SecurityEvent.decision,
        SecurityEvent.risk_score,
    )

    per_day: dict[str, dict[str, int | list[int]]] = defaultdict(
        lambda: {"scans": 0, "chats": 0, "blocked": 0, "scores": []}
    )

    for day, event_type, decision, risk_score, n in db.execute(stmt):
        bucket = per_day[day]
        if event_type == "chat":
            bucket["chats"] += n
        elif event_type in SCAN_EVENT_TYPES:
            bucket["scans"] += n
        if decision == "block":
            bucket["blocked"] += n
        if risk_score is not None:
            bucket["scores"].extend([risk_score] * n)

    today = datetime.now(timezone.utc).date()
    points = []

    for offset in range(days - 1, -1, -1):
        day = today - timedelta(days=offset)
        key = day.isoformat()
        bucket = per_day.get(key, {"scans": 0, "chats": 0, "blocked": 0, "scores": []})
        scores = bucket["scores"]
        avg_risk = round(sum(scores) / len(scores), 1) if scores else 0.0
        points.append(
            {
                "date": key,
                "scans": bucket["scans"],
                "chats": bucket["chats"],
                "blocked": bucket["blocked"],
                "risk": avg_risk,
            }
        )

    return points


@router.get("/summary", response_model=DashboardSummary)
def summary(
    agent: str | None = Query(None),
    days: int = Query(7, ge=1, le=90),
    db: Session = Depends(get_db),
):
    the_agent = _resolve_agent(agent)

    total_events = _count(db, the_agent)

    total_scans = _count(
        db, the_agent, SecurityEvent.event_type.in_(SCAN_EVENT_TYPES)
    )
    total_chats = _count(db, the_agent, SecurityEvent.event_type == "chat")
    total_blocked = _count(db, the_agent, SecurityEvent.decision == "block")
    total_reviewed = _count(db, the_agent, SecurityEvent.decision == "review")
    total_allowed = _count(db, the_agent, SecurityEvent.decision == "allow")

    totals = Totals(
        total_events=total_events,
        total_scans=total_scans,
        total_chats=total_chats,
        total_blocked=total_blocked,
        total_reviewed=total_reviewed,
        total_allowed=total_allowed,
    )

    decision_rates = DecisionRates(
        allow=_rate(total_allowed, total_events),
        review=_rate(total_reviewed, total_events),
        block=_rate(total_blocked, total_events),
    )

    categories_stmt = select(SecurityEvent.attack_categories)
    if the_agent:
        categories_stmt = categories_stmt.where(
            SecurityEvent.agent == the_agent
        )

    category_counter: Counter[str] = Counter()

    for (cats,) in db.execute(categories_stmt):
        for cat in cats or []:
            category_counter[cat] += 1

    attack_categories = [
        CategoryCount(category=cat, count=count)
        for cat, count in category_counter.most_common()
    ]

    detection_method = DetectionMethod(
        catched_by_rules=_count(
            db,
            the_agent,
            SecurityEvent.decision == "block",
            SecurityEvent.judge_escalated.is_(False),
        ),
        detected_by_llm_escalation=_count(
            db,
            the_agent,
            SecurityEvent.judge_escalated.is_(True),
        ),
    )

    judge_stats = JudgeStats(
        completed=_count(
            db, the_agent, SecurityEvent.llm_status == "completed"
        ),
        error=_count(db, the_agent, SecurityEvent.llm_status == "error"),
        skipped=_count(db, the_agent, SecurityEvent.llm_status.is_(None)),
        escalated=_count(
            db, the_agent, SecurityEvent.judge_escalated.is_(True)
        ),
    )

    recent_stmt = select(SecurityEvent)
    if the_agent:
        recent_stmt = recent_stmt.where(SecurityEvent.agent == the_agent)
    recent_stmt = recent_stmt.order_by(SecurityEvent.id.desc()).limit(10)

    recent = [
        _to_history_item(event)
        for event in db.execute(recent_stmt).scalars()
    ]

    return DashboardSummary(
        totals=totals,
        decision_rates=decision_rates,
        attack_categories=attack_categories,
        detection_method=detection_method,
        judge_stats=judge_stats,
        activity_over_time=_activity_over_time(db, the_agent, days),
        recent=recent,
    )


@router.get("/history", response_model=HistoryResponse)
def history(
    agent: str | None = Query(None),
    decision: str | None = Query(None),
    event_type: str | None = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    the_agent = _resolve_agent(agent)

    filters = []

    if the_agent:
        filters.append(SecurityEvent.agent == the_agent)
    if decision:
        filters.append(SecurityEvent.decision == decision)
    if event_type:
        filters.append(SecurityEvent.event_type == event_type)

    total = _count(db, None, *filters)

    stmt = select(SecurityEvent)
    if filters:
        stmt = stmt.where(*filters)
    stmt = stmt.order_by(SecurityEvent.id.desc()).offset(offset).limit(limit)

    items = [
        _to_history_item(event)
        for event in db.execute(stmt).scalars()
    ]

    return HistoryResponse(
        items=items,
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/events/{event_id}", response_model=EventDetail)
def event_detail(event_id: int, db: Session = Depends(get_db)):
    event = db.get(SecurityEvent, event_id)

    if event is None:
        raise HTTPException(status_code=404, detail="Event not found.")

    item = _to_history_item(event)
    return EventDetail(
        **item.model_dump(),
        full_report=event.full_report or {},
    )