<div align="center">

<img src="assets/social_preview.png" alt="Multi-Agent Content Ideation System — Build 2036" width="100%" />

<br />
<br />

[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Build 2036](https://img.shields.io/badge/Hackathon-Build%202036-blueviolet)](https://github.com/Souhrid-Dey/multi-agent-content-ideation-system)
[![Powered by Gemini](https://img.shields.io/badge/Powered%20by-Google%20Gemini-4285F4?logo=google)](https://aistudio.google.com)
[![Telegram Bot](https://img.shields.io/badge/Notifications-Telegram-26A5E4?logo=telegram)](https://telegram.org)
[![Tests](https://img.shields.io/badge/Tests-13%20Passing%20(TC--01..14)-brightgreen)](docs/TEST_CASES.md)

**An autonomous three-agent pipeline that researches trending AI & data science content every week, drafts LinkedIn posts and Instagram reel scripts, and renders captioned faceless videos — all delivered via Telegram & Google Drive.**

[🚀 Quick Start](#-quick-start) · [📐 Architecture](#-architecture) · [🔑 API Keys](#-api-keys-needed) · [🧪 Tests](#-testing) · [📖 Docs](docs/) · [🏆 Hackathon](#-build-2036-hackathon)

</div>

---

## 🎯 What This Does

Every **Saturday morning** (or on demand via Telegram `/run`), three LangGraph agents collaborate in sequence:

| Agent | What it does | Output |
|---|---|---|
| 🔍 **Research Agent** | Searches 20+ industry sources, excludes funding/noise, deduplicates semantically, scores virality | Weekly brief: Top 5 AI/DS ideas (`brief.json` & `brief.md`) |
| ✍️ **Content Creator** | Turns your chosen idea into platform-native drafts respecting [`config/agent_rules.md`](config/agent_rules.md) | LinkedIn post + timed Reel script (`linkedin_draft.md`, `reel_script.md`) |
| 🎬 **Video Generator** | Converts the reel script into a 1080×1920 vertical video with voiceover, captions & music | `video.mp4`, `captions.srt`, `hashtags.txt` |

Everything is saved locally in `state/weeks/WeekXX_YYYY/`, synced to **Google Drive**, and delivered with interactive inline buttons in **Telegram**.

---

## ✨ Key Features

- 🔍 **Multi-source research** — Tavily (4 optimized queries = ~16 calls/month, strictly capped <500) + direct free ArXiv API (`cs.AI`, `cs.LG`, `cs.CL`, `stat.ML`)
- 🚫 **Smart filtering & semantic dedup** — Word-boundary exclusion filters + Gemini `text-embedding-004` cosine similarity clustering (`>= 0.85`)
- 📊 **5-dimension virality scoring** — Single-batch Gemini JSON scoring across Novelty, Practical Impact, Visual Potential, Discussion Factor, and Timeliness (`0–100`)
- 💬 **Telegram-first human-in-the-loop** — Inline buttons `[1]–[5]` for idea selection and `[✅ Approve & Generate Video]` / `[✏️ Redo Drafts]`
- 🎥 **Faceless vertical video** — 1080×1920 MP4 rendered via Pillow + MoviePy with Edge-TTS (`gTTS` fallback), burned-in captions, SRT subtitles, and optional royalty-free music
- 📁 **Google Drive sync** — OAuth 2.0 Desktop App (`credentials.json`) creates `WeekXX_YYYY/` subfolders and uploads deliverables (with automatic local-only fallback)
- 💰 **\$0/month** — Runs entirely on free tiers and open-source libraries
- 🔒 **Security hardened** — Pre-commit `detect-secrets` baseline, automatic token redaction in logs/errors, prompt sanitization, Drive query escaping, and non-root Docker

---

## 🔑 API Keys Needed

You need **4 free credentials** (~15 minutes one-time setup):

| Key / Credential | Where to get it | Cost |
|---|---|---|
| `GEMINI_API_KEY` | [aistudio.google.com](https://aistudio.google.com/app/apikey) | Free (60 RPM) |
| `TAVILY_API_KEY` | [tavily.com](https://tavily.com) → Sign up → API Keys | Free (1,000/mo, uses ~16–46) |
| `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID` | [@BotFather](https://t.me/BotFather) on Telegram | Free |
| `GDRIVE_FOLDER_ID` + `credentials.json` | Google Drive folder URL + OAuth Desktop Client ID | Free |

📖 **Step-by-step guides:** [API_KEYS.md](docs/API_KEYS.md) · [TELEGRAM_BOT_SETUP.md](docs/TELEGRAM_BOT_SETUP.md) · [GOOGLE_DRIVE_SETUP.md](docs/GOOGLE_DRIVE_SETUP.md)

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11 or 3.12 (recommended for prebuilt media wheels)
- `ffmpeg` (bundled automatically via `imageio-ffmpeg`, or install system-wide via `winget install ffmpeg` / `brew install ffmpeg`)

### 1. Clone & Setup

```bash
git clone https://github.com/Souhrid-Dey/multi-agent-content-ideation-system.git
cd multi-agent-content-ideation-system

# Windows
.\scripts\setup.ps1

# Linux / macOS
bash scripts/setup.sh
```

### 2. Configure `.env` & Drive

1. Fill in your 4 keys in `.env` (created from `.env.example`).
2. Place your OAuth Desktop `credentials.json` in the project root (see [GOOGLE_DRIVE_SETUP.md](docs/GOOGLE_DRIVE_SETUP.md)).

### 3. Run

```bash
# Start daemon (Telegram bot polling + Saturday 8:00 AM cron)
python -m src.main

# Or run individual agents via CLI:
python -m src.main --agent research --no-notify
python -m src.main --agent content --idea 1 --no-notify
python -m src.main --agent video --no-notify
python -m src.main --status
```

Send `/run` to your Telegram bot anytime to trigger the weekly pipeline on demand.

---

## 📐 Architecture

```
┌─────────────────────────┐     ┌─────────────────────────┐     ┌─────────────────────────┐
│  Agent 1: Research      │────▶│  Agent 2: Content       │────▶│  Agent 3: Video         │
│  • Tavily (4 queries)   │     │  • Reads agent_rules.md │     │  • Edge-TTS / gTTS      │
│  • ArXiv (free API)     │     │  • LinkedIn post draft  │     │  • Pillow + MoviePy MP4 │
│  • Dedup + Batch Score  │     │  • Timed Reel script    │     │  • SRT + Hashtags       │
└────────────┬────────────┘     └────────────┬────────────┘     └────────────┬────────────┘
             │  📩 Telegram [1..5]           │  📩 Telegram [Approve]        │  📩 Telegram [Link]
             ▼                               ▼                               ▼
                    📁 Local State & Google Drive: WeeklyBrief/WeekXX_YYYY/
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full state machine diagram and security architecture.

---

## 🧪 Testing & Code Quality

```bash
# Run all 13 tests covering TC-01..TC-14 (mocked APIs, zero cost)
pytest tests/ -v

# Lint & formatting checks
ruff check src/ tests/
black --check src/ tests/
```

📖 Full test matrix: [docs/TEST_CASES.md](docs/TEST_CASES.md)

---

## 🐳 Docker

```bash
docker-compose up -d
docker-compose logs -f
```

---

## 📖 Documentation

| Guide | Description |
|---|---|
| [SETUP.md](docs/SETUP.md) | Full local & Docker setup guide |
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | State machine, agent internals & security |
| [API_KEYS.md](docs/API_KEYS.md) | Free API key setup summary |
| [TELEGRAM_BOT_SETUP.md](docs/TELEGRAM_BOT_SETUP.md) | BotFather + Chat ID walkthrough |
| [GOOGLE_DRIVE_SETUP.md](docs/GOOGLE_DRIVE_SETUP.md) | OAuth 2.0 Desktop Drive setup |
| [TEST_CASES.md](docs/TEST_CASES.md) | All 14 test cases & coverage |
| [HACKATHON_SUBMISSION.md](docs/HACKATHON_SUBMISSION.md) | Build 2036 submission answers |

---

## 🏆 Build 2036 Hackathon

Built for **Build 2036 — Applied AI & Agentic Intelligence**.  
Licensed under [MIT](LICENSE) · [GitHub Repository](https://github.com/Souhrid-Dey/multi-agent-content-ideation-system)
