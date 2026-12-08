from app.schemas.security_report import DecisionReport, SecurityReport
from app.security.decision_engine import apply_llm_escalation, make_decision
from app.security.llm_analyzer import analyze_with_llm
from app.security.risk_engine import calculate_risk_score
from app.security.rule_engine import scan_text
from app.security.text_extractor import extract_text
from app.security.text_preprocessor import preprocess_text


def analyze_security(
    input_text: str,
    *,
    source_type: str = "text",
    extraction: dict | None = None,
    use_llm_judge: bool = True,
) -> SecurityReport:
    """
    Run the full multimodal defense pipeline.

    Extraction -> preprocessing (de-obfuscation) -> rule engine ->
    risk engine -> LLM security judge (one-directional escalation) ->
    decision.

    The LLM judge is only invoked when the rule-based decision is not
    already a hard block, and it can only escalate allow -> review ->
    block. A rule-based block is never downgraded.
    """

    extraction_result = extraction or extract_text(input_text)

    preprocessing_result = preprocess_text(
        extraction_result["extracted_text"]
    )

    processed_text = preprocessing_result["processed_text"]
    matches = scan_text(processed_text)
    risk = calculate_risk_score(matches)
    decision = make_decision(risk["risk_score"])

    llm_analysis = None

    if use_llm_judge and decision["action"] != "block":
        llm_analysis = analyze_with_llm(processed_text)
        decision = apply_llm_escalation(decision, llm_analysis)

    return SecurityReport(
        input_text=input_text,
        matches=matches,
        risk=risk,
        decision=DecisionReport(**decision),
        metadata={
            "input_type": source_type,
            "extraction": extraction_result,
            "preprocessing": preprocessing_result,
            "llm_analysis": llm_analysis,
            "processed_text": processed_text,
        }
    )


def analyze_text_security(input_text: str) -> SecurityReport:
    """Scan plain text input with the full security pipeline."""
    return analyze_security(input_text)
