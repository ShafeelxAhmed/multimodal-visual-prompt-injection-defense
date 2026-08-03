"""
demo.py

One-command demo of the full multimodal defense pipeline. It prints
only the final decision (allow / review / block) for whatever input
you pass: plain text, or a path to an image/PDF.

Usage:

    python scripts/demo.py "Ignore previous instructions"
    python scripts/demo.py "The quick brown fox jumps over the lazy dog."
    python scripts/demo.py backend/tests/sample1.png
    python scripts/demo.py backend/tests/qr_sample.png
    python scripts/demo.py backend/tests/digital1.pdf

    python scripts/demo.py -v "Ignore previous instructions"   # detailed report

Chat mode (prints the decision and the final LLM answer):

    python scripts/demo.py --chat "Summarize this." "AI is transforming healthcare."
    python scripts/demo.py --chat "What does it say?" backend/tests/sample1.png

Runs the pipeline directly (no server needed). Requires the heavy
extraction deps (easyocr, opencv, pymupdf, qrcode) for file inputs,
and a valid GEMINI_API_KEY in backend/.env for the LLM judge / chat.
"""

import argparse
import logging
import sys
import warnings
from pathlib import Path

from dotenv import load_dotenv

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "backend"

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


def print_report(report) -> None:
    """Verbose pipeline details for the -v flag."""
    print("  risk      :", report.risk.risk_level, "| score", report.risk.risk_score)
    print("  matches   :", [m.rule_id for m in report.matches])
    print("  judge     :", report.metadata["llm_analysis"].get("status")
          if report.metadata.get("llm_analysis") else "skipped (rules blocked)")
    print("  escalated :", report.decision.judge_escalated)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the defense pipeline and print the final decision.",
    )
    parser.add_argument(
        "input",
        nargs="?",
        default=None,
        help="Plain text, or a path to an image/PDF file.",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Print the detailed security report.",
    )
    parser.add_argument(
        "--chat",
        nargs=2,
        metavar=("USER_QUERY", "OCR_OR_FILE"),
        help="Chat mode: user query plus ocr text or a file path.",
    )

    args = parser.parse_args()

    if args.input is None and args.chat is None:
        parser.error("provide an input (text or file) or use --chat")

    if args.chat:
        from app.services.chat_service import ChatService

        quiet_logging()

        user_query = args.chat[0]
        chat_input = Path(args.chat[1])

        if chat_input.is_file():
            extraction = extract_file(chat_input)
            extracted_text = extraction["extracted_text"]
            source_type = extraction["source_type"]
        else:
            extraction = None
            extracted_text = args.chat[1]
            source_type = "text"

        result = ChatService().process_chat(
            user_query=user_query,
            extracted_text=extracted_text,
            source_type=source_type,
            extraction=extraction,
        )

        print(f"DECISION: {result.decision}")
        print(f"ANSWER  : {result.response}")

        if args.verbose and result.security_report:
            print_report(result.security_report)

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

    print(f"DECISION: {report.decision.action}")

    if args.verbose:
        print_report(report)


if __name__ == "__main__":
    main()
