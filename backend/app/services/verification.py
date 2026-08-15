"""Pluggable caller-verification service. Default MVP makes no external claims."""

from dataclasses import dataclass
from typing import Literal, Protocol


VerificationStatus = Literal["verified", "not_verified", "unknown", "unavailable"]


@dataclass(frozen=True)
class VerificationResult:
    status: VerificationStatus
    source: str | None
    matched_information: list[str]
    notes: str


class CallerVerificationProvider(Protocol):
    def verify(self, *, organization: str | None, department: str | None, phone_number: str | None, website: str | None, country: str | None) -> VerificationResult: ...


class UnconfiguredVerificationProvider:
    def verify(self, **_: object) -> VerificationResult:
        return VerificationResult(status="unknown", source=None, matched_information=[], notes="Caller identity could not be independently verified. Use the organization's official app, card, or website to find a contact channel.")


class VerificationService:
    def __init__(self, provider: CallerVerificationProvider | None = None) -> None:
        self.provider = provider or UnconfiguredVerificationProvider()

    def verify_caller_identity(self, **kwargs: object) -> VerificationResult:
        return self.provider.verify(**kwargs)
