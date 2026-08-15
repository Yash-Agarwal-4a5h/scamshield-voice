"""Adapter from the reusable risk engine to API response schemas."""

from backend.risk_engine import calculate_risk_score, detect_signals
from backend.risk_engine.normalizer import normalize_for_detection
from backend.services.language_support import detect_conversation_language, localized_recommendations

from ..schemas import RiskAnalysis, RiskLevel, RiskSignal, SafetyRecommendation, TimelineEvent, TranscriptSegment


def _scam_type(signal_names: set[str], normalized_transcript: str) -> str:
    if "job" in normalized_transcript and "financial_request" in signal_names:
        return "job_scam"
    if "kyc" in normalized_transcript and "identity_verification_pressure" in signal_names:
        return "kyc_fraud"
    if {"impersonation", "credential_request"}.issubset(signal_names):
        return "banking_credential_scam"
    if "credential_request" in signal_names:
        return "credential_phishing"
    if "financial_request" in signal_names or "unusual_payment_method" in signal_names:
        return "payment_or_transfer_scam"
    return "suspicious_conversation"


def analyze_transcript(transcript: list[TranscriptSegment]) -> tuple[RiskAnalysis, SafetyRecommendation]:
    detected = detect_signals((segment.id, segment.text) for segment in transcript)
    score = calculate_risk_score(detected)
    original_transcript = " ".join(segment.text for segment in transcript)
    language = detect_conversation_language(original_transcript).language
    normalized_transcript = normalize_for_detection(original_transcript)
    scored_by_segment: dict[str, list] = {segment.id: [] for segment in transcript}
    signals = []

    for item in score.contributions:
        signal = item.signal
        api_signal = RiskSignal(
            name=signal.name,
            severity=RiskLevel(signal.severity),
            contribution=item.contribution,
            explanation=signal.description,
            evidence=signal.evidence,
            segment_id=signal.segment_id,
        )
        signals.append(api_signal)
        if signal.segment_id:
            scored_by_segment[signal.segment_id].append(api_signal)

    timeline = [
        TimelineEvent(
            segment_id=segment.id,
            speaker=segment.speaker,
            timestamp_seconds=segment.start_time_seconds,
            message=segment.text,
            detected_signal=", ".join(signal.name for signal in scored_by_segment[segment.id]) or None,
            risk_contribution=sum(signal.contribution for signal in scored_by_segment[segment.id]),
        )
        for segment in transcript
    ]
    signal_names = {signal.name for signal in signals}
    needs_financial_warning = "financial_request" in signal_names or "unusual_payment_method" in signal_names
    recommendations = localized_recommendations(language, needs_financial_warning)

    confidence = 0.25 if not signals else min(0.97, round(0.45 + (len(signals) * 0.1), 2))
    analysis = RiskAnalysis(
        risk_score=score.score,
        risk_level=RiskLevel(score.level),
        scam_type=_scam_type(signal_names, normalized_transcript),
        confidence=confidence,
        detected_language=language,
        signals=signals,
        explanation=f"{score.explanation} This deterministic prototype assessment is not certainty.",
        recommendations=recommendations,
        timeline=timeline,
    )
    safety = SafetyRecommendation(
        what_happened=analysis.explanation,
        do_not=[recommendations[0], "Do not act under pressure."],
        do=recommendations[1:],
    )
    return analysis, safety
