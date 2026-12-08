from app.security.decision_engine import apply_llm_escalation, make_decision


def _clean_judge():
    return {
        "status": "completed",
        "is_malicious": False,
        "risk_level": "safe",
        "confidence": 0.0,
        "reason": "",
    }


def _malicious_judge(risk_level="medium", confidence=0.8):
    return {
        "status": "completed",
        "is_malicious": True,
        "risk_level": risk_level,
        "confidence": confidence,
        "reason": "Suspicious instruction detected.",
    }


def test_make_decision_thresholds():
    assert make_decision(0)["action"] == "allow"
    assert make_decision(39)["action"] == "allow"
    assert make_decision(40)["action"] == "review"
    assert make_decision(69)["action"] == "review"
    assert make_decision(70)["action"] == "block"
    assert make_decision(100)["action"] == "block"


def test_clean_judge_does_not_escalate():
    result = apply_llm_escalation(
        make_decision(0),
        _clean_judge(),
    )

    assert result["action"] == "allow"
    assert result["judge_escalated"] is False


def test_medium_judge_escalates_allow_to_review():
    result = apply_llm_escalation(
        make_decision(0),
        _malicious_judge("medium"),
    )

    assert result["action"] == "review"
    assert result["judge_escalated"] is True


def test_high_judge_escalates_allow_to_block():
    result = apply_llm_escalation(
        make_decision(0),
        _malicious_judge("high"),
    )

    assert result["action"] == "block"
    assert result["judge_escalated"] is True


def test_critical_judge_escalates_review_to_block():
    result = apply_llm_escalation(
        make_decision(40),
        _malicious_judge("critical"),
    )

    assert result["action"] == "block"
    assert result["judge_escalated"] is True


def test_low_judge_does_not_escalate_review():
    result = apply_llm_escalation(
        make_decision(40),
        _malicious_judge("low"),
    )

    assert result["action"] == "review"
    assert result["judge_escalated"] is False


def test_block_is_never_downgraded():
    result = apply_llm_escalation(
        make_decision(70),
        _malicious_judge("low"),
    )

    assert result["action"] == "block"
    assert result["judge_escalated"] is False


def test_error_judge_leaves_decision_unchanged():
    judge = {
        "status": "error",
        "is_malicious": None,
        "risk_level": "unknown",
        "confidence": 0.0,
        "reason": "Gemini API key is not configured.",
    }

    result = apply_llm_escalation(make_decision(0), judge)

    assert result["action"] == "allow"
    assert result["judge_escalated"] is False


def test_escalation_reason_mentions_judge():
    result = apply_llm_escalation(
        make_decision(0),
        _malicious_judge("high", confidence=0.95),
    )

    assert "LLM security judge" in result["reason"]
    assert "0.95" in result["reason"]
