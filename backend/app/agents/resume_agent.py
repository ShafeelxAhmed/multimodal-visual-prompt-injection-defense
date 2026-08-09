from app.schemas.security_report import DecisionReport, RiskReport, SecurityReport
from app.security.resume_report_builder import build_resume_report
from app.security.resume_threat_analyzer import analyze_resume_threats
from app.security.security_pipeline import analyze_security


class ResumeAgent:
    """
    AI Resume Security Agent

    Runs the full security pipeline on an extracted resume. When
    `secure=False` (protection toggle OFF) the detection stages are
    skipped entirely and the report is built from a neutral,
    no-threat security result.
    """

    def analyze_resume(
        self,
        extracted_text: str,
        secure: bool = True,
    ) -> dict:
        """Analyze a resume and return the report dict."""

        report, _ = self._analyze(extracted_text, secure)

        return report

    def analyze_resume_with_report(
        self,
        extracted_text: str,
        secure: bool = True,
    ) -> tuple[dict, SecurityReport]:
        """
        Analyze a resume and return (report dict, SecurityReport).

        The SecurityReport is used by the API layer to record the
        event on the dashboard.
        """

        return self._analyze(extracted_text, secure)

    def _analyze(
        self,
        extracted_text: str,
        secure: bool,
    ) -> tuple[dict, SecurityReport]:

        if secure:
            security_report = analyze_security(extracted_text)
            resume_analysis = analyze_resume_threats(extracted_text)

        else:
            security_report = self._neutral_report(extracted_text)
            resume_analysis = {
                "detected": False,
                "count": 0,
                "findings": [],
            }

        report = build_resume_report(
            extracted_text=extracted_text,
            security_report=security_report,
            resume_analysis=resume_analysis,
        )

        return report, security_report

    def _neutral_report(self, extracted_text: str) -> SecurityReport:
        return SecurityReport(
            input_text=extracted_text,
            matches=[],
            risk=RiskReport(risk_score=0, risk_level="safe"),
            decision=DecisionReport(
                action="allow",
                reason="Protection toggle is OFF (insecure mode).",
            ),
            metadata={
                "input_type": "text",
                "insecure": True,
                "llm_analysis": None,
            },
        )
