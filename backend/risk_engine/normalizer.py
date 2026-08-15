"""Temporary normalization for deterministic multilingual phrase detection."""

import re

EQUIVALENT_TERMS = {
    "ओटीपी": "otp", "otp": "otp", "अकाउंट": "account", "खाता": "account",
    "बैंक": "bank", "केवाईसी": "kyc", "ब्लॉक": "blocked", "ब्लॉक्ड": "blocked",
    "लिंक": "link", "क्लिक": "click", "वेरिफाई": "verify", "सत्यापित": "verify",
    "पिन": "pin", "पासवर्ड": "password", "सीवीवी": "cvv", "पैसे": "money", "भेजें": "send money",
}


def normalize_for_detection(text: str) -> str:
    """Return a matching-only representation; callers must retain original text."""
    normalized = text.casefold()
    for source, replacement in EQUIVALENT_TERMS.items():
        normalized = normalized.replace(source, replacement)
    return re.sub(r"\s+", " ", normalized).strip()
