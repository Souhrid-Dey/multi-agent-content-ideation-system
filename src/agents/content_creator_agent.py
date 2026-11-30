"""
Agent 2: Content Creator Agent
LangGraph pipeline: load_idea -> generate_linkedin -> generate_reel -> save_drafts
Takes the user's chosen ScoredIdea and generates:
- linkedin_draft.md (LinkedInPost)
- reel_script.json & reel_script.md (ReelScript)
"""

from __future__ import annotations

import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, TypedDict

import google.generativeai as genai
from langgraph.graph import END, StateGraph
from tenacity import retry, stop_after_attempt, wait_exponential

from config.settings import settings
from src.agents.base_agent import BaseAgent
from src.models.content import LinkedInPost, ReelScript, Scene
from src.models.idea import ScoredIdea
from src.prompts.all_prompts import INSTAGRAM_REEL_PROMPT, LINKEDIN_POST_PROMPT
from src.tools.scoring import sanitize_text


class ContentState(TypedDict, total=False):
    idea: ScoredIdea
    linkedin_post: LinkedInPost
    reel_script: ReelScript
    error: str | None


def format_reel_markdown(script: ReelScript) -> str:
    """Render a ReelScript into a human-readable Markdown production sheet."""
    lines = [
        f"# Instagram Reel Script: {script.title}",
        "",
        f"> **Topic:** {script.idea_title}  ",
        f"> **Total Duration:** {script.total_duration_seconds} seconds  ",
        f"> **First 3s Hook:** {script.hook_text}",
        "",
        "---",
        "",
    ]
    for scene in script.scenes:
        lines.extend(
            [
                f"### Scene {scene.scene_number} ({scene.duration_seconds}s)",
                f"- **Text Overlay:** `{scene.text_overlay}`",
                f"- **Visual:** {scene.visual_description}",
                f'- **Narration:** "{scene.narration}"',
                "",
            ]
        )
    lines.extend(["---", "", f"**Final CTA:** {script.cta}"])
    return "\n".join(lines)


