"""
Shared test fixtures and mock data.
Sets dummy env vars before importing `src.*` so tests run cleanly without a .env file.
All tests use mocked API responses — no real API calls during testing.
"""

import os

# Set safe dummy values for unit/integration tests before Settings() is instantiated
os.environ.setdefault("GEMINI_API_KEY", "test_gemini_key_not_real")
os.environ.setdefault("TAVILY_API_KEY", "test_tavily_key_not_real")
os.environ.setdefault("TELEGRAM_BOT_TOKEN", "123456:test_telegram_token")
os.environ.setdefault("TELEGRAM_CHAT_ID", "999999999")
os.environ.setdefault("GDRIVE_FOLDER_ID", "test_gdrive_folder_id")

import pytest
from datetime import datetime, timezone


@pytest.fixture
def mock_tavily_response():
    """Mock Tavily API response with realistic AI stories + 1 funding story."""
    now = datetime.now(tz=timezone.utc).isoformat()
    return {
        "results": [
            {
                "title": "DeepMind Releases Gemini 2.0 Ultra with Native Reasoning Mode",
                "content": "Google DeepMind has released Gemini 2.0 Ultra featuring a new native reasoning mode that shows chain-of-thought before answering. Early benchmarks show 40% improvement on MATH and coding tasks.",
                "url": "https://deepmind.google.com/blog/gemini-2-ultra",
                "published_date": now,
                "score": 0.95,
            },
            {
                "title": "OpenAI Raises $5 Billion Series D at $300B Valuation",
                "content": "OpenAI has closed a new funding round led by institutional investors.",
                "url": "https://techcrunch.com/openai-series-d",
                "published_date": now,
                "score": 0.70,
            },
            {
                "title": "Meta Releases Open-Source Agent Framework with Tool Use",
                "content": "Meta AI has open-sourced a new multi-agent framework allowing LLMs to coordinate tool use across web browsing, code execution, and file systems.",
                "url": "https://ai.meta.com/blog/agent-framework",
                "published_date": now,
                "score": 0.88,
            },
            {
                "title": "Paper: Retrieval-Augmented Generation Beats Fine-Tuning on Domain Tasks",
                "content": "New research from Stanford shows RAG consistently outperforms fine-tuning for domain-specific QA when documents are updated frequently.",
                "url": "https://arxiv.org/abs/2611.12345",
                "published_date": now,
                "score": 0.82,
            },
            {
                "title": "Hugging Face Launches Free Inference API for Llama 3.3",
                "content": "Hugging Face now offers free hosted inference for Meta's Llama 3.3 70B model with up to 1000 requests per day for free tier users.",
                "url": "https://huggingface.co/blog/llama-3-3-free",
                "published_date": now,
                "score": 0.85,
            },
            {
                "title": "Anthropic Introduces Open Benchmark for Autonomous Coding Agents",
                "content": "Anthropic published a reproducible evaluation suite for multi-step software engineering agents across Python and TypeScript repositories.",
                "url": "https://anthropic.com/research/coding-bench",
                "published_date": now,
                "score": 0.84,
            },
        ]
    }


@pytest.fixture
def sample_scored_idea():
    from src.models.idea import ScoredIdea

    return ScoredIdea(
        rank=1,
        title="DeepMind Releases Gemini 2.0 Ultra with Native Reasoning Mode",
        summary="Google DeepMind launched Gemini 2.0 Ultra with built-in chain-of-thought reasoning. It achieves 40% better performance on math and coding benchmarks.",
        why_viral="Native reasoning in a free-tier model is a game-changer for developers — high practical impact and immediately testable.",
        virality_score=92.5,
        novelty=9.0,
        practical_impact=9.5,
        visual_potential=8.5,
        discussion_factor=9.0,
        timeliness=10.0,
        score_label="🔥 High Viral Potential",
        primary_url="https://deepmind.google.com/blog/gemini-2-ultra",
        additional_urls=[],
        platforms_found_on=["Tavily", "Reddit"],
        category="LLM",
    )
