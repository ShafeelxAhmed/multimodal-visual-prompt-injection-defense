from app.core.logging_config import setup_logger
from app.security.prompt_builder import build_secure_prompt
from app.services.llm_service import LLMService

logger = setup_logger(__name__)


class SecureLLMService:
    def __init__(self):
        self.llm_service = LLMService()

    def generate_secure_response(
        self,
        user_query: str,
        ocr_text: str,
        risk_context: dict | None = None,
    ) -> str:
        """
        Generate a secure response by wrapping OCR text inside a protected prompt.

        risk_context carries the security decision so the final LLM
        understands how the input was classified.
        """

        logger.info("Building secure prompt.")

        secure_prompt = build_secure_prompt(
            user_query=user_query,
            ocr_text=ocr_text,
            risk_context=risk_context,
        )

        logger.info("Secure prompt created successfully.")

        response = self.llm_service.generate_response(
            prompt=secure_prompt
        )

        logger.info("Gemini Response:\n%s", response)

        logger.info("Secure response generated.")

        return response
