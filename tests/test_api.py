from fastapi.testclient import TestClient

from backend.app.api import routes as routes_module
from backend.app.main import app
from backend.services.text_to_speech import SynthesizedAudio, TextToSpeechError
from backend.app.services.realtime_session import RealtimeSessionError
from backend.app.services.verification import VerificationResult

client = TestClient(app)


def transcript_payload(text: str = "I am calling from your bank. Share your OTP now or your account will be suspended."):
    return {"transcript": [{"speaker": "Caller", "start_time_seconds": 0, "text": text}]}


def test_health_reports_service_status():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_analyze_returns_explainable_critical_risk():
    response = client.post("/api/analyze", json=transcript_payload())

    body = response.json()
    assert response.status_code == 200
    assert body["risk_score"] >= 80
    assert body["risk_level"] == "CRITICAL"
    assert body["scam_type"] == "banking_credential_scam"
    assert any(signal["name"] == "credential_request" for signal in body["signals"])
    assert body["timeline"][0]["risk_contribution"] > 0


def test_analyze_rejects_empty_transcript():
    response = client.post("/api/analyze", json={"transcript": []})

    assert response.status_code == 422


def test_analyze_rejects_missing_or_malformed_segment_fields():
    missing_transcript = client.post("/api/analyze", json={})
    empty_segment = client.post("/api/analyze", json={"transcript": [{"speaker": "Caller", "text": ""}]})

    assert missing_transcript.status_code == 422
    assert empty_segment.status_code == 422


def test_demo_analysis_is_available_without_credentials():
    response = client.post("/api/demo/analyze")

    assert response.status_code == 200
    assert response.json()["risk_level"] == "CRITICAL"


def test_transcribe_rejects_non_audio_upload():
    response = client.post("/api/transcribe", files={"audio": ("notes.txt", b"not audio", "text/plain")})

    assert response.status_code == 415


def test_transcribe_rejects_empty_audio_and_invalid_language_hint():
    empty_audio = client.post("/api/transcribe", files={"audio": ("call.wav", b"", "audio/wav")})
    invalid_language = client.post("/api/transcribe", data={"language_hint": "fr"}, files={"audio": ("call.wav", b"RIFF\x00\x00\x00\x00WAVEfmt ", "audio/wav")})

    assert empty_audio.status_code == 400
    assert invalid_language.status_code == 422


def test_transcribe_rejects_content_type_spoofed_file():
    response = client.post("/api/transcribe", files={"audio": ("call.wav", b"not-a-wave-file", "audio/wav")})

    assert response.status_code == 415


def test_tts_returns_safe_fallback_when_not_configured():
    response = client.post("/api/tts", json={"text": "End the call and contact your bank."})

    assert response.status_code == 200
    assert response.json()["status"] == "fallback"


def test_tts_rejects_empty_or_missing_text():
    empty_text = client.post("/api/tts", json={"text": ""})
    missing_text = client.post("/api/tts", json={})

    assert empty_text.status_code == 422
    assert missing_text.status_code == 422


def test_tts_streams_audio_from_mocked_provider(monkeypatch):
    class MockService:
        def synthesize(self, *, text, language):
            return SynthesizedAudio(audio_bytes=b"audio", content_type="audio/mpeg")

    monkeypatch.setattr(routes_module, "text_to_speech_service", MockService())
    response = client.post("/api/tts", json={"text": "Warning. Do not share verification codes.", "language": "en"})

    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/mpeg"
    assert response.content == b"audio"


def test_tts_provider_failure_returns_safe_text_fallback(monkeypatch):
    class FailingService:
        def synthesize(self, *, text, language):
            raise TextToSpeechError("tts_provider_error", "Voice warning is temporarily unavailable. Please read the warning text instead.")

    monkeypatch.setattr(routes_module, "text_to_speech_service", FailingService())
    response = client.post("/api/tts", json={"text": "Warning. End the call."})

    assert response.status_code == 200
    assert response.json()["status"] == "fallback"


def test_conversation_can_be_created_and_retrieved():
    created = client.post("/api/conversations", json={"title": "Potential bank call", **transcript_payload()})

    assert created.status_code == 201
    conversation_id = created.json()["id"]
    fetched = client.get(f"/api/conversations/{conversation_id}")

    assert fetched.status_code == 200
    assert fetched.json()["id"] == conversation_id


def test_missing_conversation_returns_not_found():
    response = client.get("/api/conversations/00000000-0000-0000-0000-000000000000")

    assert response.status_code == 404


def test_realtime_session_fails_safely_without_configuration(monkeypatch):
    class Unavailable:
        def create_browser_session(self, model):
            raise RealtimeSessionError("realtime_not_configured", "Live realtime is not configured. Use Demo Mode or connect a backend provider.")

    monkeypatch.setattr(routes_module, "realtime_session_service", Unavailable())
    response = client.post("/api/realtime/session", json={})

    assert response.status_code == 503
    assert "Demo Mode" in response.json()["detail"]


def test_realtime_session_returns_only_ephemeral_credential(monkeypatch):
    class Available:
        def create_browser_session(self, model):
            return {"client_secret": "ephemeral-secret", "expires_at": 123, "model": model}

    monkeypatch.setattr(routes_module, "realtime_session_service", Available())
    response = client.post("/api/realtime/session", json={})

    assert response.status_code == 200
    assert response.json()["client_secret"] == "ephemeral-secret"
    assert "OPENAI_API_KEY" not in response.text


def test_verification_unknown_does_not_invent_evidence():
    response = client.post("/api/verify/caller", json={"organization": "Example Bank"})

    assert response.status_code == 200
    assert response.json()["status"] == "unknown"
    assert response.json()["matched_information"] == []


def test_verification_success_uses_injected_provider(monkeypatch):
    class Verified:
        def verify(self, **kwargs):
            return VerificationResult("verified", "Official directory", ["example.org"], "Matched an official record.")

    from backend.app.services.verification import VerificationService
    monkeypatch.setattr(routes_module, "verification_service", VerificationService(Verified()))
    response = client.post("/api/verify/caller", json={"organization": "Example"})

    assert response.status_code == 200
    assert response.json()["status"] == "verified"


def test_demo_scenarios_include_investment_and_legitimate_paths():
    response = client.get("/api/demo/scenarios")

    assert response.status_code == 200
    assert {item["id"] for item in response.json()} >= {"investment_scam", "legitimate_bank"}


def test_recommendation_never_requests_sensitive_credentials():
    analysis = client.post("/api/analyze", json=transcript_payload()).json()
    response = client.post("/api/recommendation", json={"analysis": analysis})

    assert response.status_code == 200
    assert "Do not share OTPs" in response.json()["do_not"][0]
