"""
Pydantic Settings — loads and validates all config from .env
Fails fast at startup if any required API key is missing.
"""

from __future__ import annotations

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ---- Required API Keys ----
    gemini_api_key: str = Field(..., description="Google Gemini API key")
    gemini_model: str = Field(default="gemini-3.8-flash", description="Gemini model for generation")
    tavily_api_key: str = Field(..., description="Tavily search API key")
    telegram_bot_token: str = Field(..., description="Telegram bot token from BotFather")
    telegram_chat_id: str = Field(..., description="Your Telegram chat ID")
    gdrive_folder_id: str = Field(..., description="Google Drive folder ID")

    # ---- Schedule Settings ----
    schedule_day: str = Field(default="sat", description="Day of week to run (sat)")
    schedule_hour: int = Field(default=8, ge=0, le=23)
    schedule_minute: int = Field(default=0, ge=0, le=59)

    # ---- TTS / Video Settings ----
    tts_voice: str = Field(default="en-US-AriaNeural")
    video_width: int = Field(default=1080)
    video_height: int = Field(default=1920)

    # ---- Tavily Budget ----
    tavily_warn_threshold: int = Field(default=400)
    tavily_block_threshold: int = Field(default=480)

    # ---- Logging ----
    log_level: str = Field(default="INFO")

    @field_validator(
        "gemini_api_key",
        "tavily_api_key",
        "telegram_bot_token",
        "telegram_chat_id",
        "gdrive_folder_id",
    )
    @classmethod
    def must_not_be_placeholder(cls, v: str, info) -> str:
        placeholders = {
            "your_gemini_api_key_here",
            "your_tavily_api_key_here",
            "your_telegram_bot_token_here",
            "your_telegram_chat_id_here",
            "your_google_drive_folder_id_here",
        }
        if v in placeholders or v.startswith("your_"):
            raise ValueError(
                f"{info.field_name} is still set to the placeholder value. "
                f"Please update your .env file."
            )
        return v

    @field_validator("log_level")
    @classmethod
    def valid_log_level(cls, v: str) -> str:
        valid = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if v.upper() not in valid:
            raise ValueError(f"log_level must be one of {valid}")
        return v.upper()


# Singleton — imported throughout the project
settings = Settings()
