"""Framework-independent models for the risk engine."""

from dataclasses import dataclass
from typing import Literal

Severity = Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]


@dataclass(frozen=True)
class SignalDefinition:
    name: str
    description: str
    severity: Severity
    weight: int
    phrases: tuple[str, ...]


@dataclass(frozen=True)
class DetectedSignal:
    name: str
    description: str
    severity: Severity
    evidence: str
    segment_id: str | None = None


@dataclass(frozen=True)
class ScoredSignal:
    signal: DetectedSignal
    contribution: int


@dataclass(frozen=True)
class RiskScore:
    score: int
    level: Severity
    contributions: tuple[ScoredSignal, ...]
    explanation: str
