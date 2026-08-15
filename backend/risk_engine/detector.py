"""Phrase-based signal detection for the hackathon MVP."""

from collections.abc import Iterable

from .config import SIGNAL_DEFINITIONS
from .models import DetectedSignal
from .normalizer import normalize_for_detection

NEGATED_CREDENTIAL_CONTEXT = ("never ask", "will never ask", "do not share", "don't share", "should not share")


def _is_credential_safety_guidance(signal_name: str, text: str) -> bool:
    return signal_name == "credential_request" and any(phrase in text for phrase in NEGATED_CREDENTIAL_CONTEXT)


def detect_signals(segments: Iterable[tuple[str, str]]) -> list[DetectedSignal]:
    """Detect each configured signal once, retaining its first evidence segment."""
    detected: list[DetectedSignal] = []
    found_names: set[str] = set()
    seen_evidence: set[tuple[str, str]] = set()

    for segment_id, text in segments:
        normalized_text = normalize_for_detection(text)
        for definition in SIGNAL_DEFINITIONS.values():
            if definition.name in found_names:
                continue
            if _is_credential_safety_guidance(definition.name, normalized_text):
                continue
            if not any(phrase in normalized_text for phrase in definition.phrases):
                continue
            evidence_key = (definition.name, normalized_text)
            if evidence_key in seen_evidence:
                continue
            detected.append(DetectedSignal(
                name=definition.name,
                description=definition.description,
                severity=definition.severity,
                evidence=text,
                segment_id=segment_id,
            ))
            found_names.add(definition.name)
            seen_evidence.add(evidence_key)
    return detected
