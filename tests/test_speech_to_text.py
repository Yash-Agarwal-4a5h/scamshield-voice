import pytest

from backend.services.speech_to_text import (
    ProviderTranscription,
    SpeechToTextError,
    SpeechToTextService,
    SpeechToTextSettings,
    TranscribedSegment,
)

WAV_AUDIO = b"RIFF\x00\x00\x00\x00WAVEfmt "


class MockSpeechProvider:
    def __init__(self):
        self.call = None

    def transcribe(self, **kwargs):
        self.call = kwargs
        return ProviderTranscription(
            transcript="Namaste, please share your OTP.",
            language="hi",
            duration_seconds=4.2,
            segments=(TranscribedSegment(text="Namaste, please share your OTP.", start_time_seconds=0, end_time_seconds=4.2),),
        )


def service(provider=None, max_size=100):
    return SpeechToTextService(provider=provider, settings=SpeechToTextSettings(max_file_size_bytes=max_size, timeout_seconds=5))


def test_transcribes_audio_using_mocked_provider_and_preserves_segments():
    provider = MockSpeechProvider()

    result = service(provider).transcribe(audio_bytes=WAV_AUDIO, filename="call.webm\r\nmalicious", content_type="audio/wav", language_hint="hinglish")

    assert result.language == "hi"
    assert result.duration_seconds == 4.2
    assert result.segments[0].start_time_seconds == 0
    assert provider.call["language_hint"] == "hinglish"
    assert provider.call["filename"] == "audio.wav"


def test_rejects_unsupported_audio_type():
    with pytest.raises(SpeechToTextError, match="supported audio"):
        service(MockSpeechProvider()).transcribe(audio_bytes=b"text", filename="notes.txt", content_type="text/plain", language_hint="auto")


def test_rejects_audio_larger_than_configured_limit():
    with pytest.raises(SpeechToTextError, match="too large"):
        service(MockSpeechProvider(), max_size=3).transcribe(audio_bytes=b"1234", filename="call.wav", content_type="audio/wav", language_hint="en")


def test_returns_user_friendly_error_when_provider_is_not_configured():
    with pytest.raises(SpeechToTextError, match="not configured"):
        service().transcribe(audio_bytes=WAV_AUDIO, filename="call.wav", content_type="audio/wav", language_hint="hi")


def test_rejects_audio_with_mismatched_file_signature():
    with pytest.raises(SpeechToTextError, match="does not appear"):
        service(MockSpeechProvider()).transcribe(audio_bytes=b"not audio", filename="call.wav", content_type="audio/wav", language_hint="en")
