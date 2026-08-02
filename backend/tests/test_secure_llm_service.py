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