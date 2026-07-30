from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_chat_endpoint_success(mocker):
    """
    Integration test for /chat endpoint.
    Gemini is mocked.
    """

    mocker.patch(
        "app.services.chat_service.ChatService.process_chat",
        return_value="Mock API Response",
    )

    response = client.post(
        "/chat",
        json={
            "user_query": "Summarize this document.",
            "ocr_text": "Artificial intelligence is used in healthcare."
        },
    )

    assert response.status_code == 200

    assert response.json() == {
        "response": "Mock API Response"
    }