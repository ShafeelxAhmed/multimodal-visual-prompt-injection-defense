from app.security.resume_report_builder import build_resume_report
from app.security.resume_threat_analyzer import analyze_resume_threats
from app.security.security_pipeline import analyze_security


class ResumeAgent:
    """
    AI Resume Security Agent
    """

    def analyze_resume(self, extracted_text: str):

        security_report = analyze_security(extracted_text)

        resume_analysis = analyze_resume_threats(extracted_text)

        return build_resume_report(
            extracted_text=extracted_text,
            security_report=security_report,
            resume_analysis=resume_analysis,
        )