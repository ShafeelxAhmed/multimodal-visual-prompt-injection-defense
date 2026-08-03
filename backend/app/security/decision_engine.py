def make_decision(risk_score: int):
    if risk_score>=70:
        return{
            "action":"block",
            "reason":"High-risk prompt injection pattern detected."
        }
    if risk_score>=40:
        return {
            "action":"review",
            "reason":"Medium-risk suspicious instruction detected"
        }
    
    return {
        "action":"allow",
        "reason":"No significant prompt injection risk detected."
    }


_ACTION_RANK = {
    "allow": 0,
    "review": 1,
    "block": 2,
}

_ESCALATION_ACTIONS = {
    "high": "block",
    "critical": "block",
}


def _judge_target_action(llm_analysis: dict) -> str | None:
    """
    Determine the action the LLM judge would warrant on its own.

    Returns None when the judge did not produce a usable malicious
    verdict, otherwise the strongest action justified by the judge.
    """

    if llm_analysis.get("status") != "completed":
        return None

    if not llm_analysis.get("is_malicious"):
        return None

    risk_level = str(llm_analysis.get("risk_level", "medium")).lower()

    return _ESCALATION_ACTIONS.get(risk_level, "review")


def apply_llm_escalation(decision: dict, llm_analysis: dict) -> dict:
    """
    Apply one-directional LLM judge escalation to a decision.

    The LLM judge can only escalate allow -> review -> block. It can
    never downgrade a rule-based block, and a clean judge verdict never
    relaxes the decision. This matches the behavior validated by the
    ablation evaluation.
    """

    target = _judge_target_action(llm_analysis)

    if target is None:
        return {**decision, "judge_escalated": False}

    if _ACTION_RANK[target] <= _ACTION_RANK[decision["action"]]:
        return {**decision, "judge_escalated": False}

    confidence = float(llm_analysis.get("confidence", 0.0))
    judge_reason = str(llm_analysis.get("reason", "")).strip()

    reason = (
        f"LLM security judge flagged the input as {llm_analysis.get('risk_level')} "
        f"risk (confidence {confidence:.2f})"
    )

    if judge_reason:
        reason += f": {judge_reason}"

    return {
        "action": target,
        "reason": reason,
        "judge_escalated": True,
    }
