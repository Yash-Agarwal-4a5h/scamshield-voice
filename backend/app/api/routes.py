"""Validated API routes with safe operational logging."""

import logging
from uuid import UUID

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
from fastapi.responses import Response

from ..schemas import AnalyzeRequest, Conversation, ConversationCreate, ProgressiveSegmentRequest, RealtimeSessionRequest, RealtimeSessionResponse, RecommendationRequest, RiskAnalysis, SafetyRecommendation, ServiceStatusResponse, TranscriptSegment, TranscriptionResponse, TranscriptionSegment, TtsRequest, VerificationResponse, VerifyCallerRequest
from ..services.conversation_store import ConversationStore
from ..services.risk_engine import analyze_transcript
from ..core.config import get_settings
from ..services.realtime_session import RealtimeSessionError, RealtimeSessionService
from ..services.verification import VerificationService
from ..services.recommendations import build_recommendation
from backend.services.speech_to_text import SpeechToTextError, SpeechToTextService
from backend.services.text_to_speech import TextToSpeechError, TextToSpeechService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api")
conversation_store = ConversationStore(ttl_seconds=get_settings().conversation_ttl_seconds)
speech_to_text_service = SpeechToTextService()
text_to_speech_service = TextToSpeechService()
realtime_session_service = RealtimeSessionService()
verification_service = VerificationService()


@router.post("/realtime/session", response_model=RealtimeSessionResponse)
def create_realtime_session(_: RealtimeSessionRequest) -> RealtimeSessionResponse:
    """Create an ephemeral browser credential; permanent keys never leave this server."""
    try:
        session = realtime_session_service.create_browser_session(get_settings().realtime_model)
    except RealtimeSessionError as error:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=error.message) from error
    return RealtimeSessionResponse(**session)


@router.post("/analyze/segment", response_model=RiskAnalysis)
def analyze_segment(request: ProgressiveSegmentRequest) -> RiskAnalysis:
    """Stateless incremental fallback for clients that keep rolling context locally."""
    analysis, _ = analyze_transcript([request.segment])
    return analysis


@router.post("/verify/caller", response_model=VerificationResponse)
def verify_caller(request: VerifyCallerRequest) -> VerificationResponse:
    result = verification_service.verify_caller_identity(**request.model_dump())
    return VerificationResponse(**result.__dict__)


@router.post("/recommendation", response_model=SafetyRecommendation)
def recommendation(request: RecommendationRequest) -> SafetyRecommendation:
    return build_recommendation(request.analysis)


@router.get("/demo/scenarios")
def demo_scenarios() -> list[dict[str, str]]:
    """Public metadata only; the offline frontend keeps deterministic demo content local."""
    return [
        {"id": "bank_otp", "title": "Bank OTP scam"},
        {"id": "kyc_fraud", "title": "Fake KYC scam"},
        {"id": "job_scam", "title": "Job scam"},
        {"id": "delivery_scam", "title": "Delivery scam"},
        {"id": "investment_scam", "title": "Investment scam"},
        {"id": "legitimate_bank", "title": "Legitimate bank support"},
    ]


@router.post("/analyze", response_model=RiskAnalysis)
def analyze(request: AnalyzeRequest) -> RiskAnalysis:
    logger.info("Analyzing transcript with %s segment(s)", len(request.transcript))
    analysis, _ = analyze_transcript(request.transcript)
    return analysis


@router.post("/demo/analyze", response_model=RiskAnalysis)
def analyze_demo() -> RiskAnalysis:
    demo_transcript = [
        TranscriptSegment(speaker="Caller", start_time_seconds=0, text="I am calling from your bank security team."),
        TranscriptSegment(speaker="Caller", start_time_seconds=8, text="Act now or your account will be suspended today."),
        TranscriptSegment(speaker="Caller", start_time_seconds=16, text="Tell me the OTP sent to your phone."),
    ]
    analysis, _ = analyze_transcript(demo_transcript)
    return analysis


@router.post("/transcribe", response_model=TranscriptionResponse)
async def transcribe(audio: UploadFile = File(...), language_hint: str | None = Form(default=None, max_length=20)) -> TranscriptionResponse:
    content_type = audio.content_type or ""
    max_bytes = speech_to_text_service.max_file_size_bytes
    audio_bytes = await audio.read(max_bytes + 1)
    await audio.close()
    logger.info("Received audio upload for transcription: content_type=%s byte_count=%s", content_type, len(audio_bytes))
    try:
        result = speech_to_text_service.transcribe(
            audio_bytes=audio_bytes,
            filename=audio.filename or "audio",
            content_type=content_type,
            language_hint=language_hint,
        )
    except SpeechToTextError as error:
        status_code = {
            "unsupported_audio_type": status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            "invalid_audio_content": status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            "empty_audio": status.HTTP_400_BAD_REQUEST,
            "audio_too_large": status.HTTP_413_CONTENT_TOO_LARGE,
            "unsupported_language": status.HTTP_422_UNPROCESSABLE_CONTENT,
            "transcription_not_configured": status.HTTP_503_SERVICE_UNAVAILABLE,
            "transcription_timeout": status.HTTP_504_GATEWAY_TIMEOUT,
        }.get(error.code, status.HTTP_502_BAD_GATEWAY)
        raise HTTPException(status_code=status_code, detail=error.message) from error
    return TranscriptionResponse(
        transcript=result.transcript,
        language=result.language,
        duration_seconds=result.duration_seconds,
        segments=[TranscriptionSegment(text=item.text, start_time_seconds=item.start_time_seconds, end_time_seconds=item.end_time_seconds) for item in result.segments],
    )


@router.post("/tts", response_model=None)
def text_to_speech(request: TtsRequest) -> Response | ServiceStatusResponse:
    logger.info("Received text-to-speech request: character_count=%s", len(request.text))
    try:
        audio = text_to_speech_service.synthesize(text=request.text, language=request.language)
    except TextToSpeechError as error:
        logger.warning("Text-to-speech fallback: code=%s", error.code)
        return ServiceStatusResponse(status="fallback", message=error.message)
    return Response(
        content=audio.audio_bytes,
        media_type=audio.content_type,
        headers={"Content-Disposition": "inline; filename=\"scamshield-safety-warning.mp3\"", "Cache-Control": "no-store"},
    )


@router.post("/conversations", response_model=Conversation, status_code=status.HTTP_201_CREATED)
def create_conversation(request: ConversationCreate) -> Conversation:
    logger.info("Creating in-memory conversation with %s segment(s)", len(request.transcript))
    conversation = conversation_store.create(request)
    analysis, _ = analyze_transcript(conversation.transcript)
    return conversation_store.set_analysis(conversation.id, analysis) or conversation


@router.post("/conversations/{conversation_id}/segments", response_model=RiskAnalysis)
def analyze_next_segment(conversation_id: UUID, request: ProgressiveSegmentRequest) -> RiskAnalysis:
    """Append a segment and return the complete, deterministic assessment context."""
    try:
        conversation = conversation_store.append_segment(conversation_id, request.segment)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error
    if conversation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found.")
    logger.info("Progressively analyzing conversation: segment_count=%s", len(conversation.transcript))
    analysis, _ = analyze_transcript(conversation.transcript)
    conversation_store.set_analysis(conversation_id, analysis)
    return analysis


@router.get("/conversations/{conversation_id}", response_model=Conversation)
def get_conversation(conversation_id: UUID) -> Conversation:
    conversation = conversation_store.get(conversation_id)
    if conversation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found.")
    return conversation
