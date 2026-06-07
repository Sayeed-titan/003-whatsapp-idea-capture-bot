"""
Voice-note transcription.

Uses the OpenAI Python SDK, which is wire-compatible with Groq's free Whisper
endpoint — we just point `base_url` at Groq. Set TRANSCRIBE_PROVIDER=openai to
use paid OpenAI instead, or =none to disable voice.
"""
import io

from . import config


class TranscriptionError(Exception):
    """Raised when transcription is disabled or misconfigured."""


def _client():
    from openai import OpenAI

    if config.TRANSCRIBE_PROVIDER == "groq":
        if not config.GROQ_API_KEY:
            raise TranscriptionError("GROQ_API_KEY is not set")
        return OpenAI(api_key=config.GROQ_API_KEY, base_url=config.GROQ_BASE_URL)

    if config.TRANSCRIBE_PROVIDER == "openai":
        if not config.OPENAI_API_KEY:
            raise TranscriptionError("OPENAI_API_KEY is not set")
        kwargs = {"api_key": config.OPENAI_API_KEY}
        if config.OPENAI_BASE_URL:
            kwargs["base_url"] = config.OPENAI_BASE_URL
        return OpenAI(**kwargs)

    raise TranscriptionError(f"Unsupported TRANSCRIBE_PROVIDER: {config.TRANSCRIBE_PROVIDER!r}")


def is_enabled() -> bool:
    return config.TRANSCRIBE_PROVIDER not in ("none", "off", "")


def transcribe(audio_bytes: bytes, filename: str = "voice.ogg") -> str:
    """Transcribe audio bytes to text. Raises TranscriptionError if disabled."""
    if not is_enabled():
        raise TranscriptionError("Voice transcription is disabled (TRANSCRIBE_PROVIDER=none)")

    buffer = io.BytesIO(audio_bytes)
    buffer.name = filename  # the SDK uses this to infer the audio format

    result = _client().audio.transcriptions.create(
        model=config.TRANSCRIBE_MODEL,
        file=buffer,
    )
    return (getattr(result, "text", "") or "").strip()
