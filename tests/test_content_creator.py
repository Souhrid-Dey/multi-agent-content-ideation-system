"""TC-07 & TC-08: Tests for Agent 2 (Content Creator Agent)."""

import pytest

from src.agents.content_creator_agent import ContentCreatorAgent


@pytest.mark.asyncio
@pytest.mark.integration
async def test_content_creator_linkedin_and_reel(tmp_path, sample_scored_idea):
    """TC-07 & TC-08: ContentCreatorAgent produces structured LinkedIn post and 5-scene Reel script."""
    agent = ContentCreatorAgent(api_key="test_key")
    agent.state_root = tmp_path

    mock_linkedin = (
        "Most developers are sleeping on native reasoning models.\n\n"
        "DeepMind just dropped Gemini 2.0 Ultra with built-in chain-of-thought.\n\n"
        "- 40% jump on math and coding benchmarks\n"
        "- Transparent step-by-step reasoning traces\n"
        "- Available on the free tier for rapid prototyping\n\n"
        f"Read more: {sample_scored_idea.primary_url}\n\n"
        "Are you switching your agent workflows to reasoning models? Drop your take below.\n\n"
        "#AI #DataScience #GenAI #MachineLearning #LLM"
    )
    mock_reel_json = {
        "title": "Native Reasoning Models Explained",
        "hook_text": "40% SMARTER AI FOR FREE?",
        "total_duration_seconds": 45,
        "scenes": [
            {
                "scene_number": i,
                "duration_seconds": 9,
                "narration": f"Scene {i} narration explaining the breakthrough clearly.",
                "visual_description": "Dark tech gradient with animated chart",
                "text_overlay": f"KEY INSIGHT #{i}",
            }
            for i in range(1, 6)
        ],
        "cta": "Follow for weekly AI insights!",
    }

    agent._generate_text = lambda prompt: mock_linkedin
    agent._generate_json = lambda prompt: mock_reel_json

    linkedin, reel = await agent.run(idea=sample_scored_idea)

    assert linkedin.hook
    assert len(linkedin.hashtags) >= 3
    assert sample_scored_idea.primary_url in linkedin.full_post
    assert (agent.week_folder / "linkedin_draft.md").exists()

    assert 5 <= len(reel.scenes) <= 7
    assert (agent.week_folder / "reel_script.json").exists()
    assert (agent.week_folder / "reel_script.md").exists()
