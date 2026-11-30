"""TC-12, TC-13, TC-14: End-to-end orchestrator, crash recovery, and security tests."""

import re
import subprocess
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

from src.models.brief import WeeklyBrief
from src.models.content import LinkedInPost, ReelScript, Scene
from src.models.video import VideoOutput
from src.orchestrator import Orchestrator
from src.utils.date_utils import get_current_week, get_last_7_days


def _make_mock_orchestrator(tmp_path, sample_scored_idea) -> Orchestrator:
    week_num, year = get_current_week()
    start_dt, end_dt = get_last_7_days()
    brief = WeeklyBrief(
        week_number=week_num,
        year=year,
        date_range_start=start_dt,
        date_range_end=end_dt,
        ideas=[sample_scored_idea],
        total_results_searched=10,
        total_after_filtering=5,
        tavily_calls_used=4,
    )
    linkedin = LinkedInPost(
        hook="Hook",
        body="Body",
        cta="CTA?",
        hashtags=["#AI", "#GenAI", "#DataScience"],
        full_post="Hook\nBody\nCTA?\n#AI #GenAI #DataScience",
        char_count=40,
        idea_title=sample_scored_idea.title,
    )
    reel = ReelScript(
        title="Reel",
        total_duration_seconds=30,
        hook_text="HOOK",
        scenes=[
            Scene(
                scene_number=i,
                duration_seconds=5,
                narration=f"Narration {i}",
                visual_description="Visual",
                text_overlay=f"TEXT {i}",
            )
            for i in range(1, 5)
        ],
        cta="Follow!",
        idea_title=sample_scored_idea.title,
    )
    video_out = VideoOutput(
        video_path=str(tmp_path / "video.mp4"),
        captions_srt_path=str(tmp_path / "captions.srt"),
        audio_path=str(tmp_path / "voiceover.mp3"),
        duration_seconds=20.0,
        resolution="1080x1920",
        file_size_mb=1.5,
        hashtags=["#AI", "#GenAI"],
        idea_title=sample_scored_idea.title,
    )

    research_agent = MagicMock()

    async def mock_research():
        wf = tmp_path / "weeks" / brief.folder_name
        wf.mkdir(parents=True, exist_ok=True)
        (wf / "brief.json").write_text(brief.model_dump_json(indent=2), encoding="utf-8")
        return brief

    research_agent.run = AsyncMock(side_effect=mock_research)

    content_agent = MagicMock()
    content_agent.run = AsyncMock(return_value=(linkedin, reel))

    video_agent = MagicMock()
    video_agent.run = AsyncMock(return_value=video_out)

    drive_uploader = MagicMock()
    drive_uploader.upload_week_folder.return_value = "https://drive.google.com/drive/folders/mock"

    memory_dir = tmp_path / "memory"
    memory_dir.mkdir(parents=True, exist_ok=True)
    (memory_dir / "user_log.md").write_text("# User Log\n", encoding="utf-8")
    (memory_dir / "agent_learnings.md").write_text("# Learnings\n", encoding="utf-8")

    return Orchestrator(
        research_agent=research_agent,
        content_agent=content_agent,
        video_agent=video_agent,
        drive_uploader=drive_uploader,
        state_dir=tmp_path,
        memory_dir=memory_dir,
        notify=False,
    )


@pytest.mark.asyncio
@pytest.mark.e2e
async def test_full_pipeline_end_to_end(tmp_path, sample_scored_idea):
    """TC-12: Full pipeline chains Agent 1 -> Agent 2 -> Agent 3 and updates user log."""
    orch = _make_mock_orchestrator(tmp_path, sample_scored_idea)
    video_out = await orch.run_full_pipeline(auto_select_idea=1)

    assert orch.get_status()["stage"] == "COMPLETE"
    assert video_out.resolution == "1080x1920"
    assert (orch.week_folder / "chosen_idea.json").exists()
    user_log = (orch.memory_dir / "user_log.md").read_text(encoding="utf-8")
    assert "RESEARCH_COMPLETE" in user_log
    assert "VIDEO_GENERATED" in user_log


@pytest.mark.asyncio
@pytest.mark.e2e
async def test_pipeline_resumes_after_crash(tmp_path, sample_scored_idea):
    """TC-13: Pipeline stuck at AWAITING_APPROVAL resumes directly at Agent 3."""
    orch = _make_mock_orchestrator(tmp_path, sample_scored_idea)
    orch._set_status("AWAITING_APPROVAL")

    final_stage = await orch.resume_from_state()

    assert final_stage == "COMPLETE"
    orch.research_agent.run.assert_not_called()
    orch.content_agent.run.assert_not_called()
    orch.video_agent.run.assert_called_once()


@pytest.mark.security
def test_no_secrets_in_tracked_files():
    """TC-14: Ensure .env is not tracked and no real API key patterns exist in git-tracked files."""
    repo_root = Path(__file__).parent.parent
    res = subprocess.run(
        ["git", "ls-files"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=True,
    )
    tracked = res.stdout.splitlines()
    assert ".env" not in tracked
    assert "service_account.json" not in tracked

    secret_patterns = [
        re.compile(r"AIza[0-9A-Za-z\-_]{35}"),
        re.compile(r"tvly-[A-Za-z0-9]{30,}"),
    ]
    for rel_path in tracked:
        if rel_path.startswith("tests/") or rel_path.endswith(".md"):
            continue
        p = repo_root / rel_path
        if p.is_file():
            content = p.read_text(encoding="utf-8", errors="ignore")
            for pat in secret_patterns:
                assert not pat.search(content), f"Potential secret found in {rel_path}"


@pytest.mark.security
def test_redact_text_scrubs_secrets():
    """Verify logger/error redactor masks Gemini, Tavily, and Telegram bot URLs."""
    from src.utils.logger import redact_text

    sample = (
        "Failed calling https://api.telegram.org/"
        + "bot123456789:"
        + ("A" * 35)
        + "/getMe with key "
        + ("AIza" + "0" * 35)
        + " and "
        + ("tvly-dev" + "0" * 24)
    )
    scrubbed = redact_text(sample)
    assert ("A" * 10) not in scrubbed
    assert "AIza" not in scrubbed
    assert "tvly-dev" not in scrubbed
    assert "[REDACTED]" in scrubbed


@pytest.mark.security
def test_setup_logging_and_redaction(capsys):
    """Verify structlog processor signature works end-to-end when setup_logging() is called."""
    from src.utils.logger import get_logger, setup_logging

    setup_logging("INFO")
    log = get_logger("test")
    fake_tg_url = "https://api.telegram.org/bot123456789:" + ("B" * 35) + "/getMe"
    log.info("checking token", url=fake_tg_url)
    captured = capsys.readouterr().out
    assert ("B" * 10) not in captured
    assert "[REDACTED]" in captured
