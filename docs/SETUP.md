# Setup Guide

Complete step-by-step instructions to install, configure, and run the **Multi-Agent Content Ideation System** on your own machine or via Docker.

---

## 1. Prerequisites

- **Python 3.11+** (recommended: 3.11 or 3.12)
- **Git**
- **ffmpeg** (required by MoviePy for video/audio encoding)
  - Windows: `winget install ffmpeg`
  - macOS: `brew install ffmpeg`
  - Ubuntu/Debian: `sudo apt-get install ffmpeg`

---

## 2. Clone & Install

```bash
git clone https://github.com/Souhrid-Dey/multi-agent-content-ideation-system.git
cd multi-agent-content-ideation-system

# Windows (PowerShell)
.\scripts\setup.ps1

# Linux / macOS
bash scripts/setup.sh
```

The setup script creates a `.venv` virtual environment, installs dependencies from `requirements.txt`, installs `pre-commit` security hooks, and creates `.env` from `.env.example`.

---

## 3. Configure `.env` (4 Free Keys)

Open `.env` and fill in your credentials:

1. `GEMINI_API_KEY` — from [Google AI Studio](https://aistudio.google.com/app/apikey)
2. `TAVILY_API_KEY` — from [tavily.com](https://tavily.com)
3. `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` — see [TELEGRAM_BOT_SETUP.md](TELEGRAM_BOT_SETUP.md)
4. `GDRIVE_FOLDER_ID` — see [GOOGLE_DRIVE_SETUP.md](GOOGLE_DRIVE_SETUP.md)

See [API_KEYS.md](API_KEYS.md) for detailed instructions.

---

## 4. Run the System

### Option A: Daemon Mode (Recommended — Telegram Bot + Saturday Cron)

```bash
make run
# or
python -m src.main
```

Once running:
- The **APScheduler** triggers automatically every **Saturday at 8:00 AM** (configurable in `.env`).
- You can trigger it anytime from Telegram by sending `/run`.

### Option B: CLI Mode (Single Agent or Full Run)

```bash
# Run Agent 1 (Research) only
python -m src.main --agent research --no-notify

# Run Agent 2 (Content Creator) for idea #1
python -m src.main --agent content --idea 1 --no-notify

# Run Agent 3 (Video Generator)
python -m src.main --agent video --no-notify

# Run full pipeline end-to-end
python -m src.main --agent all --idea 1

# Check current pipeline state
python -m src.main --status
```

### Option C: Docker Compose

```bash
docker-compose up -d
docker-compose logs -f
```
