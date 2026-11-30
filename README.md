<div align="center">

<img src="assets/social_preview.png" alt="Multi-Agent Content Ideation System — Build 2036" width="100%" />

<br />
<br />

[![Build 2036](https://img.shields.io/badge/Build%202036-Applied%20AI%20%26%20Agentic%20Intelligence-6366F1?style=for-the-badge)](https://github.com/Souhrid-Dey/multi-agent-content-ideation-system)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![LangGraph](https://img.shields.io/badge/Orchestration-LangGraph-1C3C3C?style=for-the-badge)](https://github.com/langchain-ai/langgraph)
[![Gemini](https://img.shields.io/badge/Reasoning-Gemini%20Flash-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://aistudio.google.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-10B981?style=for-the-badge)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-14%20Passing-22C55E?style=for-the-badge)](docs/TEST_CASES.md)
[![YouTube Demo](https://img.shields.io/badge/Demo%20Video-Watch%20on%20YouTube-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://www.youtube.com/watch?v=w0Wk79HunO4)
[![Presentation](https://img.shields.io/badge/Slides-Presentation%20Deck-D24726?style=for-the-badge&logo=microsoftpowerpoint&logoColor=white)](docs/slides.pptx)

<h3>Autonomous Multi-Agent Intelligence: From Weekly Web Research to Ready-to-Publish Content &amp; Video in 2 Taps</h3>

*Built for **Build 2036** — turning 8 hours of fragmented weekly AI research, noise filtering, copywriting, and vertical video production into a self-hosted, \$0/month multi-agent product.*

[The Challenge](#-the-challenge--why-we-built-this) · [Demo Video](#-demo--system-walkthrough) · [Infographic](#-visual-overview) · [Architecture &amp; Mind Map](#-how-it-works-architecture--flow) · [Tech &amp; Cost](#-tech-stack--0month-economics) · [Slides](docs/slides.pptx) · [Quick Start](#-use-it-as-a-product-quick-start)

</div>

---

## 🎯 The Challenge & Why We Built This

By 2036, decision-makers, engineers, and educators won't struggle from a lack of information — they will struggle from **signal-to-noise collapse**. Every week, hundreds of ArXiv preprints, lab releases, Reddit threads, and product launches flood the AI and data science ecosystem, buried alongside funding PR, minor patch notes, and duplicate coverage.

Turning that weekly firehose into clear, accurate, multi-platform communication (a thoughtful LinkedIn post + a visual short-form Reel) normally takes **5–8 hours of manual work every week**.

**Our goal for Build 2036** was to prove that an **autonomous, connectable, and teachable multi-agent system** can handle the entire end-to-end workflow — while keeping a human at the exact decision points that matter, running **100% on free and open-source tools (\$0/month)** so anyone can deploy it as their own private copilot.

### How This Differs From Existing Tools

| Dimension | Typical AI Wrappers / SaaS | Multi-Agent Content Ideation System |
|---|---|---|
| **Scope** | Single-step (only summarizes *or* writes text *or* edits video) | **End-to-end 3-agent chain** sharing structured weekly state |
| **Noise Control** | Returns raw search/RSS dumps including funding PR & duplicates | **Word-boundary exclusion + Gemini semantic deduplication** (`>= 0.85` cosine) |
| **Decision Support** | Unranked links | **5-dimension virality rubric** (Novelty, Impact, Visual Potential, Discussion, Timeliness) |
| **Human Control** | Fully manual or zero-control autoposting | **2-tap Telegram human-in-the-loop** (pick idea `1–5`, approve or redo drafts) |
| **Adaptability** | Hardcoded prompts | **Teachable** via [`config/agent_rules.md`](config/agent_rules.md) & runtime preference memory |
| **Cost** | \$20–\$100+/month SaaS subscriptions | **\$0/month** (Tavily free tier + Gemini Flash + ArXiv + Edge-TTS + MoviePy + Drive) |

> **Core USP:** *"From 8 hours of weekly AI research & video editing to 2 taps on Telegram — self-hosted, secure, and \$0/month."*

Because every layer (search queries, exclusion rules, scoring weights, LLM model chain, TTS voice, and style rules) is decoupled into configuration files, the system stays effective **indefinitely** as models and platforms evolve.

---

## 🖼️ Visual Overview

<div align="center">
  <img src="assets/Infographic.png" alt="Autonomous Multi-Agent Content System Infographic" width="100%" />
</div>

> **📊 Presentation &amp; Demo:** Download the full **[Build 2036 Presentation Deck (`docs/slides.pptx`)](docs/slides.pptx)** · **🎥 Watch the 3m 40s Walkthrough on [YouTube](https://www.youtube.com/watch?v=w0Wk79HunO4)**

---

## 🎥 Demo & System Walkthrough

<div align="center">
  <a href="https://www.youtube.com/watch?v=w0Wk79HunO4" title="Click to Watch on YouTube">
    <img src="assets/demo-preview.gif" alt="Telegram 2-Tap Demo & Live Video Preview" width="85%" />
  </a>
</div>

> 💡 *Watch the full HD 1080p developer walkthrough with narration and live code on **[YouTube](https://www.youtube.com/watch?v=w0Wk79HunO4)**.*

[![Autonomous Multi-Agent System Demo](assets/youtube_thumbnail.png)](https://www.youtube.com/watch?v=w0Wk79HunO4 "Click to Watch on YouTube")

#### ⏱️ Video Chapters
- [`0:00`](https://www.youtube.com/watch?v=w0Wk79HunO4&t=0s) — **The Hook & Problem:** Signal-to-noise collapse in AI research
- [`0:40`](https://www.youtube.com/watch?v=w0Wk79HunO4&t=40s) — **Architecture:** 3-Agent LangGraph workflow & crash-safe state machine
- [`1:30`](https://www.youtube.com/watch?v=w0Wk79HunO4&t=90s) — **Live Demo:** Telegram 2-tap UX, draft previews & MoviePy synthesis
- [`2:40`](https://www.youtube.com/watch?v=w0Wk79HunO4&t=160s) — **Engineering Nuances:** Cosine dedup, budget guards & Gemini fallback chains
- [`3:00`](https://www.youtube.com/watch?v=w0Wk79HunO4&t=180s) — **Economics & Vision:** \$0/mo cost breakdown, 14/14 test suite & MCP roadmap

---

## 🧠 What We Decided & How We Built It

We designed the system around **three specialized LangGraph agents** communicating through a persistent, resume-safe weekly state directory (`state/weeks/WeekXX_YYYY/`) and orchestrated by a central state machine:

1. **Agent 1 — Research Agent:** Runs every Saturday morning (or on `/run`). Queries **Tavily** (4 targeted queries = 16 calls/month, strictly capped under 500) + **ArXiv** (`cs.AI`, `cs.LG`, `cs.CL`, `stat.ML`). Filters out funding rounds and minor bumps, deduplicates semantically with `gemini-embedding-001`, scores candidates in a single batch with `gemini-3.8-flash`, and delivers the **Top 5 Weekly Brief**.
2. **Agent 2 — Content Creator Agent:** Triggered the moment the user taps an idea (`1–5`) in Telegram. Reads [`config/agent_rules.md`](config/agent_rules.md) and generates a **LinkedIn post** and a **6-scene timed Instagram Reel script in parallel**.
3. **Agent 3 — Video Generation Agent:** Triggered on user approval. Synthesizes neural voiceover via **Edge-TTS** (`gTTS` fallback), renders `1080×1920` vertical gradient frames with burned-in captions via **Pillow + MoviePy**, exports `captions.srt` and `hashtags.txt`, and syncs every deliverable to **Google Drive**.

---

## 📐 How It Works: Architecture & Flow

### System Architecture

```mermaid
flowchart LR
    subgraph Triggers["1. Triggers"]
        CRON["Saturday 8:00 AM<br/>APScheduler"]
        CMD["Telegram /run<br/>On-Demand"]
    end

    subgraph A1["2. Agent 1 - Research"]
        SRCH["Tavily 4 queries<br/>+ ArXiv Direct"]
        FILT["Exclusion Filter<br/>+ Semantic Dedup"]
        SCOR["Batch Virality Scorer<br/>Gemini Flash Fallback"]
    end

    subgraph A2["3. Agent 2 - Content"]
        RULES["config/agent_rules.md"]
        GEN["Parallel Generation<br/>LinkedIn + Reel Script"]
    end

    subgraph A3["4. Agent 3 - Video"]
        TTS["Edge-TTS or gTTS<br/>Voiceover"]
        COMP["Pillow + MoviePy<br/>1080x1920 MP4 + SRT"]
    end

    subgraph Out["5. Delivery and Memory"]
        TG["Telegram Bot<br/>Inline Buttons"]
        GD["Google Drive<br/>OAuth 2.0 Desktop"]
        MEM["Local State and<br/>User Memory"]
    end

    CRON --> SRCH
    CMD --> SRCH
    SRCH --> FILT --> SCOR
    SCOR -->|Top 5 Brief| TG
    TG -->|User taps 1-5| GEN
    RULES --> GEN
    GEN -->|Draft Preview| TG
    TG -->|User taps Approve| TTS
    TTS --> COMP
    COMP --> GD
    COMP --> MEM
    GD -->|Final Drive Link| TG
```

### Pipeline State Machine (Crash-Safe & Resumable)

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> RESEARCHING: Saturday Cron or run command
    RESEARCHING --> BRIEF_READY: Agent 1 writes brief files
    BRIEF_READY --> AWAITING_SELECTION: Telegram sends Top 5 buttons
    AWAITING_SELECTION --> CREATING_CONTENT: User selects idea
    CREATING_CONTENT --> DRAFTS_READY: Agent 2 writes LinkedIn and Reel drafts
    DRAFTS_READY --> AWAITING_APPROVAL: Telegram sends preview
    AWAITING_APPROVAL --> CREATING_CONTENT: User taps Redo
    AWAITING_APPROVAL --> GENERATING_VIDEO: User taps Approve
    GENERATING_VIDEO --> VIDEO_READY: Agent 3 renders MP4 and SRT
    VIDEO_READY --> COMPLETE: Google Drive sync and notification
    COMPLETE --> [*]
```

### Complete System Mind Map

<div align="center">
  <img src="assets/AI%20Researcher%20Mind%20Map.png" alt="AI Researcher & Multi-Agent System Mind Map" width="100%" />
</div>

---

## 💬 Human-in-the-Loop UX (Telegram Wireframe)

Instead of building a heavy web dashboard, the entire product lives where the user already is — **Telegram**, locked strictly to their authorized `TELEGRAM_CHAT_ID`:

```text
┌──────────────────────────────────────────────────────────┐
│  📋 Weekly AI Brief Ready! (Week 49/2026)                │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━    │
│  1. [92] Frontier LLM Agents Voluntarily Communicate     │
│  2. [88] Open Benchmark for Autonomous Coding Agents     │
│  3. [84] RAG vs Fine-Tuning on Dynamic Domain Tasks      │
│  4. [81] Open-Source Multi-Agent Tool Orchestration      │
│  5. [77] Free Hosted Inference for Reasoning Models      │
│                                                          │
│  📁 Drive Folder: drive.google.com/drive/folders/...     │
│  👇 Tap a number below to choose an idea for Agent 2:    │
│                                                          │
│        [ 1 ]   [ 2 ]   [ 3 ]   [ 4 ]   [ 5 ]             │
└──────────────────────────────────────────────────────────┘
                            │
                     User taps [ 1 ]
                            ▼
┌──────────────────────────────────────────────────────────┐
│  ✅ Drafts Ready for Review!                             │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━    │
│  📌 Topic: Frontier LLM Agents Voluntarily Communicate   │
│  💼 LinkedIn Preview: "Most teams test agents in..."     │
│  🎬 Reel Script: 6 scenes (~48s)                         │
│                                                          │
│    [ ✅ Approve & Generate Video ]   [ ✏️ Redo Drafts ]   │
└──────────────────────────────────────────────────────────┘
                            │
              User taps [ ✅ Approve & Generate Video ]
                            ▼
┌──────────────────────────────────────────────────────────┐
│  🎥 Video Ready for Review!                              │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━    │
│  ⏱ Duration: 41.2s | 📐 1080x1920 | 💾 Size: 0.98 MB     │
│  📁 Drive Folder: drive.google.com/drive/folders/...     │
│  🏷 #AI #DataScience #GenAI #LLM #MultiAgent ...         │
└──────────────────────────────────────────────────────────┘
```

---

## ✨ Product Features & Verified Output

| Feature | What It Delivers |
|---|---|
| **Autonomous Weekly Research** | Aggregates 20+ industry sources (ArXiv, MIT Tech Review, DeepMind, OpenAI, Meta AI, Hugging Face, Towards Data Science, KDnuggets, Reddit, HN, YouTube, GitHub) |
| **Smart Exclusion & Dedup** | Word-boundary filtering removes funding PR/changelogs; `gemini-embedding-001` merges near-duplicates (`>= 0.85` cosine similarity) |
| **Virality Scoring Engine** | Weighted 0–100 score (`0.25` Novelty + `0.25` Impact + `0.20` Visual + `0.15` Discussion + `0.15` Timeliness + engagement boost) |
| **Parallel Content Drafting** | LinkedIn post (1,200–1,500 chars, hook/insights/CTA) + timed 4–8 scene Instagram Reel script generated concurrently |
| **Automated Faceless Video** | `1080×1920` H.264/AAC MP4 with neural Edge-TTS voiceover, burned-in bottom caption strip, `captions.srt`, and 15–20 hashtags |
| **Automatic Quota Resilience** | `generate_with_fallback` automatically rotates across full Flash models (`3.8 → 3.7 → 3.6 → 3.5 → flash-latest`) if a model hits its 20/day free-tier cap |
| **Teachable & Personalized** | Edit [`config/agent_rules.md`](config/agent_rules.md), [`config/sources.yaml`](config/sources.yaml), or [`config/scoring_weights.yaml`](config/scoring_weights.yaml); runtime selections update local preference memory |

### Verified Live Prototype Run (`Week49_2026`)

| Stage | Observed Live Output |
|---|---|
| **Agent 1 (Search → Brief)** | `40` Tavily results + `20` ArXiv papers → `58` after exclusion → `26` unique clusters → Top `5` ranked (`brief.json`, `brief.md`) |
| **Agent 2 (Content Creator)** | `1,369`-char LinkedIn post (`linkedin_draft.md`) + `6`-scene Reel script (`reel_script.json`, `reel_script.md`) |
| **Agent 3 (Video Generator)** | `video.mp4` (`980 KB`, `1080×1920`), `voiceover.mp3` (`619 KB`), `captions.srt`, `hashtags.txt` |
| **Google Drive Sync** | Auto-created `WeeklyBrief/Week49_2026/` and uploaded all deliverables via OAuth 2.0 Desktop |

---

## 🛠️ Tech Stack & \$0/Month Economics

| Layer | Technology | Monthly Cost |
|---|---|---|
| **Agent Orchestration** | Python 3.12, LangChain, LangGraph, APScheduler | \$0 (Open Source) |
| **LLM & Embeddings** | Google Gemini API (`gemini-3.8-flash` fallback chain + `gemini-embedding-001`) | \$0 (Free Tier) |
| **Web & Paper Search** | Tavily API (`~16–46` calls/mo out of `1,000`) + `arxiv` Python package | \$0 (Free Tier) |
| **Voice & Video Rendering** | Edge-TTS (`gTTS` fallback), MoviePy, Pillow, `imageio-ffmpeg` | \$0 (Free / Open Source) |
| **Human-in-the-Loop UI** | `python-telegram-bot` (polling outbound, zero open ports) | \$0 (Free) |
| **Cloud Storage** | Google Drive API v3 (OAuth 2.0 Desktop — works even with `iam.disableServiceAccountKeyCreation`) | \$0 (15 GB Free) |
| **Packaging & Security** | Pydantic Settings, Docker, `pytest`, `ruff`, `black`, `detect-secrets` | \$0 (Open Source) |
| **Total Operating Cost** | | **\$0 / month** |

---

## 📊 Verified Benchmarks & Security

### Performance & Efficiency

- **Automated Test Suite:** `14 / 14` tests passing (`~8.8s` runtime, mocked APIs = zero cost) covering unit, integration, E2E crash recovery, and security checks — see [`docs/TEST_CASES.md`](docs/TEST_CASES.md).
- **Code Quality:** `ruff check` (`0` errors) and `black --check` (`100%` formatted).
- **API Budget Guard:** `TavilySearchTool` caches results for `24h` in `state/cache/`, tracks monthly usage in `state/tavily_usage.json`, warns at `400` calls, and hard-blocks at `480` calls.

### Security Architecture (Public-Repo Safe)

- **Zero Secrets in Git:** `.env`, `credentials.json`, `token.json`, `service_account.json`, `state/`, `logs/*.jsonl`, and runtime `memory/user_*.md` are strictly gitignored and verified against `.secrets.baseline` (`detect-secrets`).
- **Automatic Token Redaction:** [`src/utils/logger.py`](src/utils/logger.py) scrubs Gemini keys, Tavily keys, Bearer tokens, and Telegram `bot<TOKEN>` URLs from console logs, state files, and Telegram error alerts.
- **Injection & Access Controls:** External web text is sanitized before prompt insertion (`sanitize_text()`), Drive queries escape quotes/backslashes (`_escape_query()`), and Telegram ignores all messages not matching `TELEGRAM_CHAT_ID`.
- **Hardened Container:** [`Dockerfile`](Dockerfile) runs as a non-root `agent` user with no exposed inbound ports.

---

## 🚀 Use It as a Product (Quick Start)

Anyone can clone this repository, plug in their own 4 free keys, and run it as a personal or team content copilot.

### 1. Clone & Install

```bash
git clone https://github.com/Souhrid-Dey/multi-agent-content-ideation-system.git
cd multi-agent-content-ideation-system

# Windows (PowerShell)
.\scripts\setup.ps1

# Linux / macOS
bash scripts/setup.sh
```

### 2. Add Your 4 Free Credentials

1. Edit `.env` (created from `.env.example`):
   - `GEMINI_API_KEY` — [Google AI Studio](https://aistudio.google.com/app/apikey)
   - `TAVILY_API_KEY` — [Tavily](https://tavily.com)
   - `TELEGRAM_BOT_TOKEN` & `TELEGRAM_CHAT_ID` — via [@BotFather](https://t.me/BotFather) ([full guide](docs/TELEGRAM_BOT_SETUP.md))
   - `GDRIVE_FOLDER_ID` — your Google Drive `WeeklyBrief` folder ID
2. Save your OAuth 2.0 Desktop `credentials.json` in the repo root ([full guide](docs/GOOGLE_DRIVE_SETUP.md)).

### 3. Run

```bash
# Daemon mode: Telegram bot + Saturday 8:00 AM cron
python -m src.main

# Or run individual agents via CLI:
python -m src.main --agent research --no-notify
python -m src.main --agent content --idea 1
python -m src.main --agent video
python -m src.main --status
```

Or run with **Docker Compose**:

```bash
docker-compose up -d
```

---

## 🔮 Future Roadmap

- **MCP Tool Server Exposure:** Expose Research, Content Creator, and Video Generator as Model Context Protocol (MCP) tools for direct invocation from IDEs and enterprise copilots.
- **Direct Publishing Adapters:** Optional one-tap publishing to LinkedIn and Instagram Graph APIs after human approval.
- **Dynamic B-Roll & Word-Level Captions:** Pexels free stock video integration and Whisper word-level timestamp alignment.

---

## 📖 Documentation

| Guide | Contents |
|---|---|
| [SETUP.md](docs/SETUP.md) | Complete local & Docker setup instructions |
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | Deep-dive into agent internals & security |
| [API_KEYS.md](docs/API_KEYS.md) | How to obtain all 4 free credentials |
| [TELEGRAM_BOT_SETUP.md](docs/TELEGRAM_BOT_SETUP.md) | BotFather + Chat ID walkthrough |
| [GOOGLE_DRIVE_SETUP.md](docs/GOOGLE_DRIVE_SETUP.md) | OAuth 2.0 Desktop Drive setup |
| [TEST_CASES.md](docs/TEST_CASES.md) | All 14 test cases & coverage matrix |
| [HACKATHON_SUBMISSION.md](docs/HACKATHON_SUBMISSION.md) | Build 2036 submission reference |
| [slides.pptx](docs/slides.pptx) | Build 2036 presentation deck |

---

## 📱 Quick Access (Scan to Open)

<div align="center">

| GitHub Repository | YouTube Demo Video |
| :---: | :---: |
| <img src="assets/github-repository-qr.png" alt="GitHub Repository QR Code" width="180" /> | <img src="assets/youtube-video-qr.png" alt="YouTube Demo Video QR Code" width="180" /> |
| [github.com/Souhrid-Dey/multi-agent-content-ideation-system](https://github.com/Souhrid-Dey/multi-agent-content-ideation-system) | [youtube.com/watch?v=w0Wk79HunO4](https://www.youtube.com/watch?v=w0Wk79HunO4) |

</div>

---

<div align="center">
Built for <strong>Build 2036</strong> · MIT Licensed (<a href="LICENSE">LICENSE</a>) · <a href="https://github.com/Souhrid-Dey/multi-agent-content-ideation-system">GitHub Repository</a>
</div>
