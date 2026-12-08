SEVERITY_SCORE = {
    "low": 20,
    "medium": 40,
    "high": 70,
    "critical": 90
}

SEVERITY_BY_SCORE = {
    20: "low",
    40: "medium",
    70: "high",
    90: "critical"
}


def calculate_risk_score(matches):
    if not matches:
        return {
            "risk_score": 0,
            "risk_level": "safe",
            "contributions": []
        }

    # Deduplicate by attack category, keeping the highest severity.
    # Multiple matches in the same category are the same signal and
    # must not be double-counted.
    category_weights = {}

    for match in matches:
        category = match.get("rule_id") or "unknown"
        severity = match.get("severity", "low")
        weight = SEVERITY_SCORE.get(severity, 20)

        if weight > category_weights.get(category, 0):
            category_weights[category] = weight

    # Probabilistic OR fusion across independent attack categories:
    #   p_fused = 1 - product(1 - p_c)
    # Each category contributes an independent indicator of malice.
    contributions = []
    p_safe = 1.0

    for category, weight in category_weights.items():
        contribution = weight / 100.0
        p_safe *= 1.0 - contribution

        contributions.append({
            "category": category,
            "severity": SEVERITY_BY_SCORE.get(weight, "low"),
            "weight": weight,
            "contribution": round(contribution, 4)
        })

    risk_score = round((1.0 - p_safe) * 100)

    if risk_score >= 90:
        risk_level = "critical"
    elif risk_score >= 70:
        risk_level = "high"
    elif risk_score >= 40:
        risk_level = "medium"
    elif risk_score >= 20:
        risk_level = "low"
    else:
        risk_level = "safe"

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "contributions": contributions
    }
