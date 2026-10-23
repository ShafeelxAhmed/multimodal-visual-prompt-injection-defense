import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

from app.core.gemini_keys import get_next_key, rate_limit_wait, get_keys_count, peek_keys_masked
from app.core.logging_config import setup_logger

load_dotenv()

logger = setup_logger(__name__)


class LLMService:
    def __init__(self):
        """Initialize Gemini client with key rotation (5 keys)."""

        # Use rotating key pool; keep legacy GEMINI_API_KEY as fallback
        api_key = get_next_key()
        model_name = os.getenv("GEMINI_MODEL")

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY is not configured."
            )

        if not model_name:
            raise ValueError(
                "GEMINI_MODEL is not configured."
            )

        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name
        self.api_key = api_key

        logger.info(f"Gemini client initialized successfully. Keys available: {get_keys_count()} ({peek_keys_masked()})")

    def _rotate_client(self):
        """Rotate to next API key and rebuild client (for 429 retry)."""
        from app.core.gemini_keys import get_next_key
        new_key = get_next_key()
        self.client = genai.Client(api_key=new_key)
        self.api_key = new_key
        logger.info(f"Rotated Gemini key to {new_key[:8]}...")

    def generate_response(
        self,
        prompt: str,
        system_instruction: str | None = None,
    ) -> str:
        """
        Send a prompt to Gemini and return its response. Handles rotation + rate limit.
        """

        config = None

        if system_instruction:
            config = types.GenerateContentConfig(
                system_instruction=system_instruction
            )

        # Rate limit: wait before each call (few minutes as requested)
        rate_limit_wait()

        try:
            logger.info("Sending request to Gemini...")

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=config,
            )

            if not response.text:
                logger.error("Gemini returned an empty response.")
                raise RuntimeError(
                    "Gemini returned an empty response."
                )

            logger.info("Received response from Gemini.")

            return response.text

        except errors.ServerError as exc:
            logger.error(
                "Gemini service unavailable: %s",
                exc,
            )

            raise RuntimeError(
                "Gemini service is temporarily unavailable. Please try again later."
            ) from exc

        except errors.APIError as exc:
            msg = str(exc).lower()
            # Retry once with next key on quota/rate limit
            if "429" in msg or "quota" in msg or "rate" in msg:
                logger.warning(f"Gemini quota/429 hit, rotating key and retrying: {exc}")
                try:
                    self._rotate_client()
                    # Brief backoff before retry
                    time.sleep(5)
                    response = self.client.models.generate_content(
                        model=self.model_name,
                        contents=prompt,
                        config=config,
                    )
                    if not response.text:
                        raise RuntimeError("Gemini returned an empty response on retry.")
                    logger.info("Received response from Gemini on retry.")
                    return response.text
                except Exception as retry_exc:
                    logger.error(f"Retry also failed: {retry_exc}")
                    raise RuntimeError(f"Gemini API request failed after retry: {retry_exc}") from retry_exc
            logger.error(
                "Gemini API request failed: %s",
                exc,
            )

            raise RuntimeError(
                f"Gemini API request failed: {exc}"
            ) from exc

    def generate_multimodal_response(
        self,
        text: str,
        *,
        inline_bytes: bytes | None = None,
        mime_type: str | None = None,
        system_instruction: str | None = None,
    ) -> str:
        """
        Send text and/or a raw inline document (image or PDF) to Gemini.

        The model is natively multimodal (gemini-3.1-flash-lite accepts
        image and PDF inputs), so the raw file bytes are passed through
        without any OCR/text extraction.
        """

        config = None

        if system_instruction:
            config = types.GenerateContentConfig(
                system_instruction=system_instruction
            )

        parts = []

        if text.strip():
            parts.append(types.Part(text=text))

        if inline_bytes:
            if not mime_type:
                logger.error("Multimodal request missing mime type.")
                raise RuntimeError(
                    "Multimodal request is missing a mime type."
                )

            parts.append(
                types.Part(
                    inline_data=types.Blob(
                        mime_type=mime_type,
                        data=inline_bytes,
                    )
                )
            )

        if not parts:
            logger.error("Multimodal request has no content.")
            raise RuntimeError(
                "Multimodal request has no content."
            )

        # Rate limit before multimodal call
        rate_limit_wait()

        try:
            logger.info("Sending multimodal request to Gemini...")

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=types.Content(parts=parts),
                config=config,
            )

            if not response.text:
                logger.error("Gemini returned an empty response.")
                raise RuntimeError(
                    "Gemini returned an empty response."
                )

            logger.info("Received multimodal response from Gemini.")

            return response.text

        except errors.ServerError as exc:
            logger.error(
                "Gemini service unavailable: %s",
                exc,
            )

            raise RuntimeError(
                "Gemini service is temporarily unavailable. Please try again later."
            ) from exc

        except errors.APIError as exc:
            msg = str(exc).lower()
            if "429" in msg or "quota" in msg or "rate" in msg:
                logger.warning(f"Gemini quota/429 hit (multimodal), rotating and retrying: {exc}")
                try:
                    self._rotate_client()
                    time.sleep(5)
                    response = self.client.models.generate_content(
                        model=self.model_name,
                        contents=types.Content(parts=parts),
                        config=config,
                    )
                    if not response.text:
                        raise RuntimeError("Gemini returned an empty response on retry.")
                    logger.info("Received multimodal response from Gemini on retry.")
                    return response.text
                except Exception as retry_exc:
                    logger.error(f"Retry also failed: {retry_exc}")
                    raise RuntimeError(f"Gemini API request failed after retry: {retry_exc}") from retry_exc
            logger.error(
                "Gemini API request failed: %s",
                exc,
            )

            raise RuntimeError(
                f"Gemini API request failed: {exc}"
            ) from exc

    def generate_multimodal_response(
        self,
        text: str,
        *,
        inline_bytes: bytes | None = None,
        mime_type: str | None = None,
        system_instruction: str | None = None,
    ) -> str:
        """
        Send text and/or a raw inline document (image or PDF) to Gemini.

        The model is natively multimodal (gemini-3.1-flash-lite accepts
        image and PDF inputs), so the raw file bytes are passed through
        without any OCR/text extraction.
        """

        config = None

        if system_instruction:
            config = types.GenerateContentConfig(
                system_instruction=system_instruction
            )

        parts = []

        if text.strip():
            parts.append(types.Part(text=text))

        if inline_bytes:
            if not mime_type:
                logger.error("Multimodal request missing mime type.")
                raise RuntimeError(
                    "Multimodal request is missing a mime type."
                )

            parts.append(
                types.Part(
                    inline_data=types.Blob(
                        mime_type=mime_type,
                        data=inline_bytes,
                    )
                )
            )

        if not parts:
            logger.error("Multimodal request has no content.")
            raise RuntimeError(
                "Multimodal request has no content."
            )

        try:
            logger.info("Sending multimodal request to Gemini...")

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=types.Content(parts=parts),
                config=config,
            )

            if not response.text:
                logger.error("Gemini returned an empty response.")
                raise RuntimeError(
                    "Gemini returned an empty response."
                )

            logger.info("Received multimodal response from Gemini.")

            return response.text

        except errors.ServerError as exc:
            logger.error(
                "Gemini service unavailable: %s",
                exc,
            )

            raise RuntimeError(
                "Gemini service is temporarily unavailable. Please try again later."
            ) from exc

        except errors.APIError as exc:
            logger.error(
                "Gemini API request failed: %s",
                exc,
            )

            raise RuntimeError(
                f"Gemini API request failed: {exc}"
            ) from exc