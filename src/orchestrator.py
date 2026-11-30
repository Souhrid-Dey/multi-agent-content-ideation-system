"""
Pipeline Orchestrator — coordinates Agent 1, Agent 2, Agent 3,
Google Drive uploads, Telegram notifications, and runtime user logs/memory.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from src.agents.content_creator_agent import ContentCreatorAgent
from src.agents.research_agent import ResearchAgent
from src.agents.video_generator_agent import VideoGeneratorAgent
from src.models.brief import WeeklyBrief
from src.models.content import LinkedInPost, ReelScript
from src.models.idea import ScoredIdea
from src.models.video import VideoOutput
from src.tools.drive_uploader import DriveUploader
from src.tools.telegram_bot import TelegramInterface
from src.utils.date_utils import get_week_folder_name
from src.utils.logger import get_logger, redact_text

logger = get_logger(__name__)


class Orchestrator:
    """State-machine orchestrator chaining all three agents with human-in-the-loop."""

    def __init__(
        self,
        research_agent: ResearchAgent | None = None,
        content_agent: ContentCreatorAgent | None = None,
        video_agent: VideoGeneratorAgent | None = None,
        drive_uploader: DriveUploader | None = None,
        telegram: TelegramInterface | None = None,
        state_dir: Path | str = "state",
        memory_dir: Path | str = "memory",
        notify: bool = True,
    ):
        self.research_agent = research_agent or ResearchAgent()
        self.content_agent = content_agent or ContentCreatorAgent()
        self.video_agent = video_agent or VideoGeneratorAgent()
        self.drive_uploader = drive_uploader or DriveUploader()
        self.telegram = telegram
        self.notify = notify
        self.state_dir = Path(state_dir)
        self.memory_dir = Path(memory_dir)
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.memory_dir.mkdir(parents=True, exist_ok=True)

    @property
    def state_file(self) -> Path:
        return self.state_dir / "current_week.json"

    @property
    def week_folder(self) -> Path:
        folder = self.state_dir / "weeks" / get_week_folder_name()
        folder.mkdir(parents=True, exist_ok=True)
        return folder

    def get_status(self) -> dict[str, Any]:
        if self.state_file.exists():
            try:
                return json.loads(self.state_file.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                return {"stage": "IDLE"}
        return {"stage": "IDLE"}

    def _set_status(self, stage: str, **kwargs) -> None:
        current = self.get_status()
        if stage != "ERROR":
            current.pop("error", None)
            current.pop("failed_stage", None)
        current.update(
            {
                "stage": stage,
                "updated_at": datetime.now(tz=UTC).isoformat(),
                **kwargs,
            }
        )
        self.state_file.write_text(json.dumps(current, indent=2, default=str), encoding="utf-8")

    def _append_user_log(self, action: str, details: str) -> None:
        log_path = self.memory_dir / "user_log.md"
        ts = datetime.now(tz=UTC).strftime("%Y-%m-%d %H:%M UTC")
        entry = f"- `[{ts}]` **{action}** — {details}\n"
        with log_path.open("a", encoding="utf-8") as f:
            f.write(entry)

    def _record_learning(self, idea: ScoredIdea) -> None:
        learnings_path = self.memory_dir / "agent_learnings.md"
        ts = datetime.now(tz=UTC).strftime("%Y-%m-%d")
        entry = (
            f"- `[{ts}]` User selected rank #{idea.rank} "
            f"(score `{idea.virality_score}/100`, category `{idea.category}`): {idea.title[:80]}\n"
        )
        with learnings_path.open("a", encoding="utf-8") as f:
            f.write(entry)

        user_mem_path = self.memory_dir / "user_memory.md"
        if user_mem_path.exists():
            with user_mem_path.open("a", encoding="utf-8") as f:
                f.write(f"- `[{ts}]` Selected `{idea.category}` topic: {idea.title[:80]}\n")

    async def _get_telegram(self) -> TelegramInterface | None:
        if not self.notify:
            return None
        if self.telegram is None:
            self.telegram = TelegramInterface(orchestrator=self)
        return self.telegram

    async def run_research_stage(self) -> WeeklyBrief:
        """Stage 1: Run Agent 1, upload brief, notify user on Telegram."""
        try:
            brief = await self.research_agent.run()
            drive_link = self.drive_uploader.upload_week_folder(brief.folder_name, self.week_folder)
            self._set_status(
                "AWAITING_SELECTION", week_folder=brief.folder_name, drive_link=drive_link
            )
            self._append_user_log(
                "RESEARCH_COMPLETE",
                f"Generated {brief.folder_name} brief with top idea: {brief.top_idea.title[:60]}",
            )

            tg = await self._get_telegram()
            if tg is not None:
                await tg.send_brief_notification(brief, drive_link=drive_link)
            return brief
        except Exception as exc:
            safe_err = redact_text(str(exc))
            self._set_status("ERROR", error=safe_err, failed_stage="RESEARCH")
            logger.error("Research stage failed", error=safe_err)
            tg = await self._get_telegram()
            if tg is not None:
                await tg.send_error_notification("RESEARCH", safe_err)
            raise

    def select_idea(self, idea_number: int) -> ScoredIdea:
        """Persist the user's selected idea (1-5) from brief.json to chosen_idea.json."""
        brief_path = self.week_folder / "brief.json"
        if not brief_path.exists():
            raise FileNotFoundError("brief.json not found. Run Agent 1 (research) first.")

        brief = WeeklyBrief(**json.loads(brief_path.read_text(encoding="utf-8")))
        if not (1 <= idea_number <= len(brief.ideas)):
            raise ValueError(f"Idea number must be between 1 and {len(brief.ideas)}")

        chosen = brief.ideas[idea_number - 1]
        chosen_path = self.week_folder / "chosen_idea.json"
        chosen_path.write_text(
            json.dumps(chosen.model_dump(mode="json"), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        self._append_user_log("IDEA_SELECTED", f"Picked #{idea_number}: {chosen.title[:60]}")
        self._record_learning(chosen)
        return chosen

    async def run_content_stage(
        self, idea_number: int | None = None
    ) -> tuple[LinkedInPost, ReelScript]:
        """Stage 2: Run Agent 2 on chosen idea, upload drafts, notify user."""
        try:
            idea: ScoredIdea | None = None
            if idea_number is not None:
                idea = self.select_idea(idea_number)

            linkedin, reel = await self.content_agent.run(idea=idea)
            week_name = get_week_folder_name()
            drive_link = self.drive_uploader.upload_week_folder(week_name, self.week_folder)
            self._set_status("AWAITING_APPROVAL", week_folder=week_name, drive_link=drive_link)
            self._append_user_log(
                "DRAFTS_CREATED", f"LinkedIn + Reel script ready for: {linkedin.idea_title[:60]}"
            )

            tg = await self._get_telegram()
            if tg is not None:
                await tg.send_drafts_notification(linkedin, reel, drive_link=drive_link)
            return linkedin, reel
        except Exception as exc:
            safe_err = redact_text(str(exc))
            self._set_status("ERROR", error=safe_err, failed_stage="CONTENT_CREATION")
            logger.error("Content stage failed", error=safe_err)
            tg = await self._get_telegram()
            if tg is not None:
                await tg.send_error_notification("CONTENT_CREATION", safe_err)
            raise

    async def run_video_stage(self) -> VideoOutput:
        """Stage 3: Run Agent 3, upload video to Drive, send final notification."""
        try:
            video_out = await self.video_agent.run()
            week_name = get_week_folder_name()
            drive_link = self.drive_uploader.upload_week_folder(week_name, self.week_folder)
            self._set_status("COMPLETE", week_folder=week_name, drive_link=drive_link)
            self._append_user_log(
                "VIDEO_GENERATED",
                f"Video ready ({video_out.duration_seconds}s) for: {video_out.idea_title[:60]}",
            )

            tg = await self._get_telegram()
            if tg is not None:
                await tg.send_video_notification(video_out, drive_link=drive_link)
            return video_out
        except Exception as exc:
            safe_err = redact_text(str(exc))
            self._set_status("ERROR", error=safe_err, failed_stage="VIDEO_GENERATION")
            logger.error("Video stage failed", error=safe_err)
            tg = await self._get_telegram()
            if tg is not None:
                await tg.send_error_notification("VIDEO_GENERATION", safe_err)
            raise

    async def run_full_pipeline(self, auto_select_idea: int = 1) -> VideoOutput:
        """Run all 3 agents sequentially (used for automated E2E or CLI --agent all)."""
        await self.run_research_stage()
        await self.run_content_stage(idea_number=auto_select_idea)
        return await self.run_video_stage()

    async def resume_from_state(self, default_idea: int = 1) -> str:
        """Resume pipeline from the last persisted stage in current_week.json."""
        stage = self.get_status().get("stage", "IDLE")
        logger.info("Resuming pipeline from state", stage=stage)

        if stage in ("IDLE", "RESEARCHING", "ERROR"):
            await self.run_full_pipeline(auto_select_idea=default_idea)
            return "COMPLETE"
        if stage in ("BRIEF_READY", "AWAITING_SELECTION"):
            await self.run_content_stage(idea_number=default_idea)
            await self.run_video_stage()
            return "COMPLETE"
        if stage in ("CREATING_CONTENT",):
            await self.run_content_stage()
            await self.run_video_stage()
            return "COMPLETE"
        if stage in ("DRAFTS_READY", "AWAITING_APPROVAL", "GENERATING_VIDEO"):
            await self.run_video_stage()
            return "COMPLETE"
        return stage
