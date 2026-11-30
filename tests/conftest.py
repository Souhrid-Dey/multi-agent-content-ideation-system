"""
Shared test fixtures and mock data.
All tests use mocked API responses — no real API calls during testing.
"""

import json
import pytest
from pathlib import Path
from datetime import datetime, timezone


@pytest.fixture
def mock_tavily_response():
    """Mock Tavily API response with 5 realistic AI stories."""
    return {
        "results": [
            {
                "title": "DeepMind Releases Gemini 2.0 Ultra with Native Reasoning Mode",
                "content": "Google DeepMind has released Gemini 2.0 Ultra featuring a new native reasoning mode that shows chain-of-thought before answering. Early benchmarks show 40% improvement on MATH and coding tasks.",
                "url": "https://deepmind.google.com/blog/gemini-2-ultra",
                "published_date": "2026-11-28",
                "score": 0.95,
            },
            {
                "title": "OpenAI Raises $5 Billion Series D at $300B Valuation",  # Should be excluded
                "content": "OpenAI has closed a new funding round...",
                "url": "https://techcrunch.com/openai-series-d",
                "published_date": "2026-11-27",
                "score": 0.70,
            },
            {
                "title": "Meta Releases Open-Source Agent Framework with Tool Use",
                "content": "Meta AI has open-sourced a new multi-agent framework allowing LLMs to coordinate tool use across web browsing, code execution, and file systems.",
                "url": "https://ai.meta.com/blog/agent-framework",
                "published_date": "2026-11-26",
                "score": 0.88,
            },
            {
                "title": "Paper: Retrieval-Augmented Generation Beats Fine-Tuning on Domain Tasks",
                "content": "New research from Stanford shows RAG consistently outperforms fine-tuning for domain-specific QA when documents are updated frequently.",
                "url": "https://arxiv.org/abs/2611.12345",
                "published_date": "2026-11-25",
                "score": 0.82,
            },
            {
                "title": "Hugging Face Launches Free Inference API for Llama 3.3",
                "content": "Hugging Face now offers free hosted inference for Meta's Llama 3.3 70B model with up to 1000 requests per day for free tier users.",
                "url": "https://huggingface.co/blog/llama-3-3-free",
                "published_date": "2026-11-29",
                "score": 0.85,
            },
        ]
    }


@pytest.fixture
def mock_scored_ideas():
    """Mock scored and filtered top 5 ideas."""
    return [
        {
            "rank": 1,
            "title": "DeepMind Releases Gemini 2.0 Ultra with Native Reasoning Mode",
            "summary": "Google DeepMind launched Gemini 2.0 Ultra with built-in chain-of-thought reasoning. It achieves 40% better performance on math and coding benchmarks.",
            "why_viral": "Native reasoning in a free-tier model is a game-changer for developers — high practical impact and immediately testable.",
            "virality_score": 92.5,
            "novelty": 9.0,
            "practical_impact": 9.5,
            "visual_potential": 8.5,
            "discussion_factor": 9.0,
            "timeliness": 10.0,
            "score_label": "🔥 High Viral Potential",
            "primary_url": "https://deepmind.google.com/blog/gemini-2-ultra",
            "additional_urls": [],
            "platforms_found_on": ["Tavily", "Reddit"],
            "category": "LLM",
        }
    ]


@pytest.fixture
def week_folder(tmp_path):
    """Temporary week folder for testing file I/O."""
    folder = tmp_path / "weeks" / "Week48_2026"
    folder.mkdir(parents=True)
    return folder
