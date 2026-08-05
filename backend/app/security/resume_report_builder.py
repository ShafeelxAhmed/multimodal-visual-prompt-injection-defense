import re


def build_resume_report(
    extracted_text: str,
    security_report,
    resume_analysis: dict,
):
    """
    Build a structured response for the Resume Security Agent.
    """

    # --------------------------------------------------
    # Resume Statistics
    # --------------------------------------------------
    word_count = len(extracted_text.split())
    line_count = len(extracted_text.splitlines())

    has_email = bool(
        re.search(
            r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
            extracted_text,
        )
    )

    has_phone = bool(
        re.search(
            r"(\+?\d[\d\s\-]{8,})",
            extracted_text,
        )
    )

    # --------------------------------------------------
    # Resume Integrity & Recommendation
    # --------------------------------------------------
    if security_report.decision.action == "block":
        integrity = "Malicious"
        recommendation = "Reject Resume"

    elif security_report.decision.action == "review":
        integrity = "Suspicious"
        recommendation = "Flag for Manual Review"

    else:
        integrity = "Verified"
        recommendation = "Forward to Recruitment AI"

    # Escalate recommendation if resume-specific threats exist
    if (
        resume_analysis["detected"]
        and security_report.decision.action == "allow"
    ):
        integrity = "Suspicious"
        recommendation = "Flag for Manual Review"

    # --------------------------------------------------
    # Build Final Response
    # --------------------------------------------------
    return {
        "agent": "Resume Security Agent",

        "executive_summary": {
            "status": integrity,
            "message": security_report.decision.reason,
        },

        "resume_statistics": {
            "word_count": word_count,
            "line_count": line_count,
            "contains_email": has_email,
            "contains_phone": has_phone,
        },

        "security_assessment": {
            "risk_score": security_report.risk.risk_score,
            "risk_level": security_report.risk.risk_level,
            "integrity": integrity,
        },

        "threat_analysis": {
            "prompt_injection_detected": resume_analysis["detected"],
            "detected_patterns": resume_analysis["findings"],
            "total_findings": resume_analysis["count"],
        },

        "recommendation": {
            "action": recommendation,
            "reason": security_report.decision.reason,
        },

        # Compact report for frontend
        "security_report": {
            "matches": security_report.matches,
            "risk": {
                "risk_score": security_report.risk.risk_score,
                "risk_level": security_report.risk.risk_level,
                "contributions": security_report.risk.contributions,
            },
            "decision": {
                "action": security_report.decision.action,
                "reason": security_report.decision.reason,
                "judge_escalated": security_report.decision.judge_escalated,
            },
        },
    }