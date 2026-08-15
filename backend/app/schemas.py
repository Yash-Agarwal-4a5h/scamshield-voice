"""Validated API contracts for ScamShield Voice."""

from datetime import datetime
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator


class RiskLevel(StrEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class TranscriptSegment(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    id: str = Field(default_factory=lambda: str(uuid4()), max_length=80)
    speaker: str = Field(default="Unknown", min_length=1, max_length=80)
    text: str = Field(min_length=1, max_length=5_000)
    start_time_seconds: float | None = Field(default=None, ge=0)
    end_time_seconds: float | None = Field(default=None, ge=0)

    @field_validator("end_time_seconds")
    @classmethod
    def end_time_must_follow_start(cls, end_time: float | None, info):
        start_time = info.data.get("start_time_seconds")
        if end_time is not None and start_time is not None and end_time < start_time:
            raise ValueError("end_time_seconds must be greater than start_time_seconds")
        return end_time


class RiskSignal(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    severity: RiskLevel
    contribution: int = Field(ge=0, le=100)
    explanation: str = Field(min_length=1, max_length=500)
    evidence: str = Field(min_length=1, max_length=1_000)
    segment_id: str | None = None


class TimelineEvent(BaseModel):
    segment_id: str
    speaker: str
    timestamp_seconds: float | None = Field(default=None, ge=0)
    message: str
    detected_signal: str | None = None
    risk_contribution: int = Field(default=0, ge=0, le=100)


class SafetyRecommendation(BaseModel):
    what_happened: str = Field(min_length=1, max_length=1_000)
    do_not: list[str] = Field(min_length=1, max_length=5)
    do: list[str] = Field(min_length=1, max_length=5)


class RiskAnalysis(BaseModel):
    risk_score: int = Field(ge=0, le=100)
    risk_level: RiskLevel
    scam_type: str = Field(min_length=1, max_length=100)
    confidence: float = Field(ge=0, le=1)
    detected_language: str = Field(min_length=1, max_length=30)
    signals: list[RiskSignal]
    explanation: str = Field(min_length=1, max_length=2_000)
    recommendations: list[str] = Field(min_length=1, max_length=5)
    timeline: list[TimelineEvent]


class Conversation(BaseModel):
    id: UUID
    title: str | None = Field(default=None, max_length=120)
    transcript: list[TranscriptSegment] = Field(min_length=1, max_length=500)
    created_at: datetime
    analysis: RiskAnalysis | None = None


class AnalyzeRequest(BaseModel):
    transcript: list[TranscriptSegment] = Field(min_length=1, max_length=500)
    language: str | None = Field(default=None, max_length=20)


class ConversationCreate(BaseModel):
    title: str | None = Field(default=None, max_length=120)
    transcript: list[TranscriptSegment] = Field(min_length=1, max_length=500)


class ProgressiveSegmentRequest(BaseModel):
    segment: TranscriptSegment


class TtsRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2_000)
    language: str | None = Field(default=None, max_length=20)


class TranscriptionSegment(BaseModel):
    text: str = Field(min_length=1, max_length=5_000)
    start_time_seconds: float | None = Field(default=None, ge=0)
    end_time_seconds: float | None = Field(default=None, ge=0)


class TranscriptionResponse(BaseModel):
    transcript: str = Field(min_length=1)
    language: str | None = None
    duration_seconds: float | None = Field(default=None, ge=0)
    segments: list[TranscriptionSegment] = Field(default_factory=list)


class ServiceStatusResponse(BaseModel):
    status: str
    message: str


class RealtimeSessionRequest(BaseModel):
    language: str | None = Field(default="auto", max_length=20)


class RealtimeSessionResponse(BaseModel):
    client_secret: str = Field(min_length=1)
    expires_at: int | None = None
    model: str


class VerifyCallerRequest(BaseModel):
    organization: str | None = Field(default=None, max_length=160)
    department: str | None = Field(default=None, max_length=160)
    phone_number: str | None = Field(default=None, max_length=40)
    website: str | None = Field(default=None, max_length=500)
    country: str | None = Field(default=None, max_length=80)


class VerificationResponse(BaseModel):
    status: str
    source: str | None = None
    matched_information: list[str] = Field(default_factory=list)
    notes: str


class RecommendationRequest(BaseModel):
    analysis: RiskAnalysis
