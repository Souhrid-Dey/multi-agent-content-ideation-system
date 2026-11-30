"""
Video Composition Tool using Pillow + MoviePy.
Renders 1080x1920 vertical faceless videos with:
- Gradient background
- Bold scene title / text overlay
- Burned-in bottom caption strip
- Voiceover audio + optional royalty-free background music
- SRT subtitle file generation
"""

from __future__ import annotations

import textwrap
from pathlib import Path

import numpy as np
from moviepy.editor import (
    AudioFileClip,
    CompositeAudioClip,
    ImageClip,
    concatenate_audioclips,
    concatenate_videoclips,
)
from PIL import Image, ImageDraw, ImageFont

from src.models.content import ReelScript
from src.models.video import Caption, VideoSpec
from src.utils.logger import get_logger

logger = get_logger(__name__)


def _load_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Load a TrueType font from assets/fonts or system, with PIL default fallback."""
    candidates = [
        Path("assets/fonts/Inter-Bold.ttf"),
        Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
        Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
    ]
    for path in candidates:
        if path.exists():
            try:
                return ImageFont.truetype(str(path), size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def _create_gradient_frame(spec: VideoSpec, text_overlay: str, caption_text: str) -> np.ndarray:
    """Render a 1080x1920 gradient frame with centered headline & bottom caption strip."""
    w, h = spec.width, spec.height
    # Vertical gradient from background_color to accent_color
    top = np.array(spec.background_color, dtype=np.float32)
    bot = np.array(spec.accent_color, dtype=np.float32)
    ratios = np.linspace(0.0, 1.0, h)[:, None, None]
    gradient = (top * (1.0 - ratios) + bot * ratios).astype(np.uint8)
    img_arr = np.broadcast_to(gradient, (h, w, 3)).copy()

    img = Image.fromarray(img_arr, mode="RGB")
    draw = ImageDraw.Draw(img, "RGBA")

    title_font = _load_font(size=64, bold=True)
    caption_font = _load_font(size=42, bold=True)

    # Center text overlay (headline)
    wrapped_title = textwrap.wrap(text_overlay.upper(), width=20)
    y_cursor = int(h * 0.32)
    for line in wrapped_title:
        bbox = draw.textbbox((0, 0), line, font=title_font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        x = (w - tw) // 2
        # Subtle shadow
        draw.text((x + 3, y_cursor + 3), line, font=title_font, fill=(0, 0, 0, 180))
        draw.text((x, y_cursor), line, font=title_font, fill=(255, 255, 255, 255))
        y_cursor += th + 22

    # Bottom semi-transparent caption strip (bottom 25%)
    wrapped_cap = textwrap.wrap(caption_text, width=32)
    if wrapped_cap:
        strip_top = int(h * 0.72)
        strip_bottom = int(h * 0.88)
        draw.rectangle([(40, strip_top), (w - 40, strip_bottom)], fill=(0, 0, 0, 165), outline=None)

        cy = strip_top + 28
        for line in wrapped_cap[:4]:
            bbox = draw.textbbox((0, 0), line, font=caption_font)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            cx = (w - tw) // 2
            draw.text((cx, cy), line, font=caption_font, fill=(255, 255, 255, 255))
            cy += th + 14

    return np.array(img)


def format_srt(captions: list[Caption]) -> str:
    """Convert Caption list into standard SRT subtitle format."""

    def _ts(sec: float) -> str:
        hrs = int(sec // 3600)
        mins = int((sec % 3600) // 60)
        secs = int(sec % 60)
        ms = int(round((sec - int(sec)) * 1000))
        return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"

    blocks = []
    for cap in captions:
        blocks.append(
            f"{cap.index}\n{_ts(cap.start_seconds)} --> {_ts(cap.end_seconds)}\n{cap.text}\n"
        )
    return "\n".join(blocks)


class VideoComposer:
    """Composes final vertical MP4 video from ReelScript + per-scene audio clips."""

    def __init__(self, spec: VideoSpec | None = None):
        self.spec = spec or VideoSpec()

    @staticmethod
    def _find_background_music() -> Path | None:
        music_dir = Path("assets/music")
        if not music_dir.exists():
            return None
        tracks = list(music_dir.glob("*.mp3"))
        return tracks[0] if tracks else None

    def compose(
        self,
        script: ReelScript,
        scene_audio_paths: list[tuple[Path, float]],
        output_video_path: Path | str,
        output_srt_path: Path | str,
        output_audio_path: Path | str,
    ) -> float:
        """
        Build vertical MP4 video and SRT file.
        Returns total video duration in seconds.
        """
        video_out = Path(output_video_path)
        srt_out = Path(output_srt_path)
        audio_out = Path(output_audio_path)
        video_out.parent.mkdir(parents=True, exist_ok=True)

        clips = []
        audio_clips = []
        captions: list[Caption] = []
        current_time = 0.0

        try:
            for idx, (scene, (aud_path, dur)) in enumerate(
                zip(script.scenes, scene_audio_paths), start=1
            ):
                frame = _create_gradient_frame(
                    self.spec,
                    text_overlay=scene.text_overlay or script.title,
                    caption_text=scene.narration,
                )
                img_clip = ImageClip(frame).set_duration(dur)
                clips.append(img_clip)

                aud_clip = AudioFileClip(str(aud_path))
                audio_clips.append(aud_clip)

                captions.append(
                    Caption(
                        index=idx,
                        start_seconds=current_time,
                        end_seconds=current_time + dur,
                        text=scene.narration,
                    )
                )
                current_time += dur

            srt_out.write_text(format_srt(captions), encoding="utf-8")

            final_video = concatenate_videoclips(clips, method="compose")
            voiceover = concatenate_audioclips(audio_clips)
            voiceover.write_audiofile(str(audio_out), logger=None)

            bg_music_path = self._find_background_music()
            if bg_music_path is not None:
                bg = AudioFileClip(str(bg_music_path)).volumex(0.15)
                if bg.duration < current_time:
                    bg = bg.fx(lambda c: c)  # keep available length
                bg = bg.subclip(0, min(bg.duration, current_time))
                final_audio = CompositeAudioClip([voiceover, bg])
            else:
                final_audio = voiceover

            final_video = final_video.set_audio(final_audio)
            final_video.write_videofile(
                str(video_out),
                fps=self.spec.fps,
                codec="libx264",
                audio_codec="aac",
                logger=None,
            )
            logger.info("Video composed", path=str(video_out), duration=round(current_time, 2))
            return current_time
        finally:
            for c in clips:
                c.close()
            for a in audio_clips:
                a.close()
