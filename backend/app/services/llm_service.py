import os

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

from app.core.logging_config import setup_logger

load_dotenv()

logger = setup_logger(__name__)


class LLMService:
    def __init__(self):
        """Initialize Gemini client."""

        api_key = os.getenv("GEMINI_API_KEY")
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

        logger.info("Gemini client initialized successfully.")

    def generate_response(
        self,
        prompt: str,
        system_instruction: str | None = None,
    ) -> str:
        """
        Send a prompt to Gemini and return its response.
        """

        config = None

        if system_instruction:
            config = types.GenerateContentConfig(
                system_instruction=system_instruction
            )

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