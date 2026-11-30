"""
Text-to-Speech (TTS) tool using Edge-TTS (100% free, Microsoft Edge neural voices)
with automatic fallback to gTTS if Edge-TTS is unreachable.
"""

from __future__ import annotations

from pathlib import Path

import edge_tts
from gtts import gTTS
from moviepy.editor import AudioFileClip

from config.settings import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


class TTSTool:
    """Generates MP3 voiceover clips from text."""

    def __init__(self, voice: str | None = None):
        self.voice = voice or settings.tts_voice

    async def generate_audio(self, text: str, output_path: Path | str) -> tuple[Path, float]:
        """
        Generate an MP3 file for `text` at `output_path`.
        Returns (output_path, duration_seconds).
        """
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)

        try:
            communicate = edge_tts.Communicate(text=text, voice=self.voice)
            await communicate.save(str(out))
            logger.info("Edge-TTS audio generated", path=str(out), voice=self.voice)
        except Exception as exc:
            logger.warning("Edge-TTS failed, falling back to gTTS", error=str(exc))
            tts = gTTS(text=text, lang="en", slow=False)
            tts.save(str(out))

        with AudioFileClip(str(out)) as clip:
            duration = float(clip.duration)

        return out, duration
