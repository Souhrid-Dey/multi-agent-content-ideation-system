# 🤖 Multi-Agent Content Ideation System

<div align="center">

[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Build 2036](https://img.shields.io/badge/Hackathon-Build%202036-blueviolet)](https://github.com/Souhrid-Dey/multi-agent-content-ideation-system)
[![Powered by Gemini](https://img.shields.io/badge/Powered%20by-Google%20Gemini-4285F4?logo=google)](https://aistudio.google.com)
[![Telegram Bot](https://img.shields.io/badge/Notifications-Telegram-26A5E4?logo=telegram)](https://telegram.org)

**An autonomous three-agent pipeline that researches trending AI/data science content every week,
creates LinkedIn posts and Instagram reel scripts, and generates faceless videos — all delivered to your Telegram.**

[🚀 Quick Start](#-quick-start) · [📐 Architecture](#-architecture) · [🔑 API Keys](#-api-keys-needed) · [📖 Docs](docs/) · [🏆 Hackathon](#-build-2036-hackathon)

</div>

---

## 🎯 What This Does

Every **Saturday morning**, three AI agents work together:

| Agent | What it does | Output |
|---|---|---|
| 🔍 **Research Agent** | Searches 20+ industry sources, filters noise, scores viral potential | Weekly brief: Top 5 AI/DS ideas with scores |
| ✍️ **Content Creator** | Turns your chosen idea into ready-to-post content | LinkedIn post + Instagram reel script |
| 🎬 **Video Generator** | Converts the reel script into a faceless video | MP4 with voiceover, captions, music |

Everything is saved to your **Google Drive** and you get **Telegram notifications** at each step.

---

## ✨ Key Features

- 🔍 **Multi-source research** — Searches ArXiv, Reddit, Hacker News, tech blogs, research lab blogs, and more
- 🚫 **Smart filtering** — Auto-excludes funding news, minor updates, and duplicate stories
- 📊 **Virality scoring** — Each idea scored 0–100 on novelty, impact, visual potential, discussion factor, and timeliness
- 💬 **Telegram-first** — All notifications and idea selection happen in Telegram via inline buttons
- 🎥 **Faceless video** — 60-second vertical video (1080×1920) with voiceover, captions, and background music
- 📁 **Google Drive sync** — All outputs saved to `ContentIdeasAgent/WeeklyBrief/WeekXX_YYYY/`
- 💰 **100% Free** — Uses only free tiers: Gemini, Tavily (≈46 calls/month), Edge-TTS, MoviePy
- 🔒 **Secure** — Secrets never touch the codebase; pre-commit hooks block accidental leaks
- 🐳 **Docker-ready** — One-command setup with `docker-compose up`

---

## 🔑 API Keys Needed

You need exactly **4 free API keys**. Setup time: ~15 minutes.

| Key | Where to get it | Cost |
|---|---|---|
| `GEMINI_API_KEY` | [aistudio.google.com](https://aistudio.google.com/app/apikey) | Free (60 RPM) |
| `TAVILY_API_KEY` | [tavily.com](https://tavily.com) → Sign up → API Keys | Free (1000/month, we use ~46) |
| `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID` | [@BotFather](https://t.me/BotFather) on Telegram | Free |
| `GDRIVE_FOLDER_ID` | Your Google Drive folder URL | Free |

📖 **Detailed guides:** [docs/API_KEYS.md](docs/API_KEYS.md) · [docs/TELEGRAM_BOT_SETUP.md](docs/TELEGRAM_BOT_SETUP.md) · [docs/GOOGLE_DRIVE_SETUP.md](docs/GOOGLE_DRIVE_SETUP.md)

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- `ffmpeg` installed ([download](https://ffmpeg.org/download.html) or `winget install ffmpeg`)
- 4 free API keys (see above)

### 1. Clone & Setup

```bash
git clone https://github.com/Souhrid-Dey/multi-agent-content-ideation-system.git
cd multi-agent-content-ideation-system

# Windows
.\scripts\setup.ps1

# Linux / Mac
bash scripts/setup.sh
```

### 2. Configure API Keys

```bash
# Edit .env with your keys (created from .env.example by setup script)
notepad .env   # Windows
nano .env      # Linux/Mac
```

### 3. Run

```bash
# Start the full system (Telegram bot + Saturday scheduler)
make run

# Or run agents individually for testing:
make research   # Agent 1 only
make create     # Agent 2 only (after research)
make video      # Agent 3 only (after create)

# Or manual trigger:
python scripts/run_weekly.py
```

### 4. Use via Telegram

Send `/run` to your bot to trigger the pipeline anytime, or wait for the Saturday morning auto-run.

---

## 📐 Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  Agent 1:       │     │  Agent 2:       │     │  Agent 3:       │
│  Research       │────▶│  Content Creator│────▶│  Video Generator│
│                 │     │                 │     │                 │
│  Tavily + ArXiv │     │  Gemini LLM     │     │  Edge-TTS       │
│  Gemini scoring │     │  LinkedIn post  │     │  MoviePy video  │
│  Top 5 brief    │     │  Reel script    │     │  Captions       │
└────────┬────────┘     └────────┬────────┘     └────────┬────────┘
         │  📩 Telegram          │  📩 Telegram           │  📩 Telegram
         │  "Choose 1-5"         │  "Review drafts"       │  "Video ready"
         ▼                       ▼                        ▼
                    📁 Google Drive: ContentIdeasAgent/WeeklyBrief/WeekXX_YYYY/
```

**Sources searched each week:**
ArXiv · MIT Tech Review · DeepMind Blog · OpenAI Blog · Meta AI · Hugging Face · Towards Data Science · KDnuggets · Reddit (r/MachineLearning, r/datascience, r/LocalLLaMA) · Hacker News · VentureBeat · The Verge · Wired · Ars Technica · YouTube AI channels · Papers With Code · GitHub Trending · Anthropic · Mistral · and more

---

## 🗂️ Project Structure

```
multi-agent-content-ideation-system/
├── src/
│   ├── agents/          # Three agent implementations + base class
│   ├── tools/           # Search, scoring, TTS, video, Drive, Telegram tools
│   ├── prompts/         # LLM prompt templates
│   └── models/          # Pydantic data models
├── config/
│   ├── agent_rules.md   # Customize tone, style, scoring
│   ├── sources.yaml     # Search queries and source config
│   └── scoring_weights.yaml
├── docs/                # Setup guides and documentation
├── tests/               # Test suite (14 test cases)
├── memory/              # Persistent user and agent memory
├── logs/                # Development and agent run logs
└── state/               # Runtime state (gitignored)
```

---

## 🔒 Security

- **Zero secrets in code** — all credentials in `.env` (gitignored)
- **Pre-commit hooks** — `detect-secrets` scans every commit
- **Secret redaction** — logger automatically redacts API key patterns
- **Minimal permissions** — Drive: upload-only; Telegram: single chat
- **Input sanitization** — external content sanitized before LLM prompts
- **Non-root Docker** — runs as unprivileged user in container

---

## ⚙️ Configuration

Edit [`config/agent_rules.md`](config/agent_rules.md) to customize:
- LinkedIn post tone and structure
- Instagram reel style and pacing
- Topics to focus on or exclude
- Video visual style

Edit [`config/sources.yaml`](config/sources.yaml) to adjust:
- Tavily search queries
- Exclusion keyword filters
- Deduplication sensitivity

---

## 🧪 Testing

```bash
make test                 # Run all 14 test cases
make test-coverage        # Run with coverage report
```

> [!NOTE]
> Tests use mocked API responses — no real API calls or costs during testing.

📖 See [docs/TEST_CASES.md](docs/TEST_CASES.md) for all test cases with expected results.

---

## 🐳 Docker

```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f
```

> Ensure `.env` is configured before running Docker.

---

## 🏆 Build 2036 Hackathon

This project is a submission for **[Build 2036](https://github.com/Souhrid-Dey/multi-agent-content-ideation-system)** under the challenge:

> *"Develop autonomous multi-agent systems, vertical AI copilots, reasoning engines, and intelligent automation tools that transform decision-making across industries and public systems by 2036."*

**How this addresses the challenge:**
- ✅ **Autonomous** — runs weekly without human intervention until a decision point
- ✅ **Multi-agent** — three specialized agents with handoff and state sharing
- ✅ **Real-world impact** — saves 5–8 hours/week of content research and creation
- ✅ **Teachable** — `agent_rules.md` and `sources.yaml` let users customize behavior
- ✅ **Connectable** — agents share state; outputs feed into next agent automatically

📖 [Full submission details](docs/HACKATHON_SUBMISSION.md)

---

## 📖 Documentation

| Guide | Description |
|---|---|
| [SETUP.md](docs/SETUP.md) | Detailed setup instructions |
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | System design and data flow |
| [API_KEYS.md](docs/API_KEYS.md) | How to get each API key |
| [TELEGRAM_BOT_SETUP.md](docs/TELEGRAM_BOT_SETUP.md) | Full Telegram bot creation guide |
| [GOOGLE_DRIVE_SETUP.md](docs/GOOGLE_DRIVE_SETUP.md) | Google Drive folder setup |
| [TEST_CASES.md](docs/TEST_CASES.md) | Test documentation with results |
| [HACKATHON_SUBMISSION.md](docs/HACKATHON_SUBMISSION.md) | Hackathon submission answers |

---

## 🤝 Contributing

This project is open source under MIT license. Contributions welcome!

1. Fork the repo
2. Create a feature branch from `dev`
3. Make changes with tests
4. Open a PR to `dev` (never directly to `main`)

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">
Built with ❤️ for Build 2036 · Powered by Google Gemini · <a href="https://github.com/Souhrid-Dey/multi-agent-content-ideation-system">GitHub</a>
</div>
