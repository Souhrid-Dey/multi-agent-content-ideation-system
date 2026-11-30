"""
Main entrypoint for the Multi-Agent Content Ideation System.
Supports:
- Daemon mode (default): Telegram bot polling + APScheduler Saturday morning cron
- Single-agent CLI runs: --agent research|content|video|all
- Status check: --status
"""

from __future__ import annotations

import argparse
import asyncio
import json

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from config.settings import settings
from src.orchestrator import Orchestrator
from src.tools.telegram_bot import TelegramInterface
from src.utils.logger import get_logger, setup_logging

logger = get_logger(__name__)


def health_check() -> bool:
    """Lightweight health check used by Docker HEALTHCHECK."""
    return bool(settings.gemini_api_key and settings.tavily_api_key)


async def run_daemon() -> None:
    """Start APScheduler (Saturday morning) + Telegram Bot in the same event loop."""
    orchestrator = Orchestrator()
    telegram = TelegramInterface(orchestrator=orchestrator)
    orchestrator.telegram = telegram

    scheduler = AsyncIOScheduler()
    trigger = CronTrigger(
        day_of_week=settings.schedule_day,
        hour=settings.schedule_hour,
        minute=settings.schedule_minute,
    )
    scheduler.add_job(orchestrator.run_research_stage, trigger=trigger, id="weekly_research")
    scheduler.start()
    logger.info(
        "Scheduler started",
        day=settings.schedule_day,
        hour=settings.schedule_hour,
        minute=settings.schedule_minute,
    )

    app = telegram.build_application()
    logger.info("Starting Telegram bot polling...")
    async with app:
        await app.start()
        await app.updater.start_polling()
        try:
            await asyncio.Event().wait()
        except (KeyboardInterrupt, SystemExit):
            logger.info("Shutting down...")
        finally:
            await app.updater.stop()
            await app.stop()
            scheduler.shutdown(wait=False)


async def run_cli(args: argparse.Namespace) -> None:
    orchestrator = Orchestrator(notify=not args.no_notify)

    if args.status:
        print(json.dumps(orchestrator.get_status(), indent=2))
        return

    if args.agent == "research":
        brief = await orchestrator.run_research_stage()
        print(f"Research complete: {brief.folder_name} ({len(brief.ideas)} ideas)")
    elif args.agent == "content":
        linkedin, reel = await orchestrator.run_content_stage(idea_number=args.idea)
        print(
            f"Drafts ready: LinkedIn ({linkedin.char_count} chars), Reel ({len(reel.scenes)} scenes)"
        )
    elif args.agent == "video":
        video_out = await orchestrator.run_video_stage()
        print(f"Video ready: {video_out.video_path} ({video_out.duration_seconds}s)")
    elif args.agent == "all":
        video_out = await orchestrator.run_full_pipeline(auto_select_idea=args.idea or 1)
        print(f"Full pipeline complete: {video_out.video_path}")
    else:
        await run_daemon()


def main() -> None:
    setup_logging(settings.log_level)
    parser = argparse.ArgumentParser(description="Multi-Agent Content Ideation System")
    parser.add_argument(
        "--agent",
        choices=["research", "content", "video", "all"],
        help="Run a specific agent or the full pipeline instead of daemon mode",
    )
    parser.add_argument(
        "--idea", type=int, choices=[1, 2, 3, 4, 5], help="Idea rank to select (1-5)"
    )
    parser.add_argument(
        "--status", action="store_true", help="Print current pipeline status and exit"
    )
    parser.add_argument(
        "--no-notify", action="store_true", help="Disable Telegram notifications for CLI run"
    )
    args = parser.parse_args()

    asyncio.run(run_cli(args))


if __name__ == "__main__":
    main()
