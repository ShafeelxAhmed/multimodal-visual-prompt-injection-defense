from fastapi.testclient import TestClient

from app.main import app
from app.schemas.security_report import (
    DecisionReport,
    RiskReport,
    RuleMatch,
    SecurityReport,
)
from app.services.audit_service import record_security_event

client = TestClient(app)


def _make_report(
    decision="block",
    score=70,
    risk_level="high",
    category="ignore_previous",
    judge_escalated=False,
    llm_status=None,
    input_type="text",
) -> SecurityReport:
    return SecurityReport(
        input_text=f"sample {category} payload",
        matches=[
            RuleMatch(
                rule_id=category,
                rule_name=category,
                description="desc",
                severity=risk_level,
                matched_pattern=category,
            )
        ],
        risk=RiskReport(risk_score=score, risk_level=risk_level),
        decision=DecisionReport(
            action=decision,
            reason="test",
            judge_escalated=judge_escalated,
        ),
        metadata={
            "input_type": input_type,
            "extraction": {
                "source_type": input_type,
                "extracted_text": f"sample {category} payload",
            },
            "llm_analysis": {"status": llm_status, "provider": "gemini"},
        },
    )


def test_summary_filters_by_agent(clean_security_events):
    record_security_event(
        _make_report("block", 70, "high", "ignore_previous"),
        event_type="scan_text",
        agent="1",
        source_name="text",
    )
    record_security_event(
        _make_report("allow", 10, "low", "data_exfiltration", input_type="image"),
        event_type="scan_file",
        agent="1",
        source_name="a.png",
    )
    record_security_event(
        _make_report("review", 60, "medium", "role_override"),
        event_type="scan_text",
        agent="2",
        source_name="text",
    )

    all_summary = client.get("/dashboard/summary").json()

    assert all_summary["totals"]["total_events"] == 3
    assert all_summary["totals"]["total_scans"] == 3
    assert all_summary["totals"]["total_blocked"] == 1

    agent1 = client.get("/dashboard/summary?agent=1").json()

    assert agent1["totals"]["total_events"] == 2
    assert agent1["totals"]["total_blocked"] == 1
    assert agent1["totals"]["total_allowed"] == 1

    agent2 = client.get("/dashboard/summary?agent=2").json()

    assert agent2["totals"]["total_events"] == 1
    assert agent2["totals"]["total_reviewed"] == 1


def test_summary_widgets(clean_security_events):
    record_security_event(
        _make_report(
            "block",
            90,
            "critical",
            "system_prompt_disclosure",
            judge_escalated=True,
            llm_status="completed",
        ),
        event_type="scan_text",
        agent="1",
        source_name="text",
    )
    record_security_event(
        _make_report("block", 40, "medium", "role_override"),
        event_type="scan_text",
        agent="1",
        source_name="text",
    )

    summary = client.get("/dashboard/summary").json()

    assert summary["totals"]["total_events"] == 2
    assert summary["totals"]["total_blocked"] == 2
    assert summary["decision_rates"]["block"] == 1.0

    categories = {
        item["category"]: item["count"]
        for item in summary["attack_categories"]
    }
    assert categories["system_prompt_disclosure"] == 1
    assert categories["role_override"] == 1
    assert len(summary["attack_categories"]) == 2

    assert summary["detection_method"]["catched_by_rules"] == 1
    assert summary["detection_method"]["detected_by_llm_escalation"] == 1

    assert summary["judge_stats"]["completed"] == 1
    assert summary["judge_stats"]["escalated"] == 1

    assert len(summary["activity_over_time"]) == 7
    assert "risk" in summary["activity_over_time"][0]
    assert summary["activity_over_time"][0]["risk"] >= 0

    recent = summary["recent"]
    assert len(recent) == 2
    assert recent[0]["id"] > recent[1]["id"]


def test_history_filters_and_pagination(clean_security_events):
    for decision in ("allow", "review", "block"):
        record_security_event(
            _make_report(decision, 30, "low"),
            event_type="scan_text",
            agent="1",
            source_name="text",
        )

    block_only = client.get(
        "/dashboard/history", params={"decision": "block"}
    ).json()

    assert block_only["total"] == 1
    assert block_only["items"][0]["decision"] == "block"

    paged = client.get(
        "/dashboard/history", params={"limit": 1, "offset": 1}
    ).json()

    assert paged["total"] == 3
    assert len(paged["items"]) == 1


def test_event_detail_returns_200_and_404(clean_security_events):
    record_security_event(
        _make_report("block", 70, "high", "ignore_previous"),
        event_type="scan_text",
        agent="1",
        source_name="text",
    )
    detail = client.get("/dashboard/events/1").json()

    assert detail["id"] == 1
    assert detail["full_report"]["decision"]["action"] == "block"

    missing = client.get("/dashboard/events/9999")

    assert missing.status_code == 404