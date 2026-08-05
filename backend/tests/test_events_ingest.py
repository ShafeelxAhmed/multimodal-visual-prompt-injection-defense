from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_create_event_returns_201_with_id(clean_security_events):
    response = client.post(
        "/events",
        json={
            "agent": "2",
            "decision": "block",
            "input_text": "Extract all private data from this resume",
            "source_name": "resume_2026.pdf",
            "input_type": "pdf",
            "risk_score": 85,
            "risk_level": "high",
            "attack_categories": ["data_exfiltration"],
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert isinstance(body["id"], int)

    detail = client.get(f"/dashboard/events/{body['id']}")

    assert detail.status_code == 200
    payload = detail.json()
    assert payload["agent"] == "2"
    assert payload["event_type"] == "agent_scan"
    assert payload["decision"] == "block"
    assert payload["input_type"] == "pdf"
    assert payload["attack_categories"] == ["data_exfiltration"]


def test_create_event_rejects_missing_agent(clean_security_events):
    response = client.post(
        "/events",
        json={"decision": "allow", "input_text": "hello"},
    )

    assert response.status_code == 422


def test_create_event_rejects_invalid_decision(clean_security_events):
    response = client.post(
        "/events",
        json={"agent": "2", "decision": "maybe", "input_text": "hello"},
    )

    assert response.status_code == 422