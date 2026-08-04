from app.core.logging_config import setup_logger
from app.schemas.chat_schema import ChatResponse
from app.security.security_pipeline import analyze_security
from app.services.secure_llm_service import SecureLLMService

logger = setup_logger(__name__)

BLOCKED_MESSAGE = (
    "Request blocked. The input was detected as a prompt injection "
    "attack and was not processed."
)

REVIEW_MESSAGE = (
    "This input was flagged as suspicious. Review the security report "
    "and confirm to proceed, or cancel."
)


class ChatService:
    def __init__(self):
        self.secure_llm = SecureLLMService()

    def process_chat(
        self,
        user_query: str,
        extracted_text: str,
        *,
        source_type: str = "text",
        extraction: dict | None = None,
        confirmed: bool = False,
        use_llm_judge: bool = True,
    ) -> ChatResponse:
        """
        Process a chat request with the full security pipeline.

        - allow   -> answer normally
        - review  -> ask the user to confirm before answering
        - block   -> refuse; no LLM call is made
        """

        logger.info("Running security pipeline for chat request.")

        report = analyze_security(
            extracted_text,
            source_type=source_type,
            extraction=extraction,
            use_llm_judge=use_llm_judge,
        )

        decision = report.decision.action

        if decision == "block":
            logger.info("Chat input blocked by security pipeline.")
            return ChatResponse(
                response=BLOCKED_MESSAGE,
                decision="block",
                blocked=True,
                security_report=report,
            )

        if decision == "review" and not confirmed:
            logger.info("Chat input flagged for review; awaiting confirmation.")
            return ChatResponse(
                response=REVIEW_MESSAGE,
                decision="review",
                needs_confirmation=True,
                security_report=report,
            )

        risk_context = {
            "decision": report.decision.action,
            "risk_level": report.risk.risk_level,
            "risk_score": report.risk.risk_score,
            "judge_escalated": report.decision.judge_escalated,
            "confirmed": decision == "review" and confirmed,
        }

        logger.info("Generating secure response.")

        try:
            response = self.secure_llm.generate_secure_response(
                user_query=user_query,
                ocr_text=extracted_text,
                risk_context=risk_context,
            )
        except Exception as exc:
            logger.error("Chat processing failed: %s", exc)
            raise

        logger.info("Chat request processed successfully.")

        return ChatResponse(
            response=response,
            decision=decision,
            security_report=report,
        )
