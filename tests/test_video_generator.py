"""TC-09 & TC-10: Tests for Agent 3 (Video Generator Agent), TTS, and MoviePy composition."""

import math
import struct
import wave
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from moviepy.editor import VideoFileClip

from src.agents.video_generator_agent import VideoGeneratorAgent
from src.models.content import ReelScript, Scene
from src.models.video import VideoSpec
from src.tools.video_composer import VideoComposer


def _write_silent_wav(path: Path, duration_sec: float = 2.0, sample_rate: int = 16000) -> Path:
    """Create a valid PCM WAV file for offline video composition testing."""
    num_samples = int(duration_sec * sample_rate)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for i in range(num_samples):
            val = int(1000 * math.sin(2 * math.pi * 440 * i / sample_rate))
            frames.extend(struct.pack("<h", val))
        wf.writeframes(bytes(frames))
    return path


@pytest.mark.asyncio
@pytest.mark.integration
async def test_video_generation_pipeline(tmp_path, sample_scored_idea):
    """TC-09 & TC-10: Generates audio clips and composes a valid 1080x1920 MP4 + SRT."""
    script = ReelScript(
        title="Test AI Reel",
        total_duration_seconds=8,
        hook_text="AI BREAKTHROUGH",
        scenes=[
            Scene(
                scene_number=i,
                duration_seconds=3,
                narration=f"Scene {i} narration.",
                visual_description="Gradient",
                text_overlay=f"SCENE {i}",
            )
            for i in range(1, 5)
        ],
        cta="Follow for more!",
        idea_title=sample_scored_idea.title,
    )

    mock_tts = MagicMock()

    async def fake_generate_audio(text: str, out_path: Path):
        wav_path = Path(str(out_path).replace(".mp3", ".wav"))
        wav_path.parent.mkdir(parents=True, exist_ok=True)
        _write_silent_wav(wav_path, duration_sec=2.0)
        return wav_path, 2.0

    mock_tts.generate_audio = fake_generate_audio

    composer = VideoComposer(VideoSpec(width=1080, height=1920, fps=15))
    agent = VideoGeneratorAgent(tts_tool=mock_tts, composer=composer, api_key="test_key")
    agent.state_root = tmp_path
    agent._call_gemini_hashtags = lambda t, c, s: ["#AI", "#DataScience", "#GenAI"]

    video_out = await agent.run(reel_script=script, idea=sample_scored_idea)

    video_file = Path(video_out.video_path)
    assert video_file.exists()
    assert Path(video_out.captions_srt_path).exists()
    assert (agent.week_folder / "hashtags.txt").exists()

    with VideoFileClip(str(video_file)) as clip:
        assert clip.size == [1080, 1920]
        assert clip.audio is not None
        assert clip.duration >= 3.5

    # Also verify running with no arguments loads reel_script.json from week_folder
    (agent.week_folder / "reel_script.json").write_text(script.model_dump_json(), encoding="utf-8")
    video_out_from_disk = await agent.run()
    assert Path(video_out_from_disk.video_path).exists()
