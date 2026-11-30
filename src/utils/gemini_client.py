"""
Shared Gemini generation helper with automatic fallback across full Flash models
when a single model hits Google's free-tier daily quota (20 RPD per model).
"""

from __future__ import annotations

import time
from typing import Any

import google.generativeai as genai
from google.api_core.exceptions import NotFound, ResourceExhausted

from src.utils.logger import get_logger

logger = get_logger(__name__)

FLASH_FALLBACK_CHAIN = [
    "gemini-3.8-flash",
    "gemini-3.7-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash",
    "gemini-flash-latest",
]


def generate_with_fallback(
    api_key: str,
    primary_model: str,
    prompt: str,
    json_mode: bool = False,
    timeout: int = 90,
) -> str:
    """Call Gemini generate_content, falling back to other full Flash models on 429/404."""
    genai.configure(api_key=api_key)
    candidates = [primary_model] + [m for m in FLASH_FALLBACK_CHAIN if m != primary_model]
    gen_config: dict[str, Any] = {"response_mime_type": "application/json"} if json_mode else {}

    last_exc: Exception | None = None
    for idx, model_name in enumerate(candidates):
        try:
            model = genai.GenerativeModel(
                model_name=model_name,
                generation_config=gen_config or None,
            )
            resp = model.generate_content(prompt, request_options={"timeout": timeout})
            return resp.text.strip()
        except (ResourceExhausted, NotFound) as exc:
            last_exc = exc
            logger.warning(
                "Gemini model unavailable or quota hit, trying next Flash model",
                failed_model=model_name,
                remaining_models=len(candidates) - idx - 1,
            )
            time.sleep(1)

    if last_exc is not None:
        raise last_exc
    raise RuntimeError("No Gemini models configured")
