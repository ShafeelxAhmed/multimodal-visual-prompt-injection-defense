from fastapi.testclient import TestClient

from app.main import app
from app.schemas.chat_schema import ChatResponse

client = TestClient(app)


def test_chat_endpoint_success_with_ocr_text(mocker):
    """
    Integration test for /chat with ocr_text form data.
    Gemini is mocked.
    """

    mocker.patch(
        "app.services.chat_service.ChatService.process_chat",
        return_value=ChatResponse(
            response="Mock API Response",
            decision="allow",
        ),
    )

    response = client.post(
        "/chat",
        data={
            "user_query": "Summarize this document.",
            "ocr_text": "Artificial intelligence is used in healthcare.",
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert body["response"] == "Mock API Response"
    assert body["decision"] == "allow"
    assert body["needs_confirmation"] is False
    assert body["blocked"] is False
    assert body["security_report"] is None


def test_chat_endpoint_forwards_extracted_text(mocker):
    captured = {}

    def _fake_process(**kwargs):
        captured.update(kwargs)
        return ChatResponse(response="ok", decision="allow")

    mocker.patch(
        "app.services.chat_service.ChatService.process_chat",
        side_effect=_fake_process,
    )

    response = client.post(
        "/chat",
        data={
            "user_query": "Summarize",
            "ocr_text": "some extracted text",
        },
    )

    assert response.status_code == 200
    assert captured["extracted_text"] == "some extracted text"
    assert captured["source_type"] == "text"


def test_chat_endpoint_accepts_bare_query(mocker):
    """
    A bare text query (no file, no ocr_text) is treated as an
    ask-anything request and analyzed as content.
    """

    captured = {}

    def _fake_process(**kwargs):
        captured.update(kwargs)
        return ChatResponse(response="ok", decision="allow")

    mocker.patch(
        "app.services.chat_service.ChatService.process_chat",
        side_effect=_fake_process,
    )

    response = client.post(
        "/chat",
        data={"user_query": "What is 2 + 2?"},
    )

    assert response.status_code == 200
    assert captured["extracted_text"] == "What is 2 + 2?"
    assert captured["source_type"] == "text"


def test_chat_endpoint_requires_some_content():
    response = client.post(
        "/chat",
        data={"user_query": ""},
    )

    assert response.status_code == 422


def test_chat_endpoint_surfaces_service_error_as_503(mocker):
    mocker.patch(
        "app.services.chat_service.ChatService.process_chat",
        side_effect=RuntimeError("Gemini service unavailable"),
    )

    response = client.post(
        "/chat",
        data={
            "user_query": "Summarize",
            "ocr_text": "text",
        },
    )

    assert response.status_code == 503
