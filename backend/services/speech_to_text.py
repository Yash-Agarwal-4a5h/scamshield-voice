"""Provider-agnostic, in-memory speech-to-text service."""

import json
import os
import uuid
from dataclasses import dataclass
from typing import Protocol
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from backend.services.security import validate_provider_base_url


SUPPORTED_AUDIO_TYPES = {
    "audio/mpeg", "audio/mp3", "audio/wav", "audio/x-wav", "audio/mp4",
    "audio/x-m4a", "audio/webm", "audio/ogg", "audio/flac",
}
SUPPORTED_LANGUAGE_HINTS = {"auto", "en", "hi", "hinglish"}
AUDIO_FILENAMES = {
    "audio/mpeg": "audio.mp3", "audio/mp3": "audio.mp3", "audio/wav": "audio.wav", "audio/x-wav": "audio.wav",
    "audio/mp4": "audio.m4a", "audio/x-m4a": "audio.m4a", "audio/webm": "audio.webm", "audio/ogg": "audio.ogg", "audio/flac": "audio.flac",
}


class SpeechToTextError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class TranscribedSegment:
    text: str
    start_time_seconds: float | None = None
    end_time_seconds: float | None = None


@dataclass(frozen=True)
class ProviderTranscription:
    transcript: str
    language: str | None = None
    duration_seconds: float | None = None
    segments: tuple[TranscribedSegment, ...] = ()


class SpeechToTextProvider(Protocol):
    def transcribe(self, *, audio_bytes: bytes, filename: str, content_type: str, language_hint: str | None) -> ProviderTranscription: ...


@dataclass(frozen=True)
class SpeechToTextSettings:
    max_file_size_bytes: int = 25 * 1024 * 1024
    timeout_seconds: int = 30
    api_key: str | None = None
    base_url: str | None = None
    model: str | None = None


def get_speech_to_text_settings() -> SpeechToTextSettings:
    return SpeechToTextSettings(
        max_file_size_bytes=int(os.getenv("STT_MAX_FILE_SIZE_BYTES", str(25 * 1024 * 1024))),
        timeout_seconds=int(os.getenv("STT_TIMEOUT_SECONDS", "30")),
        api_key=os.getenv("STT_API_KEY") or os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("STT_BASE_URL") or os.getenv("OPENAI_BASE_URL"),
        model=os.getenv("STT_MODEL", "whisper-1"),
    )


