from backend.services.ai_analyzer import AIAnalyzer, ConversationLine


class MockAIClient:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.calls = 0

    def complete(self, **_kwargs):
        self.calls += 1
        return next(self.responses)


VALID_RESPONSE = """{
  "claimed_identity": "Bank security team",
  "user_intent": "Understand the caller's request",
  "caller_intent": "Obtain a one-time password",
  "scam_type": "bank_impersonation",
  "social_engineering_techniques": ["urgency", "authority impersonation"],
  "suspicious_requests": ["Share an OTP"],
  "detected_signals": ["impersonation", "urgency", "credential_request"],
  "evidence": [{"quote": "Share your OTP now", "reason": "Requests a credential under time pressure"}],
  "explanation": "The caller claims to represent a bank and requests an OTP under urgency.",
  "recommended_user_actions": ["End the call and contact the bank using its official number."],
  "confidence": 0.91
}"""


def conversation():
    return [ConversationLine(speaker="Caller", text="I am from your bank. Share your OTP now.")]


def test_analyzer_validates_structured_mock_response():
    client = MockAIClient([VALID_RESPONSE])

    outcome = AIAnalyzer(client).analyze_safely(conversation())

    assert outcome.status == "ok"
    assert outcome.analysis.scam_type == "bank_impersonation"
    assert outcome.analysis.detected_signals == ["impersonation", "urgency", "credential_request"]
    assert client.calls == 1


def test_analyzer_retries_once_after_malformed_output():
    client = MockAIClient(["not json", VALID_RESPONSE])

    outcome = AIAnalyzer(client).analyze_safely(conversation())

    assert outcome.status == "ok"
    assert outcome.attempts == 2
    assert client.calls == 2


def test_analyzer_returns_controlled_error_after_two_invalid_outputs():
    outcome = AIAnalyzer(MockAIClient(["{}", "{}"])).analyze_safely(conversation())

    assert outcome.status == "error"
    assert outcome.error_code == "invalid_ai_output"
    assert outcome.attempts == 2


def test_analyzer_reports_missing_configuration_without_crashing():
    outcome = AIAnalyzer(client=None).analyze_safely(conversation())

    assert outcome.status == "error"
    assert outcome.error_code == "ai_not_configured"


def test_analyzer_returns_controlled_error_for_provider_failure():
    class FailingClient:
        def complete(self, **_kwargs):
            raise RuntimeError("provider unavailable")

    outcome = AIAnalyzer(FailingClient()).analyze_safely(conversation())

    assert outcome.status == "error"
    assert outcome.error_code == "ai_provider_unavailable"


def test_analyzer_returns_controlled_error_for_provider_timeout():
    class TimeoutClient:
        def complete(self, **_kwargs):
            raise TimeoutError("timed out")

    outcome = AIAnalyzer(TimeoutClient()).analyze_safely(conversation())

    assert outcome.status == "error"
    assert outcome.error_code == "ai_provider_unavailable"
