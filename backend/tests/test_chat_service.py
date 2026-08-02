from app.services.chat_service import ChatService


def test_process_chat(mocker):
    """
    Test that ChatService delegates processing
    to SecureLLMService.
    """

    mock_secure = mocker.patch(
        "app.services.secure_llm_service.SecureLLMService.generate_secure_response",
        return_value="Secure Response",
    )

    service = ChatService()

    response = service.process_chat(
        user_query="Summarize this document.",
        ocr_text="Artificial intelligence is used in healthcare.",
    )

    assert response == "Secure Response"

    mock_secure.assert_called_once_with(
        user_query="Summarize this document.",
        ocr_text="Artificial intelligence is used in healthcare.",
    )