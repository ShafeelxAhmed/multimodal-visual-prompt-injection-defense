from app.core.logging_config import setup_logger
from app.services.secure_llm_service import SecureLLMService

logger = setup_logger(__name__)


class ChatService:
    def __init__(self):
        self.secure_llm = SecureLLMService()

    def process_chat(
        self,
        user_query: str,
        ocr_text: str,
    ) -> str:
        """
        Process a chat request securely.
        """

        logger.info("Processing chat request.")

        try:
            response = self.secure_llm.generate_secure_response(
                user_query=user_query,
                ocr_text=ocr_text,
            )

            logger.info("Chat request processed successfully.")

            return response

        except Exception as exc:
            logger.error(
                "Chat processing failed: %s",
                exc,
            )
            raise