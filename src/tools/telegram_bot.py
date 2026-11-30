"""
Telegram Bot Interface for human-in-the-loop notifications, idea selection,
and manual pipeline triggers.
Restricted strictly to the configured TELEGRAM_CHAT_ID for security.
"""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING

from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
)

from config.settings import settings
from src.models.brief import WeeklyBrief
from src.models.content import LinkedInPost, ReelScript
from src.models.video import VideoOutput
from src.utils.logger import get_logger, redact_text

if TYPE_CHECKING:
    from src.orchestrator import Orchestrator

logger = get_logger(__name__)


class TelegramInterface:
    """Manages Telegram notifications and interactive inline-button callbacks."""

    def __init__(self, orchestrator: Orchestrator | None = None):
        self.token = settings.telegram_bot_token
        self.chat_id = str(settings.telegram_chat_id)
        self.orchestrator = orchestrator
        self.bot = Bot(token=self.token)

    def _is_authorized(self, update: Update) -> bool:
        chat = update.effective_chat
        if chat is None or str(chat.id) != self.chat_id:
            logger.warning(
                "Unauthorized Telegram access attempt blocked", chat_id=getattr(chat, "id", None)
            )
            return False
        return True

    async def send_message(
        self, text: str, reply_markup: InlineKeyboardMarkup | None = None
    ) -> None:
        await self.bot.send_message(
            chat_id=self.chat_id,
            text=text,
            reply_markup=reply_markup,
            disable_web_page_preview=True,
        )

    async def send_brief_notification(
        self, brief: WeeklyBrief, drive_link: str | None = None
    ) -> None:
        """Send top-5 brief summary with inline [1]-[5] selection buttons."""
        lines = [
            f"📋 Weekly AI Brief Ready! (Week {brief.week_number:02d}/{brief.year})",
            "━━━━━━━━━━━━━━━━━━━━",
        ]
        for idea in brief.ideas:
            lines.append(f"{idea.rank}. [{idea.virality_score:.0f}] {idea.title[:70]}")

        if drive_link:
            lines.append(f"\n📁 Drive Folder: {drive_link}")
        lines.append("\n👇 Tap a number below to choose an idea for Agent 2:")

        buttons = [
            [
                InlineKeyboardButton(f"{i}", callback_data=f"select_idea:{i}")
                for i in range(1, len(brief.ideas) + 1)
            ]
        ]
        await self.send_message("\n".join(lines), reply_markup=InlineKeyboardMarkup(buttons))

    async def send_drafts_notification(
        self,
        linkedin: LinkedInPost,
        reel: ReelScript,
        drive_link: str | None = None,
    ) -> None:
        """Send draft preview with Approve / Redo inline buttons."""
        preview = linkedin.full_post[:250].replace("\n", " ")
        text = (
            f"✅ Drafts Ready for Review!\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"📌 Topic: {linkedin.idea_title[:80]}\n\n"
            f'💼 LinkedIn Preview:\n"{preview}..."\n\n'
            f"🎬 Reel Script: {len(reel.scenes)} scenes (~{reel.total_duration_seconds}s)\n"
        )
        if drive_link:
            text += f"\n📁 Drive Folder: {drive_link}\n"
        text += "\n👇 Ready to generate the video?"

        buttons = [
            [
                InlineKeyboardButton("✅ Approve & Generate Video", callback_data="approve_video"),
                InlineKeyboardButton("✏️ Redo Drafts", callback_data="redo_drafts"),
            ]
        ]
        await self.send_message(text, reply_markup=InlineKeyboardMarkup(buttons))

    async def send_video_notification(
        self,
        video_output: VideoOutput,
        drive_link: str | None = None,
    ) -> None:
        """Send final video-ready notification with hashtags and Drive link."""
        tags_str = " ".join(video_output.hashtags[:15])
        text = (
            f"🎥 Video Ready for Review!\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"📌 Topic: {video_output.idea_title[:80]}\n"
            f"⏱ Duration: {video_output.duration_seconds}s | 📐 {video_output.resolution}\n"
            f"💾 Size: {video_output.file_size_mb} MB\n"
        )
        if drive_link:
            text += f"\n📁 Drive Folder: {drive_link}\n"
        text += f"\n🏷 Hashtags:\n{tags_str}"
        await self.send_message(text)

    async def send_error_notification(self, stage: str, error: str) -> None:
        safe_error = redact_text(error)[:300]
        text = (
            f"⚠️ Pipeline Error at stage: {stage}\n" f"Details: {safe_error}\n" f"Use /run to retry."
        )
        await self.send_message(text)

    # ---- Command & Callback Handlers ----

    async def _cmd_help(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not self._is_authorized(update):
            return
        await update.message.reply_text(
            "🤖 Multi-Agent Content Ideation Bot\n\n"
            "/run — Run full weekly research pipeline\n"
            "/research — Run Agent 1 (Research) only\n"
            "/status — Show current pipeline state\n"
            "/help — Show this help message"
        )

    async def _cmd_status(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not self._is_authorized(update) or not self.orchestrator:
            return
        state = self.orchestrator.get_status()
        await update.message.reply_text(
            f"📊 Pipeline Status\n"
            f"Stage: {state.get('stage', 'IDLE')}\n"
            f"Week: {state.get('week_folder', 'N/A')}\n"
            f"Chosen Idea: {state.get('chosen_idea', 'None')}"
        )

    async def _cmd_run(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not self._is_authorized(update) or not self.orchestrator:
            return
        await update.message.reply_text(
            "🔍 Starting weekly research (Agent 1)...\n"
            "Searching sources, deduplicating & scoring top 5 ideas (~20–45s). Use /status anytime."
        )
        asyncio.create_task(self.orchestrator.run_research_stage())

    async def _handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not self._is_authorized(update) or not self.orchestrator:
            return
        query = update.callback_query
        await query.answer()
        data = query.data or ""

        if data.startswith("select_idea:"):
            try:
                idea_num = int(data.split(":", 1)[1])
                if not (1 <= idea_num <= 5):
                    raise ValueError("out of range")
            except (ValueError, IndexError):
                await query.edit_message_text("⚠️ Invalid idea selection. Please tap 1–5.")
                return
            await query.edit_message_text(
                f"✍️ Selected idea #{idea_num}. Running Content Creator (Agent 2)..."
            )
            asyncio.create_task(self.orchestrator.run_content_stage(idea_number=idea_num))
        elif data == "approve_video":
            await query.edit_message_text("🎬 Approved! Generating faceless video (Agent 3)...")
            asyncio.create_task(self.orchestrator.run_video_stage())
        elif data == "redo_drafts":
            await query.edit_message_text("✏️ Regenerating drafts (Agent 2)...")
            asyncio.create_task(self.orchestrator.run_content_stage())

    def build_application(self) -> Application:
        """Build the python-telegram-bot Application with all handlers registered."""
        app = Application.builder().token(self.token).concurrent_updates(True).build()
        app.add_handler(CommandHandler("help", self._cmd_help))
        app.add_handler(CommandHandler("start", self._cmd_help))
        app.add_handler(CommandHandler("status", self._cmd_status))
        app.add_handler(CommandHandler("run", self._cmd_run))
        app.add_handler(CommandHandler("research", self._cmd_run))
        app.add_handler(CallbackQueryHandler(self._handle_callback))
        return app
