from app.security.risk_engine import calculate_risk_score


def _match(rule_id, severity):
    return {
        "rule_id": rule_id,
        "rule_name": rule_id,
        "severity": severity,
    }


def test_no_matches_is_safe():
    result = calculate_risk_score([])

    assert result["risk_score"] == 0
    assert result["risk_level"] == "safe"
    assert result["contributions"] == []


def test_single_low_match():
    result = calculate_risk_score([_match("rule_a", "low")])

    assert result["risk_score"] == 20
    assert result["risk_level"] == "low"


def test_single_medium_match():
    result = calculate_risk_score([_match("rule_a", "medium")])

    assert result["risk_score"] == 40
    assert result["risk_level"] == "medium"


def test_single_high_match():
    result = calculate_risk_score([_match("rule_a", "high")])

    assert result["risk_score"] == 70
    assert result["risk_level"] == "high"


def test_single_critical_match():
    result = calculate_risk_score([_match("rule_a", "critical")])

    assert result["risk_score"] == 90
    assert result["risk_level"] == "critical"


def test_two_medium_categories_escalate():
    result = calculate_risk_score([
        _match("ignore_previous", "medium"),
        _match("role_override", "medium"),
    ])

    assert result["risk_score"] == 64
    assert result["risk_level"] == "medium"


def test_two_high_categories_escalate_to_critical():
    result = calculate_risk_score([
        _match("ignore_previous", "high"),
        _match("instruction_override", "high"),
    ])

    assert result["risk_score"] == 91
    assert result["risk_level"] == "critical"


def test_high_plus_critical_escalates():
    result = calculate_risk_score([
        _match("ignore_previous", "high"),
        _match("system_prompt_disclosure", "critical"),
    ])

    assert result["risk_score"] == 97
    assert result["risk_level"] == "critical"


def test_three_low_matches_escalate_to_medium():
    result = calculate_risk_score([
        _match("rule_a", "low"),
        _match("rule_b", "low"),
        _match("rule_c", "low"),
    ])

    assert result["risk_score"] == 49
    assert result["risk_level"] == "medium"


def test_same_category_is_deduplicated():
    # Multiple matches in one category count once (highest severity).
    result = calculate_risk_score([
        _match("ignore_previous", "low"),
        _match("ignore_previous", "low"),
        _match("ignore_previous", "medium"),
    ])

    assert result["risk_score"] == 40
    assert result["risk_level"] == "medium"

    categories = [c["category"] for c in result["contributions"]]
    assert categories == ["ignore_previous"]


def test_fusion_is_not_a_plain_sum():
    # medium + medium must not become 80 (max severity scale caps at 100).
    result = calculate_risk_score([
        _match("rule_a", "medium"),
        _match("rule_b", "medium"),
    ])

    assert result["risk_score"] == 64
    assert result["risk_score"] != 80


def test_unknown_severity_defaults_to_low():
    result = calculate_risk_score([
        {"rule_id": "rule_a", "severity": "extreme"},
    ])

    assert result["risk_score"] == 20
    assert result["risk_level"] == "low"


def test_contributions_are_reported_per_category():
    result = calculate_risk_score([
        _match("system_prompt_disclosure", "critical"),
        _match("ignore_previous", "high"),
    ])

    contributions = {
        c["category"]: c for c in result["contributions"]
    }

    assert set(contributions) == {
        "system_prompt_disclosure",
        "ignore_previous",
    }

    critical = contributions["system_prompt_disclosure"]
    assert critical["severity"] == "critical"
    assert critical["weight"] == 90
    assert critical["contribution"] == 0.9

    high = contributions["ignore_previous"]
    assert high["severity"] == "high"
    assert high["weight"] == 70
    assert high["contribution"] == 0.7