class ContentCreatorAgent(BaseAgent):
    """Agent 2: Creates LinkedIn post and Instagram Reel script from a chosen idea."""

    def __init__(
        self,
        api_key: str | None = None,
        model_name: str | None = None,
        rules_path: Path | str = "config/agent_rules.md",
    ):
        super().__init__(name="content_creator")
        self.api_key = api_key or settings.gemini_api_key
        self.model_name = model_name or settings.gemini_model
        self.rules_path = Path(rules_path)
        self.graph = self._build_graph()

    def _load_custom_rules(self) -> str:
        """Load Content Creator rules section from config/agent_rules.md if available."""
        if self.rules_path.exists():
            text = self.rules_path.read_text(encoding="utf-8")
            marker = "## Content Creator Agent Rules"
            if marker in text:
                section = text.split(marker, 1)[1].split("## Video Generator", 1)[0].strip()
                return f"\n\nCUSTOM STYLE GUIDELINES:\n{section[:900]}"
            return f"\n\nCUSTOM STYLE GUIDELINES:\n{text[:900]}"
        return ""

    def _build_graph(self):
        workflow = StateGraph(ContentState)
        workflow.add_node("load_idea", self._node_load_idea)
        workflow.add_node("generate_content", self._node_generate_content)
        workflow.add_node("save_drafts", self._node_save_drafts)

        workflow.set_entry_point("load_idea")
        workflow.add_edge("load_idea", "generate_content")
        workflow.add_edge("generate_content", "save_drafts")
        workflow.add_edge("save_drafts", END)

        return workflow.compile()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10), reraise=True)
    def _generate_text(self, prompt: str) -> str:
        genai.configure(api_key=self.api_key)
        model = genai.GenerativeModel(model_name=self.model_name)
        response = model.generate_content(prompt, request_options={"timeout": 90})
        return response.text.strip()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10), reraise=True)
    def _generate_json(self, prompt: str) -> dict[str, Any]:
        genai.configure(api_key=self.api_key)
        model = genai.GenerativeModel(
            model_name=self.model_name,
            generation_config={"response_mime_type": "application/json"},
        )
        response = model.generate_content(prompt, request_options={"timeout": 90})
        text = response.text.strip()
        if text.startswith("```"):
            text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.S)
        return json.loads(text)

    def _node_load_idea(self, state: ContentState) -> dict[str, Any]:
        if state.get("idea") is not None:
            return {"idea": state["idea"]}

        data = self.read_state("chosen_idea.json")
        if not data:
            raise FileNotFoundError(
                "chosen_idea.json not found in current week folder. Select an idea first."
            )
        return {"idea": ScoredIdea(**data)}

    def _node_generate_content(self, state: ContentState) -> dict[str, Any]:
        """Generate LinkedIn post and Instagram Reel script in parallel."""
        idea = state["idea"]
        self.logger.info(
            "Generating LinkedIn post & Reel script in parallel", title=idea.title[:60]
        )

        with ThreadPoolExecutor(max_workers=2) as pool:
            f_linkedin = pool.submit(self._node_generate_linkedin, state)
            f_reel = pool.submit(self._node_generate_reel, state)
            linkedin_res = f_linkedin.result()
            reel_res = f_reel.result()

        return {**linkedin_res, **reel_res}

    def _node_generate_linkedin(self, state: ContentState) -> dict[str, Any]:
        idea = state["idea"]
        self.logger.info("Generating LinkedIn post", title=idea.title[:60])

        prompt = (
            LINKEDIN_POST_PROMPT.format(
                title=sanitize_text(idea.title, 200),
                summary=sanitize_text(idea.summary, 500),
                why_viral=sanitize_text(idea.why_viral, 300),
                source_url=idea.primary_url,
            )
            + self._load_custom_rules()
        )
        full_text = self._generate_text(prompt)

        lines = [ln.strip() for ln in full_text.splitlines() if ln.strip()]
        hook = lines[0] if lines else idea.title
        hashtags = re.findall(r"#\w+", full_text)
        if len(hashtags) < 3:
            hashtags = ["#AI", "#DataScience", "#GenAI", "#MachineLearning", "#Tech"]
        hashtags = hashtags[:7]
        cta = lines[-2] if len(lines) >= 2 and "#" in lines[-1] else (lines[-1] if lines else "")

        post = LinkedInPost(
            hook=hook,
            body=full_text,
            cta=cta,
            hashtags=hashtags,
            full_post=full_text,
            char_count=len(full_text),
            idea_title=idea.title,
        )
        return {"linkedin_post": post}

    def _node_generate_reel(self, state: ContentState) -> dict[str, Any]:
        idea = state["idea"]
        self.logger.info("Generating Instagram Reel script", title=idea.title[:60])

        prompt = INSTAGRAM_REEL_PROMPT.format(
            title=sanitize_text(idea.title, 200),
            summary=sanitize_text(idea.summary, 500),
            why_viral=sanitize_text(idea.why_viral, 300),
        )
        raw = self._generate_json(prompt)

        scenes = [
            Scene(
                scene_number=int(s.get("scene_number", idx + 1)),
                duration_seconds=max(3, min(15, int(s.get("duration_seconds", 8)))),
                narration=str(s.get("narration", "")),
                visual_description=str(s.get("visual_description", "")),
                text_overlay=str(s.get("text_overlay", "")),
            )
            for idx, s in enumerate(raw.get("scenes", []))
        ]
        # Ensure schema bounds (4-8 scenes)
        scenes = scenes[:8]
        total_dur = sum(s.duration_seconds for s in scenes)

        script = ReelScript(
            title=str(raw.get("title", idea.title)),
            total_duration_seconds=int(raw.get("total_duration_seconds", total_dur or 45)),
            hook_text=str(raw.get("hook_text", idea.title)),
            scenes=scenes,
            cta=str(raw.get("cta", "Follow for weekly AI insights!")),
            idea_title=idea.title,
        )
        return {"reel_script": script}

    def _node_save_drafts(self, state: ContentState) -> dict[str, Any]:
        linkedin_post = state["linkedin_post"]
        reel_script = state["reel_script"]

        linkedin_md = (
            f"# LinkedIn Post Draft\n\n"
            f"> **Topic:** {linkedin_post.idea_title}  \n"
            f"> **Length:** {linkedin_post.char_count} characters\n\n"
            f"---\n\n"
            f"{linkedin_post.full_post}\n"
        )
        reel_md = format_reel_markdown(reel_script)

        self.write_state("linkedin_draft.md", linkedin_md)
        self.write_state("reel_script.json", reel_script)
        self.write_state("reel_script.md", reel_md)
        self.update_pipeline_state(
            stage="DRAFTS_READY",
            chosen_idea=linkedin_post.idea_title,
        )
        self.logger.info("Content drafts saved")
        return {"error": None}

    async def run(
        self, idea: ScoredIdea | None = None, **kwargs
    ) -> tuple[LinkedInPost, ReelScript]:
        """Execute Agent 2 to generate LinkedIn post + Instagram Reel script."""
        self.update_pipeline_state(stage="CREATING_CONTENT")
        initial: ContentState = {"idea": idea} if idea is not None else {"error": None}
        final_state = await self.graph.ainvoke(initial)
        return final_state["linkedin_post"], final_state["reel_script"]
