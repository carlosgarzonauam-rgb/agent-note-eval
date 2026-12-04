"""
TTS service with ElevenLabs as primary and OpenAI TTS as fallback.

Priority:
  1. ElevenLabs (if ELEVENLABS_API_KEY is set) — best quality, multilingual
  2. OpenAI TTS  (if OPENAI_API_KEY is set)   — good fallback
  3. Error if neither is configured
"""
import logging
from pathlib import Path

from app.config import settings

logger = logging.getLogger(__name__)

AUDIO_CACHE_DIR = Path(__file__).parent.parent / "audio_cache"
AUDIO_CACHE_DIR.mkdir(exist_ok=True)


def get_audio_path(session_id: str) -> Path:
    return AUDIO_CACHE_DIR / f"{session_id}.mp3"


def audio_exists(session_id: str) -> bool:
    return get_audio_path(session_id).exists()


def generate_tts(text: str, language: str, session_id: str) -> Path:
    """
    Generate TTS audio for the given text and cache it.
    Safe to call multiple times — returns cached file if it exists.
    """
    output_path = get_audio_path(session_id)
    if output_path.exists():
        return output_path

    if settings.elevenlabs_api_key and not settings.elevenlabs_api_key.startswith("your_"):
        logger.info(f"Generating audio via ElevenLabs for session {session_id}")
        try:
            return _generate_elevenlabs(text, language, output_path)
        except Exception as exc:
            logger.warning(f"ElevenLabs failed ({exc}), falling back to OpenAI TTS")

    if settings.openai_api_key:
        logger.info(f"Generating audio via OpenAI TTS for session {session_id}")
        return _generate_openai(text, output_path)

    raise RuntimeError(
        "No TTS provider configured. "
        "Set ELEVENLABS_API_KEY (preferred) or OPENAI_API_KEY in .env."
    )


def _generate_elevenlabs(text: str, language: str, output_path: Path) -> Path:
    from elevenlabs.client import ElevenLabs

    voice_id = (
        settings.elevenlabs_voice_es
        if language == "es"
        else settings.elevenlabs_voice_en
    )

    client = ElevenLabs(api_key=settings.elevenlabs_api_key)
    audio_chunks = client.text_to_speech.convert(
        voice_id=voice_id,
        text=text,
        model_id="eleven_multilingual_v2",
        output_format="mp3_44100_128",
    )

    with open(output_path, "wb") as f:
        for chunk in audio_chunks:
            f.write(chunk)

    return output_path


def _generate_openai(text: str, output_path: Path) -> Path:
    from openai import OpenAI

    client = OpenAI(api_key=settings.openai_api_key)
    response = client.audio.speech.create(
        model="tts-1-hd",
        voice="nova",
        input=text,
    )
    response.stream_to_file(str(output_path))
    return output_path
