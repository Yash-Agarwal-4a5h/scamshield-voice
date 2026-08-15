from backend.services.text_to_speech import SynthesizedAudio, TextToSpeechError, TextToSpeechService, TextToSpeechSettings


class MockTtsProvider:
    def __init__(self):
        self.call = None

    def synthesize(self, **kwargs):
        self.call = kwargs
        return SynthesizedAudio(audio_bytes=b"mock-audio", content_type="audio/mpeg")


def test_synthesizes_safety_warning_with_mocked_provider():
    provider = MockTtsProvider()
    service = TextToSpeechService(provider=provider, settings=TextToSpeechSettings())

    result = service.synthesize(text="Do not share your OTP.", language="en")

    assert result.audio_bytes == b"mock-audio"
    assert result.content_type == "audio/mpeg"
    assert provider.call == {"text": "Do not share your OTP.", "language": "en"}


def test_returns_controlled_error_when_tts_is_not_configured():
    service = TextToSpeechService(settings=TextToSpeechSettings())

    try:
        service.synthesize(text="Read this warning.", language=None)
    except TextToSpeechError as error:
        assert error.code == "tts_not_configured"
    else:
        raise AssertionError("Expected a controlled unavailable-provider error")
