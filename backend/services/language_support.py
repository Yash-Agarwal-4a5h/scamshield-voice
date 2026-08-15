"""Small, deterministic language helpers for English, Hindi, and Hinglish."""

import re
from dataclasses import dataclass

DEVANAGARI_PATTERN = re.compile(r"[\u0900-\u097F]")
HINGLISH_MARKERS = ("aap", "aapka", "hai", "hain", "ho gaya", "hone wala", "dijiye", "kariye", "karke", "ke liye", "bhejne", "rupees", "madam", "sir")


@dataclass(frozen=True)
class LanguageDetection:
    language: str
    confidence: float


def detect_conversation_language(text: str) -> LanguageDetection:
    normalized = text.casefold()
    has_devanagari = bool(DEVANAGARI_PATTERN.search(text))
    marker_count = sum(marker in normalized for marker in HINGLISH_MARKERS)
    if has_devanagari and re.search(r"[a-zA-Z]", text):
        return LanguageDetection(language="Hinglish", confidence=0.8)
    if has_devanagari:
        return LanguageDetection(language="Hindi", confidence=0.9)
    if marker_count >= 2:
        return LanguageDetection(language="Hinglish", confidence=0.8)
    return LanguageDetection(language="English", confidence=0.8)


def localized_recommendations(language: str, needs_financial_warning: bool) -> list[str]:
    if language == "Hindi":
        recommendations = ["OTP, PIN, पासवर्ड, CVV या सत्यापन कोड साझा न करें।", "कॉल बंद करें और संस्था से उसके आधिकारिक नंबर या वेबसाइट के माध्यम से संपर्क करें।"]
        if needs_financial_warning:
            recommendations.append("दबाव में पैसे ट्रांसफर न करें और किसी भुगतान को मंज़ूरी न दें।")
        return recommendations
    if language == "Hinglish":
        recommendations = ["OTP, PIN, password, CVV ya verification code share na karein.", "Call band karke bank ya organisation se unke official number ya website par contact karein."]
        if needs_financial_warning:
            recommendations.append("Pressure mein paise transfer na karein aur payment approve na karein.")
        return recommendations
    recommendations = ["Do not share OTPs, passwords, PINs, CVVs, or verification codes.", "End the call and verify the organization using an official contact channel."]
    if needs_financial_warning:
        recommendations.append("Do not transfer money or approve a transaction under pressure.")
    return recommendations
