"""Deterministic capped score calculation with explicit score contributions."""

from collections.abc import Iterable

from .config import SIGNAL_DEFINITIONS
from .models import DetectedSignal, RiskScore, ScoredSignal


def _risk_level(score: int) -> str:
    if score >= 80:
        return "CRITICAL"
    if score >= 60:
        return "HIGH"
    if score >= 30:
        return "MEDIUM"
    return "LOW"


def calculate_risk_score(detected_signals: Iterable[DetectedSignal]) -> RiskScore:
    """Calculate a 0-100 score, counting each signal type at most once.

    Unknown signal names are ignored so external callers cannot alter the score.
    Evidence is normalized before deduplication, preventing identical evidence from
    accumulating score. The total is capped at 100.
    """
    contributions: list[ScoredSignal] = []
    seen_signal_names: set[str] = set()
    seen_evidence: set[tuple[str, str]] = set()

    for signal in detected_signals:
        definition = SIGNAL_DEFINITIONS.get(signal.name)
        evidence_key = (signal.name, signal.evidence.casefold().strip())
        if definition is None or signal.name in seen_signal_names or evidence_key in seen_evidence:
            continue
        contributions.append(ScoredSignal(signal=signal, contribution=definition.weight))
        seen_signal_names.add(signal.name)
        seen_evidence.add(evidence_key)

    score = min(100, sum(item.contribution for item in contributions))
    if contributions:
        summary = ", ".join(item.signal.name.replace("_", " ") for item in contributions)
        explanation = f"Risk score {score}/100 is based on: {summary}. Each configured signal is counted once and the total is capped at 100."
    else:
        explanation = "Risk score 0/100 because no configured social-engineering signals were detected. This does not prove a conversation is safe."
    return RiskScore(score=score, level=_risk_level(score), contributions=tuple(contributions), explanation=explanation)
