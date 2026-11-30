"""
Agent 3: Video Generation Agent
LangGraph pipeline: load_script -> generate_tts -> compose_video -> generate_hashtags -> save_outputs
Produces: video.mp4, captions.srt, voiceover.mp3, hashtags.txt, video_output.json
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, TypedDict

import google.generativeai as genai
from langgraph.graph import END, StateGraph
from tenacity import retry, stop_after_attempt, wait_exponential

from config.settings import settings
from src.agents.base_agent import BaseAgent
from src.models.content import ReelScript
from src.models.idea import ScoredIdea
from src.models.video import VideoOutput, VideoSpec
from src.prompts.all_prompts import HASHTAG_GENERATION_PROMPT
from src.tools.scoring import sanitize_text
from src.tools.tts import TTSTool
from src.tools.video_composer import VideoComposer


class VideoState(TypedDict, total=False):
    reel_script: ReelScript
    idea: ScoredIdea | None
    scene_audio_paths: list[tuple[Path, float]]
    duration_seconds: float
    hashtags: list[str]
    video_output: VideoOutput
    error: str | None


class VideoGeneratorAgent(BaseAgent):
    """Agent 3: Converts ReelScript into a vertical captioned MP4 with voiceover & hashtags."""

    def __init__(
        self,
        tts_tool: TTSTool | None = None,
        composer: VideoComposer | None = None,
        api_key: str | None = None,
        model_name: str | None = None,
    ):
        super().__init__(name="video_generator")
        self.tts_tool = tts_tool or TTSTool()
        self.composer = composer or VideoComposer(
            VideoSpec(
                width=settings.video_width,
                height=settings.video_height,
                voice=settings.tts_voice,
            )
        )
        self.api_key = api_key or settings.gemini_api_key
        self.model_name = model_name or settings.gemini_model
        self.graph = self._build_graph()

    def _build_graph(self):
        workflow = StateGraph(VideoState)
        workflow.add_node("load_script", self._node_load_script)
        workflow.add_node("generate_tts", self._node_generate_tts)
        workflow.add_node("compose_video", self._node_compose_video)
        workflow.add_node("generate_hashtags", self._node_generate_hashtags)
        workflow.add_node("save_outputs", self._node_save_outputs)

        workflow.set_entry_point("load_script")
        workflow.add_edge("load_script", "generate_tts")
        workflow.add_edge("generate_tts", "compose_video")
        workflow.add_edge("compose_video", "generate_hashtags")
        workflow.add_edge("generate_hashtags", "save_outputs")
        workflow.add_edge("save_outputs", END)

        return workflow.compile()

    def _node_load_script(self, state: VideoState) -> dict[str, Any]:
        script = state.get("reel_script")
        if script is None:
            data = self.read_state("reel_script.json")
            if not data:
                raise FileNotFoundError("reel_script.json not found. Run Agent 2 first.")
            script = ReelScript(**data)

        idea = state.get("idea")
        if idea is None:
            idea_data = self.read_state("chosen_idea.json")
            if idea_data:
                idea = ScoredIdea(**idea_data)

        return {"reel_script": script, "idea": idea}

    async def _node_generate_tts(self, state: VideoState) -> dict[str, Any]:
        script = state["reel_script"]
        audio_dir = self.week_folder / "audio_scenes"
        audio_dir.mkdir(parents=True, exist_ok=True)

        scene_audio_paths: list[tuple[Path, float]] = []
        for scene in script.scenes:
            clip_path = audio_dir / f"scene_{scene.scene_number:02d}.mp3"
            path, dur = await self.tts_tool.generate_audio(scene.narration, clip_path)
            scene_audio_paths.append((path, dur))

        return {"scene_audio_paths": scene_audio_paths}

    def _node_compose_video(self, state: VideoState) -> dict[str, Any]:
        script = state["reel_script"]
        scene_audio_paths = state["scene_audio_paths"]

        video_path = self.week_folder / "video.mp4"
        srt_path = self.week_folder / "captions.srt"
        audio_path = self.week_folder / "voiceover.mp3"

        duration = self.composer.compose(
            script=script,
            scene_audio_paths=scene_audio_paths,
            output_video_path=video_path,
            output_srt_path=srt_path,
            output_audio_path=audio_path,
        )
        return {"duration_seconds": duration}

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10), reraise=True)
    def _call_gemini_hashtags(self, title: str, category: str, summary: str) -> list[str]:
        genai.configure(api_key=self.api_key)
        model = genai.GenerativeModel(
            model_name=self.model_name,
            generation_config={"response_mime_type": "application/json"},
        )
        prompt = HASHTAG_GENERATION_PROMPT.format(
            title=sanitize_text(title, 200),
            category=sanitize_text(category, 50),
            summary=sanitize_text(summary, 400),
        )
        resp = model.generate_content(prompt, request_options={"timeout": 60})
        text = resp.text.strip()
        if text.startswith("```"):
            text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.S)
        tags = json.loads(text)
        return [str(t) if str(t).startswith("#") else f"#{t}" for t in tags]

    def _node_generate_hashtags(self, state: VideoState) -> dict[str, Any]:
        script = state["reel_script"]
        idea = state.get("idea")
        title = idea.title if idea else script.idea_title
        category = idea.category if idea else "AI"
        summary = idea.summary if idea else script.hook_text

        try:
            tags = self._call_gemini_hashtags(title, category, summary)
        except Exception as exc:
            self.logger.warning("Hashtag generation failed, using defaults", error=str(exc))
            tags = [
                "#AI",
                "#MachineLearning",
                "#DataScience",
                "#GenAI",
                "#Tech",
                "#ArtificialIntelligence",
                "#DeepLearning",
                "#AIReels",
                "#LearnOnReels",
            ]
        return {"hashtags": tags}

    def _node_save_outputs(self, state: VideoState) -> dict[str, Any]:
        video_path = self.week_folder / "video.mp4"
        srt_path = self.week_folder / "captions.srt"
        audio_path = self.week_folder / "voiceover.mp3"
        hashtags = state["hashtags"]

        self.write_state("hashtags.txt", " ".join(hashtags))

        size_mb = (
            round(video_path.stat().st_size / (1024 * 1024), 2) if video_path.exists() else 0.0
        )
        output = VideoOutput(
            video_path=str(video_path),
            captions_srt_path=str(srt_path),
            audio_path=str(audio_path),
            duration_seconds=round(state["duration_seconds"], 2),
            resolution=f"{self.composer.spec.width}x{self.composer.spec.height}",
            file_size_mb=size_mb,
            hashtags=hashtags,
            idea_title=state["reel_script"].idea_title,
        )
        self.write_state("video_output.json", output)
        self.update_pipeline_state(stage="VIDEO_READY", video_path=str(video_path))
        return {"video_output": output}

    async def run(
        self,
        reel_script: ReelScript | None = None,
        idea: ScoredIdea | None = None,
        **kwargs,
    ) -> VideoOutput:
        """Execute Agent 3 to generate the vertical captioned video."""
        self.update_pipeline_state(stage="GENERATING_VIDEO")
        initial: VideoState = {}
        if reel_script is not None:
            initial["reel_script"] = reel_script
        if idea is not None:
            initial["idea"] = idea
        final_state = await self.graph.ainvoke(initial)
        return final_state["video_output"]
