"""Provider-agnostic, in-memory text-to-speech service."""

import json
import os
from dataclasses import dataclass
from typing import Protocol
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from backend.services.security import validate_provider_base_url


class TextToSpeechError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class SynthesizedAudio:
    audio_bytes: bytes
    content_type: str = "audio/mpeg"


class TextToSpeechProvider(Protocol):
    def synthesize(self, *, text: str, language: str | None) -> SynthesizedAudio: ...


@dataclass(frozen=True)
class TextToSpeechSettings:
    timeout_seconds: int = 20
    api_key: str | None = None
    base_url: str | None = None
    model: str | None = None
    voice: str | None = None


def get_text_to_speech_settings() -> TextToSpeechSettings:
    return TextToSpeechSettings(
        timeout_seconds=int(os.getenv("TTS_TIMEOUT_SECONDS", "20")),
        api_key=os.getenv("TTS_API_KEY") or os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("TTS_BASE_URL") or os.getenv("OPENAI_BASE_URL"),
        model=os.getenv("TTS_MODEL", "gpt-4o-mini-tts"),
        voice=os.getenv("TTS_VOICE", "alloy"),
    )


class OpenAICompatibleTextToSpeechProvider:
    """OpenAI-compatible adapter that keeps provider credentials server-side."""

    def __init__(self, *, api_key: str, base_url: str, model: str, voice: str, timeout_seconds: int) -> None:
        self._api_key = api_key
        self._base_url = validate_provider_base_url(base_url)
        self._model = model
        self._voice = voice
        self._timeout_seconds = timeout_seconds

    def synthesize(self, *, text: str, language: str | None) -> SynthesizedAudio:
        payload = {"model": self._model, "voice": self._voice, "input": text, "response_format": "mp3"}
        request = Request(
            f"{self._base_url}/audio/speech",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Authorization": f"Bearer {self._api_key}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=self._timeout_seconds) as response:  # noqa: S310 - backend environment configuration only.
                audio_bytes = response.read()
        except TimeoutError as error:
            raise TextToSpeechError("tts_timeout", "Voice warning generation timed out. Please read the warning text instead.") from error
        except (HTTPError, URLError) as error:
            raise TextToSpeechError("tts_provider_error", "Voice warning generation is temporarily unavailable. Please read the warning text instead.") from error
        if not audio_bytes:
            raise TextToSpeechError("invalid_tts_response", "Voice warning generation returned no audio. Please read the warning text instead.")
        return SynthesizedAudio(audio_bytes=audio_bytes)


class TextToSpeechService:
    def __init__(self, provider: TextToSpeechProvider | None = None, settings: TextToSpeechSettings | None = None) -> None:
        self._settings = settings or get_text_to_speech_settings()
        self._provider = provider or self._build_provider()

    def _build_provider(self) -> TextToSpeechProvider | None:
        if not self._settings.api_key or not self._settings.base_url or not self._settings.model or not self._settings.voice:
            return None
        try:
            return OpenAICompatibleTextToSpeechProvider(
                api_key=self._settings.api_key,
                base_url=self._settings.base_url,
                model=self._settings.model,
                voice=self._settings.voice,
                timeout_seconds=self._settings.timeout_seconds,
            )
        except ValueError:
            return None

    def synthesize(self, *, text: str, language: str | None) -> SynthesizedAudio:
        if self._provider is None:
            raise TextToSpeechError("tts_not_configured", "Voice warning is unavailable. Please read the safety warning text.")
        return self._provider.synthesize(text=text, language=language)
