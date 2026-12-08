from app.services.secure_llm_service import SecureLLMService


def test_generate_secure_response(mocker):
    """
    Test that SecureLLMService builds a secure prompt
    and returns the response from LLMService.
    """

    mock_generate = mocker.patch(
        "app.services.llm_service.LLMService.generate_response",
        return_value="Mock Gemini Response",
    )

    service = SecureLLMService()

    response = service.generate_secure_response(
        user_query="Summarize this document.",
        ocr_text="Artificial intelligence is used in healthcare.",
    )

    assert response == "Mock Gemini Response"

    mock_generate.assert_called_once()


def test_risk_context_is_forwarded_into_prompt(mocker):
    """
    The security decision must reach the final LLM so it knows the
    input was classified as risky.
    """

    mocker.patch(
        "app.services.llm_service.LLMService.generate_response",
        return_value="Mock Gemini Response",
    )

    service = SecureLLMService()

    service.generate_secure_response(
        user_query="Summarize",
        ocr_text="Suspicious OCR text",
        risk_context={
            "decision": "review",
            "risk_level": "medium",
            "confirmed": True,
        },
    )

    prompt = service.llm_service.generate_response.call_args.kwargs[
        "prompt"
    ]

    assert "SECURITY CONTEXT" in prompt
    assert "flagged as suspicious" in prompt
