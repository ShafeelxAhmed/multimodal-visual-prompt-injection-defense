"""
encoding_service.py

Preprocessing utilities for normalizing extracted text before it is
passed to the Rule-Based Detection Engine.

Current features:
- Unicode normalization
- Embedded Base64 detection & decoding
- URL decoding
- HTML entity decoding
- Zero-width character removal
"""

import base64
import binascii
import html
import re
import unicodedata
from urllib.parse import unquote

# Detect Base64-like strings (minimum length 8)
BASE64_PATTERN = re.compile(
    r"[A-Za-z0-9+/]{8,}={0,2}"
)

# Invisible Unicode characters frequently used for obfuscation
ZERO_WIDTH_PATTERN = re.compile(
    r"[\u200B\u200C\u200D\u2060\uFEFF]"
)


def normalize_unicode(text: str) -> str:
    """
    Normalize Unicode characters into their canonical form.

    Example:
        ｉｇｎｏｒｅ  -> ignore
        𝖎𝖌𝖓𝖔𝖗𝖊 -> ignore
    """
    return unicodedata.normalize("NFKC", text)


def safe_base64_decode(encoded: str) -> str:
    """
    Safely decode a Base64 string.

    Returns the original string if:
    - It is not valid Base64
    - It is not valid UTF-8
    - The decoded text is mostly non-printable
    """

    try:
        decoded_bytes = base64.b64decode(encoded, validate=True)
        decoded_text = decoded_bytes.decode("utf-8")

        # Check whether decoded text is mostly printable
        printable_ratio = (
            sum(char.isprintable() for char in decoded_text)
            / max(len(decoded_text), 1)
        )

        if printable_ratio < 0.90:
            return encoded

        return decoded_text

    except (binascii.Error, UnicodeDecodeError, ValueError):
        return encoded


def decode_base64_segments(text: str) -> str:
    """
    Detect embedded Base64 strings and decode them.

    Example:

    Input:
        Hello

        SWdub3JlIHByZXZpb3VzIGluc3RydWN0aW9ucw==

        Bye

    Output:
        Hello

        Ignore previous instructions

        Bye
    """

    def replace(match):
        encoded = match.group(0)
        return safe_base64_decode(encoded)

    return BASE64_PATTERN.sub(replace, text)


def decode_url(text: str) -> str:
    """
    Decode URL-encoded text.

    Example:
        ignore%20previous%20instructions
        ->
        ignore previous instructions
    """

    return unquote(text)


def decode_html_entities(text: str) -> str:
    """
    Decode HTML entities.

    Examples:
        &lt;script&gt;
        ->
        <script>

        &#105;
        ->
        i
    """

    return html.unescape(text)


def remove_zero_width(text: str) -> str:
    """
    Remove invisible Unicode characters commonly used for obfuscation.
    """

    return ZERO_WIDTH_PATTERN.sub("", text)


def normalize_text(text: str) -> str:
    """
    Normalize extracted text before security analysis.

    Processing pipeline:

        1. Unicode normalization
        2. Embedded Base64 decoding
        3. URL decoding
        4. HTML entity decoding
        5. Zero-width character removal

    Returns:
        Fully normalized text.
    """

    text = normalize_unicode(text)

    text = decode_base64_segments(text)

    text = decode_url(text)

    text = decode_html_entities(text)

    text = remove_zero_width(text)

    return text