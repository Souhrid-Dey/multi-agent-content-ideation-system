# Build 2036 — Hackathon Submission Details

Responses to all 14 items in the Build 2036 Prototype Submission Template.

---

### 1. Brief about the prototype
The **Multi-Agent Content Ideation System** is an autonomous three-agent AI pipeline that turns weekly AI & data science news into ready-to-publish LinkedIn posts, Instagram Reel scripts, and captioned faceless videos. Every Saturday morning, Agent 1 researches 20+ industry sources, filters out noise and duplicates, scores viral potential, and sends the top 5 ideas to Telegram. Once the user taps an idea, Agent 2 drafts the LinkedIn post and Reel script, and Agent 3 produces a 1080×1920 vertical video with neural voiceover, burned-in captions, and hashtags — syncing all artifacts to Google Drive.

### 2. How different is it from any of the other existing ideas?
- **End-to-end chained autonomy with human-in-the-loop:** Most tools only summarize news *or* generate text *or* edit video. Here, three specialized LangGraph agents share structured state (`WeekXX_YYYY/`) and hand off seamlessly via Telegram inline buttons.
- **Zero-cost open-source stack:** Runs 100% on free tiers (Gemini, Tavily <500 calls/month, ArXiv, Edge-TTS, MoviePy, Telegram) — no paid SaaS subscriptions required.
- **Noise-resistant & teachable:** Rule-based + semantic deduplication filters out funding PR/minor updates, while `agent_rules.md` and `memory/agent_learnings.md` let the system adapt to the user's preferences.

### 3. How long will it be able to solve the problem?
Indefinitely — the modular architecture decouples search providers, LLM models, TTS engines, and notification channels. Any user can self-host via Docker or Python, customize topics/tone in `config/agent_rules.md` and `config/sources.yaml`, and run it every week at \$0/month.

### 4. USP of the proposed solution
**"From 8 hours of weekly AI research & video editing to 2 taps on Telegram."**  
Combines multi-source intelligence, semantic deduplication, virality scoring, multi-platform content drafting, and automated faceless video rendering in one free, secure, self-hostable package.

### 5. List of features offered by the solution
- Automated Saturday morning cron scheduling (APScheduler) + on-demand `/run` via Telegram
- Multi-source search across 20+ industry sources (Tavily + direct ArXiv API)
- Monthly API budget guard (keeps Tavily strictly <500 calls/month with 24h caching)
- Funding/noise exclusion filter + Gemini embedding semantic deduplication
- 5-dimension Virality Scoring (Novelty, Practical Impact, Visual Potential, Discussion, Timeliness)
- LinkedIn post + scene-by-scene Instagram Reel script generation
- Automated 1080×1920 faceless MP4 video with Edge-TTS voiceover, burned-in captions, SRT, and hashtags
- Google Drive folder sync (`WeekXX_YYYY/`) + persistent user/agent memory logs

### 6. Process flow diagram
See [ARCHITECTURE.md](ARCHITECTURE.md#agent-pipeline--state-machine) and [README.md](../README.md#-architecture).

### 7. Wireframes / Mockup diagrams
Interaction happens natively inside **Telegram**:
1. **Weekly Brief Message:** Top 5 ranked ideas with scores `[0-100]` + inline buttons `[1] [2] [3] [4] [5]`.
2. **Draft Review Message:** LinkedIn post preview + Reel scene count/duration + `[✅ Approve & Generate Video] [✏️ Redo Drafts]`.
3. **Final Delivery Message:** Video duration, resolution, size, Google Drive folder link, and hashtags.

### 8. Architecture diagram
See [ARCHITECTURE.md](ARCHITECTURE.md).

### 9. Technologies used in the solution
- **Orchestration:** Python 3.11+, LangChain, LangGraph, APScheduler
- **LLM & Embeddings:** Google Gemini API (`gemini-2.0-flash`, `text-embedding-004`)
- **Search:** Tavily API, `arxiv` Python package
- **Media:** Edge-TTS, gTTS (fallback), MoviePy, Pillow, ffmpeg
- **Integration & Storage:** `python-telegram-bot`, Google Drive API v3, Pydantic Settings
- **DevSecOps:** Docker, Docker Compose, `pytest`, `detect-secrets`, `pre-commit`

### 10. Estimated implementation cost
**\$0 / month** (100% free tiers & open-source tools):
- Gemini API free tier: \$0
- Tavily free tier (~16–46 calls/month out of 1,000): \$0
- ArXiv, Edge-TTS, MoviePy, Telegram Bot API, Google Drive (15GB): \$0

### 11. Snapshots of the prototype
_Add screenshots of Telegram bot messages, generated `brief.md`, `linkedin_draft.md`, and rendered `video.mp4` frame before final deck export._

### 12. Prototype performance report / Benchmarking
- **Test Suite:** 14 automated unit, integration, E2E, and security test cases (`tests/`).
- **Tavily Budget Efficiency:** 4 calls per weekly run (~16/month, <3.5% of the 500-call cap).
- **LLM Efficiency:** Single-batch embedding + single-batch scoring call per week (~5–7 total Gemini calls per full pipeline run).

### 13. Additional details / Future Development
- Expose each agent as an **MCP (Model Context Protocol)** server tool for direct use inside IDEs and AI assistants.
- Direct auto-publishing integrations (LinkedIn API / Instagram Graph API) with explicit user confirmation.
- Dynamic B-roll stock clip fetching (Pexels free API) and Whisper word-level caption synchronization.

### 14. GitHub and Demo Video URL
- **GitHub Public Repository:** https://github.com/Souhrid-Dey/multi-agent-content-ideation-system
- **Demo Video URL:** https://www.youtube.com/watch?v=w0Wk79HunO4
