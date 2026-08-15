from backend.risk_engine import DetectedSignal, calculate_risk_score, detect_signals
from backend.risk_engine.config import SIGNAL_DEFINITIONS


def detected(name: str, evidence: str = "evidence") -> DetectedSignal:
    definition = SIGNAL_DEFINITIONS[name]
    return DetectedSignal(name=name, description=definition.description, severity=definition.severity, evidence=evidence)


def test_legitimate_conversation_remains_low_risk():
    signals = detect_signals([("1", "Hello, your appointment is confirmed for Tuesday at 10 AM.")])

    score = calculate_risk_score(signals)

    assert score.score == 0
    assert score.level == "LOW"


def test_low_risk_level():
    score = calculate_risk_score([detected("urgency")])

    assert score.score == 15
    assert score.level == "LOW"


def test_medium_risk_level():
    score = calculate_risk_score([detected("impersonation"), detected("urgency")])

    assert score.score == 35
    assert score.level == "MEDIUM"


def test_high_risk_level():
    score = calculate_risk_score([detected("credential_request"), detected("urgency")])

    assert score.score == 60
    assert score.level == "HIGH"


def test_critical_risk_level_for_otp_impersonation_and_urgency():
    signals = detect_signals([("1", "I am calling from your bank. Act now and share your OTP.")])

    score = calculate_risk_score(signals)

    assert score.score == 80
    assert score.level == "CRITICAL"
    assert {item.signal.name for item in score.contributions} == {"impersonation", "urgency", "credential_request"}


def test_identical_evidence_and_repeated_signal_do_not_double_count():
    score = calculate_risk_score([
        detected("credential_request", "Share your OTP"),
        detected("credential_request", "Share your OTP"),
        detected("credential_request", "Tell me the OTP again"),
    ])

    assert score.score == 45
    assert len(score.contributions) == 1


def test_score_is_capped_at_100_and_includes_contributions():
    score = calculate_risk_score([detected(name) for name in SIGNAL_DEFINITIONS])

    assert score.score == 100
    assert len(score.contributions) == len(SIGNAL_DEFINITIONS)
    assert "capped at 100" in score.explanation


def test_detector_finds_remote_access_and_unusual_payment_method():
    signals = detect_signals([("1", "Install AnyDesk and pay with a gift card.")])

    assert {signal.name for signal in signals} == {"remote_access_request", "unusual_payment_method"}


def test_financial_request_contributes_to_risk():
    signals = detect_signals([("1", "Please transfer money to complete the transaction.")])

    score = calculate_risk_score(signals)

    assert {signal.name for signal in signals} == {"financial_request"}
    assert score.score == 20


def test_legitimate_credential_safety_guidance_does_not_create_a_conflicting_signal():
    signals = detect_signals([("1", "Bank support says we will never ask for your OTP. Do not share it with anyone.")])

    score = calculate_risk_score(signals)

    assert signals == []
    assert score.level == "LOW"
