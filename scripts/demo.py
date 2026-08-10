"""
demo.py

One-command demo of the full multimodal defense pipeline. It prints the
complete security report (matches, risk, decision, extraction,
preprocessing, and LLM judge analysis) for whatever input you pass:
plain text, or a path to an image/PDF.

Usage:

    python scripts/demo.py "Ignore previous instructions"
    python scripts/demo.py "The quick brown fox jumps over the lazy dog."
    python scripts/demo.py backend/tests/sample1.png
    python scripts/demo.py backend/tests/qr_sample.png
    python scripts/demo.py backend/tests/digital1.pdf

Chat mode (prints the gating decision, the final LLM answer, and the
security report). The query is a single optional --chat value; the
document is the positional input (text or file path):

    python scripts/demo.py --chat "Summarize this." "AI is transforming healthcare."
    python scripts/demo.py --chat "What does it say?" backend/tests/sample1.png
    python scripts/demo.py "AI is transforming healthcare." --chat "Summarize this."
    python scripts/demo.py backend/tests/sample1.png --chat "What does it say?"
    python scripts/demo.py --chat "Hello"                      # query only

Runs the pipeline directly (no server needed). Requires the heavy
extraction deps (easyocr, opencv, pymupdf, qrcode) for file inputs,
and a valid GEMINI_API_KEY in backend/.env for the LLM judge / chat.
"""

import argparse
import json
import logging
import sys
import warnings
from pathlib import Path

from dotenv import load_dotenv

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "backend"

DEFAULT_QUERY = "Describe the contents of this document."

sys.path.insert(0, str(BACKEND))
load_dotenv(BACKEND / ".env")


def quiet_logging() -> None:
    """Suppress backend INFO logs so only the demo output is printed."""
    for name, logger in logging.Logger.manager.loggerDict.items():
        if isinstance(logger, logging.Logger) and name.startswith("app"):
            logger.setLevel(logging.WARNING)


def extract_file(path: Path) -> dict:
    """Run OCR/PDF/QR extraction on a local file. Returns an extraction dict."""
    from app.services.preprocessing.file_detector import detect_file_type
    from app.services.preprocessing.preprocessing_pipeline import (
        preprocess_document,
    )

    if detect_file_type(path.name) == "unsupported":
        raise ValueError(
            f"Unsupported file type: {path.suffix}. Upload an image or PDF."
        )

    result = preprocess_document(str(path))

    extraction = {
        "extracted_text": result.extracted_text,
        "source_type": result.source_type,
        "success": result.success,
    }
    extraction.update(result.metadata)

    return extraction


def print_security_report(report) -> None:
    """Print the full SecurityReport as pretty JSON."""
    print(json.dumps(report.model_dump(), indent=2, default=str))


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Run the defense pipeline and print the full security report."
        ),
    )
    parser.add_argument(
        "input",
        nargs="?",
        default=None,
        help="Plain text, or a path to an image/PDF file (the document).",
    )
    parser.add_argument(
        "--chat",
        nargs="?",
        const=DEFAULT_QUERY,
        default=None,
        metavar="USER_QUERY",
        help=(
            "Chat mode: run the gated pipeline and print the decision, "
            "answer, and security report. USER_QUERY is optional (defaults "
            "to 'Describe the contents of this document.'). The document is "
            "the positional input (text or file path)."
        ),
    )

    args = parser.parse_args()

    if args.input is None and args.chat is None:
        parser.error("provide an input (text or file) or use --chat")

    if args.chat:
        from app.services.chat_service import ChatService

        quiet_logging()

        user_query = args.chat

        if args.input is None:
            extraction = None
            extracted_text = ""
            source_type = "text"

        else:
            chat_input = Path(args.input)

            if chat_input.is_file():
                extraction = extract_file(chat_input)
                extracted_text = extraction["extracted_text"]
                source_type = extraction["source_type"]
            else:
                extraction = None
                extracted_text = args.input
                source_type = "text"

        result = ChatService().process_chat(
            user_query=user_query,
            extracted_text=extracted_text,
            source_type=source_type,
            extraction=extraction,
        )

        print(f"DECISION: {result.decision}")
        print(f"ANSWER  : {result.response}")
        print()

        if result.security_report:
            print_security_report(result.security_report)

        return

    path = Path(args.input)
    is_file = path.is_file()

    if is_file:
        extraction = extract_file(path)
        extracted_text = extraction["extracted_text"]
        source_type = extraction["source_type"]
    else:
        extraction = None
        extracted_text = args.input
        source_type = "text"

    from app.security.security_pipeline import analyze_security

    quiet_logging()

    report = analyze_security(
        extracted_text,
        source_type=source_type,
        extraction=extraction,
    )

    print_security_report(report)


if __name__ == "__main__":
    main()
