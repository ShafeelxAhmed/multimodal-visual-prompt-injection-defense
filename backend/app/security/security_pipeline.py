from app.schemas.security_report import SecurityReport
from app.security.decision_engine import make_decision
from app.security.llm_analyzer import analyze_with_llm
from app.security.risk_engine import calculate_risk_score
from app.security.rule_engine import scan_text
from app.security.text_extractor import extract_text
from app.security.text_preprocessor import preprocess_text


def analyze_text_security(input_text: str) -> SecurityReport:
    extraction_result = extract_text(input_text)
    preprocessing_result = preprocess_text(extraction_result["extracted_text"])

    processed_text = preprocessing_result["processed_text"]
    matches = scan_text(processed_text)
    risk = calculate_risk_score(matches)
    llm_analysis = analyze_with_llm(processed_text)
    decision = make_decision(risk["risk_score"])

    return SecurityReport(
        input_text=input_text,
        matches=matches,
        risk=risk,
        decision=decision,
        metadata={
            "input_type": "text",
            "extraction": extraction_result,
            "preprocessing": preprocessing_result,
            "llm_analysis": llm_analysis
        }
    )