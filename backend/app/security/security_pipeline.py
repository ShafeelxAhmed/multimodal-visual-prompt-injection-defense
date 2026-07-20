from app.schemas.security_report import SecurityReport
from app.security.decision_engine import make_decision
from app.security.rule_engine import scan_text
from app.security.risk_engine import calculate_risk_score

def analyze_text_security(input_text:str)-> SecurityReport:
    matches = scan_text(input_text)
    risk = calculate_risk_score(matches)
    decision = make_decision(risk["risk_score"])

    return SecurityReport(
        input_text=input_text,
        matches=matches,
        risk=risk,
        decision = decision,
        metadata={
            "input_type": "text"
        }
    )