class OpenAICompatibleSpeechToTextProvider:
    """OpenAI-compatible transcription adapter; credentials remain server-side."""

    def __init__(self, *, api_key: str, base_url: str, model: str, timeout_seconds: int) -> None:
        self._api_key = api_key
        self._base_url = validate_provider_base_url(base_url)
        self._model = model
        self._timeout_seconds = timeout_seconds

    def transcribe(self, *, audio_bytes: bytes, filename: str, content_type: str, language_hint: str | None) -> ProviderTranscription:
        boundary = f"----ScamShield{uuid.uuid4().hex}"
        fields = [("model", self._model), ("response_format", "verbose_json")]
        if language_hint and language_hint not in {"auto", "hinglish"}:
            fields.append(("language", language_hint))
        body = _multipart_body(boundary, fields, "file", filename, content_type, audio_bytes)
        request = Request(
            f"{self._base_url}/audio/transcriptions",
            data=body,
            headers={"Authorization": f"Bearer {self._api_key}", "Content-Type": f"multipart/form-data; boundary={boundary}"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=self._timeout_seconds) as response:  # noqa: S310 - backend environment configuration only.
                payload = json.loads(response.read().decode("utf-8"))
        except TimeoutError as error:
            raise SpeechToTextError("transcription_timeout", "Transcription timed out. Please try a shorter audio file.") from error
        except (HTTPError, URLError, json.JSONDecodeError, KeyError) as error:
            raise SpeechToTextError("transcription_provider_error", "The transcription service is temporarily unavailable. Please try again.") from error
        return _parse_provider_response(payload)


def _multipart_body(boundary: str, fields: list[tuple[str, str]], file_field: str, filename: str, content_type: str, audio_bytes: bytes) -> bytes:
    chunks: list[bytes] = []
    for key, value in fields:
        chunks.extend([f"--{boundary}\r\n".encode(), f'Content-Disposition: form-data; name="{key}"\r\n\r\n'.encode(), value.encode(), b"\r\n"])
    chunks.extend([
        f"--{boundary}\r\n".encode(),
        f'Content-Disposition: form-data; name="{file_field}"; filename="{filename}"\r\n'.encode(),
        f"Content-Type: {content_type}\r\n\r\n".encode(), audio_bytes, b"\r\n",
        f"--{boundary}--\r\n".encode(),
    ])
    return b"".join(chunks)


def _has_expected_audio_signature(content_type: str, audio_bytes: bytes) -> bool:
    if content_type in {"audio/mpeg", "audio/mp3"}:
        return audio_bytes.startswith(b"ID3") or (len(audio_bytes) > 1 and audio_bytes[0] == 0xFF and audio_bytes[1] in {0xFB, 0xF3, 0xF2})
    if content_type in {"audio/wav", "audio/x-wav"}:
        return audio_bytes.startswith(b"RIFF") and audio_bytes[8:12] == b"WAVE"
    if content_type in {"audio/mp4", "audio/x-m4a"}:
        return len(audio_bytes) >= 12 and audio_bytes[4:8] == b"ftyp"
    if content_type == "audio/webm":
        return audio_bytes.startswith(b"\x1a\x45\xdf\xa3")
    if content_type == "audio/ogg":
        return audio_bytes.startswith(b"OggS")
    if content_type == "audio/flac":
        return audio_bytes.startswith(b"fLaC")
    return False


def _parse_provider_response(payload: dict) -> ProviderTranscription:
    transcript = str(payload.get("text", "")).strip()
    if not transcript:
        raise SpeechToTextError("invalid_transcription_response", "The transcription service returned no usable transcript.")
    segments = tuple(
        TranscribedSegment(text=str(item["text"]).strip(), start_time_seconds=item.get("start"), end_time_seconds=item.get("end"))
        for item in payload.get("segments", []) if str(item.get("text", "")).strip()
    )
    duration = payload.get("duration")
    return ProviderTranscription(transcript=transcript, language=payload.get("language"), duration_seconds=float(duration) if duration is not None else None, segments=segments)


class SpeechToTextService:
    def __init__(self, provider: SpeechToTextProvider | None = None, settings: SpeechToTextSettings | None = None) -> None:
        self._settings = settings or get_speech_to_text_settings()
        self._provider = provider or self._build_provider()

    def _build_provider(self) -> SpeechToTextProvider | None:
        if not self._settings.api_key or not self._settings.base_url or not self._settings.model:
            return None
        try:
            return OpenAICompatibleSpeechToTextProvider(
                api_key=self._settings.api_key,
                base_url=self._settings.base_url,
                model=self._settings.model,
                timeout_seconds=self._settings.timeout_seconds,
            )
        except ValueError:
            return None

    @property
    def max_file_size_bytes(self) -> int:
        return self._settings.max_file_size_bytes

    def transcribe(self, *, audio_bytes: bytes, filename: str, content_type: str, language_hint: str | None) -> ProviderTranscription:
        if content_type not in SUPPORTED_AUDIO_TYPES:
            raise SpeechToTextError("unsupported_audio_type", "Upload a supported audio file such as MP3, WAV, M4A, WebM, OGG, or FLAC.")
        if not audio_bytes:
            raise SpeechToTextError("empty_audio", "The uploaded audio file is empty.")
        if len(audio_bytes) > self._settings.max_file_size_bytes:
            raise SpeechToTextError("audio_too_large", "The audio file is too large. Please upload a smaller file.")
        if not _has_expected_audio_signature(content_type, audio_bytes):
            raise SpeechToTextError("invalid_audio_content", "The uploaded file does not appear to match the selected audio type.")
        if language_hint and language_hint not in SUPPORTED_LANGUAGE_HINTS:
            raise SpeechToTextError("unsupported_language", "Choose auto, English, Hindi, or Hinglish for transcription.")
        if self._provider is None:
            raise SpeechToTextError("transcription_not_configured", "Speech-to-text is not configured. Use the text analysis fallback.")
        return self._provider.transcribe(audio_bytes=audio_bytes, filename=AUDIO_FILENAMES[content_type], content_type=content_type, language_hint=language_hint)
