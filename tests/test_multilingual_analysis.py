from backend.app.schemas import TranscriptSegment
from backend.app.services.risk_engine import analyze_transcript
from backend.risk_engine.normalizer import normalize_for_detection
from backend.services.language_support import detect_conversation_language


def analyze(text: str):
    return analyze_transcript([TranscriptSegment(id="sample", speaker="Caller", text=text)])[0]


def test_hinglish_bank_block_and_otp_are_detected_without_rewriting_evidence():
    original = "Sir aapka bank account block hone wala hai, OTP bata dijiye."

    analysis = analyze(original)

    assert analysis.detected_language == "Hinglish"
    assert {signal.name for signal in analysis.signals} == {"fear_threat", "credential_request"}
    assert all(signal.evidence == original for signal in analysis.signals)
    assert "share na karein" in analysis.recommendations[0]


def test_hinglish_kyc_link_and_verification_pressure_are_detected():
    analysis = analyze("Madam KYC expire ho gaya hai, is link par click karke verify kariye.")

    assert analysis.detected_language == "Hinglish"
    assert analysis.scam_type == "kyc_fraud"
    assert {signal.name for signal in analysis.signals} == {"suspicious_link", "identity_verification_pressure"}


def test_hinglish_job_registration_payment_is_classified_and_localized():
    analysis = analyze("Congratulations sir, aap job ke liye selected ho gaye ho. Registration ke liye 1500 rupees bhejne honge.")

    assert analysis.detected_language == "Hinglish"
    assert analysis.scam_type == "job_scam"
    assert {signal.name for signal in analysis.signals} == {"financial_request"}
    assert any("Pressure mein" in recommendation for recommendation in analysis.recommendations)


def test_hindi_aliases_normalize_for_matching_but_preserve_original_transcript():
    original = "मेरा अकाउंट ब्लॉक है, ओटीपी बताइए।"

    analysis = analyze(original)

    assert detect_conversation_language(original).language == "Hindi"
    assert "account" in normalize_for_detection(original)
    assert "otp" in normalize_for_detection(original)
    assert {signal.name for signal in analysis.signals} == {"fear_threat", "credential_request"}
    assert analysis.timeline[0].message == original
