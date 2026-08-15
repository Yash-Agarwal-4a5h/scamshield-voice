from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def create_conversation():
    response = client.post("/api/conversations", json={
        "title": "Progressive bank-scam demo",
        "transcript": [{"id": "segment-1", "speaker": "Caller", "start_time_seconds": 0, "text": "Hello, I'm calling from your bank."}],
    })
    assert response.status_code == 201
    return response.json()


def append(conversation_id, segment_id, timestamp, text):
    return client.post(f"/api/conversations/{conversation_id}/segments", json={
        "segment": {"id": segment_id, "speaker": "Caller", "start_time_seconds": timestamp, "text": text},
    })


def test_progressive_analysis_escalates_risk_and_returns_full_timeline():
    conversation = create_conversation()

    assert conversation["analysis"]["risk_score"] == 20
    assert conversation["analysis"]["risk_level"] == "LOW"

    second = append(conversation["id"], "segment-2", 5, "We detected suspicious activity.")
    assert second.status_code == 200
    assert second.json()["risk_score"] == 35
    assert second.json()["risk_level"] == "MEDIUM"

    third = append(conversation["id"], "segment-3", 10, "Your account will be blocked today.")
    assert third.status_code == 200
    assert third.json()["risk_score"] == 60
    assert third.json()["risk_level"] == "HIGH"

    fourth = append(conversation["id"], "segment-4", 15, "Tell me the OTP you received.")
    assert fourth.status_code == 200
    assert fourth.json()["risk_score"] == 100
    assert fourth.json()["risk_level"] == "CRITICAL"
    assert len(fourth.json()["timeline"]) == 4


def test_repeated_signal_does_not_increase_progressive_score():
    conversation = create_conversation()
    first_update = append(conversation["id"], "segment-2", 5, "Act now to avoid delays.")
    repeated_update = append(conversation["id"], "segment-3", 10, "This is urgent, so act now.")

    assert first_update.json()["risk_score"] == 35
    assert repeated_update.json()["risk_score"] == 35
    assert len(repeated_update.json()["signals"]) == 2


def test_duplicate_segment_id_is_rejected():
    conversation = create_conversation()
    response = append(conversation["id"], "segment-1", 4, "Act now.")

    assert response.status_code == 409
