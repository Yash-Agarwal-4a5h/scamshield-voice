"""Deterministic, explainable social-engineering risk scoring."""

from .detector import detect_signals
from .models import DetectedSignal, RiskScore, SignalDefinition
from .scorer import calculate_risk_score

__all__ = ["DetectedSignal", "RiskScore", "SignalDefinition", "calculate_risk_score", "detect_signals"]
