# System Architecture

## Overview

The **Multi-Agent Content Ideation System** is an autonomous three-agent pipeline built with **LangGraph**, **Google Gemini**, **Tavily**, **Edge-TTS**, **MoviePy**, **Telegram**, and **Google Drive**.

---

## Agent Pipeline & State Machine

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> RESEARCHING: Saturday 8:00 AM / Telegram /run
    RESEARCHING --> BRIEF_READY: Agent 1 saves brief.json & brief.md
    BRIEF_READY --> AWAITING_SELECTION: Telegram brief + buttons [1-5]
    AWAITING_SELECTION --> CREATING_CONTENT: User taps idea #
    CREATING_CONTENT --> DRAFTS_READY: Agent 2 saves linkedin_draft.md & reel_script
    DRAFTS_READY --> AWAITING_APPROVAL: Telegram preview + Approve/Redo
    AWAITING_APPROVAL --> CREATING_CONTENT: User taps Redo
    AWAITING_APPROVAL --> GENERATING_VIDEO: User taps Approve
    GENERATING_VIDEO --> VIDEO_READY: Agent 3 saves video.mp4, captions.srt, hashtags.txt
    VIDEO_READY --> COMPLETE: Drive upload + Telegram final link
    COMPLETE --> [*]
```

---

## Agent Internals

### Agent 1: Research Agent (`src/agents/research_agent.py`)
- **Graph:** `search -> filter -> deduplicate -> score -> generate_brief`
- **Search:** 4 optimized Tavily queries + 1 free ArXiv API query (`cs.AI`, `cs.LG`, `cs.CL`, `stat.ML`).
- **Budget Guard:** `TavilySearchTool` tracks monthly usage in `state/tavily_usage.json`, warns at 400, blocks at 480, and caches results for 24 hours in `state/cache/`.
- **Filtering:** `ExclusionFilter` removes funding rounds, acquisitions, minor version bumps, job postings, and items older than 7 days.
- **Deduplication:** `SemanticDeduplicator` embeds title+summary via Gemini `gemini-embedding-001` in a single batch and merges clusters with cosine similarity >= `0.85`.
- **Scoring:** `ViralityScorer` evaluates all candidates in a single Gemini structured JSON call across 5 dimensions (Novelty, Practical Impact, Visual Potential, Discussion Factor, Timeliness) and ranks the top 5.

### Agent 2: Content Creator Agent (`src/agents/content_creator_agent.py`)
- **Graph:** `load_idea -> generate_linkedin -> generate_reel -> save_drafts`
- **Outputs:**
  - `linkedin_draft.md`: Scroll-stopping hook, 3 insights, takeaway, CTA, 5 hashtags.
  - `reel_script.json` & `reel_script.md`: 4–8 timed scenes with narration, visual descriptions, and text overlays.

### Agent 3: Video Generator Agent (`src/agents/video_generator_agent.py`)
- **Graph:** `load_script -> generate_tts -> compose_video -> generate_hashtags -> save_outputs`
- **TTS:** `TTSTool` uses `edge-tts` (`en-US-AriaNeural` default) with automatic `gTTS` fallback.
- **Video Composition:** `VideoComposer` renders 1080×1920 vertical gradient frames via Pillow, overlays bold headlines and a bottom caption strip, generates `captions.srt`, optionally mixes royalty-free background music from `assets/music/` at 15% volume, and exports H.264/AAC MP4 via MoviePy.

---

## Security Architecture

- **No secrets in code or git:** Enforced via `.gitignore` and `.pre-commit-config.yaml` (`detect-secrets`).
- **Log redaction:** `src/utils/logger.py` automatically redacts Gemini, Tavily, and Telegram token patterns before printing.
- **Prompt injection defense:** External search text is sanitized via `sanitize_text()` (control characters stripped, length capped) before prompt formatting.
- **Telegram authorization:** `TelegramInterface._is_authorized()` rejects all messages not originating from `TELEGRAM_CHAT_ID`.
- **Non-root container:** `Dockerfile` runs under unprivileged user `agent`.
