# Development Memory

Persistent context for development decisions and architectural choices.

---

## Project Identity
- **Name:** Multi-Agent Content Ideation System
- **Repo:** https://github.com/Souhrid-Dey/multi-agent-content-ideation-system
- **Owner:** Souhrid Dey (https://github.com/Souhrid-Dey)
- **Hackathon:** Build 2036 — Applied AI & Agentic Intelligence

## Core Stack (Locked)
| Component | Choice | Reason |
|---|---|---|
| LLM | Google Gemini API | Free tier, multimodal, hackathon alignment |
| Search | Tavily | Structured results, 1000 free/month |
| Notifications | Telegram Bot | Interactive inline buttons, free |
| Video | MoviePy + Edge-TTS | 100% free, offline, no extra APIs |
| Drive | Google Drive API v3 (shared folder link) | Simplest user setup |

## API Budget Tracking
- Tavily: 4 queries/week × 4 weeks = **16 calls/month** (target: <500)
- Gemini: ~10 LLM calls/week (scoring batch + content gen + hashtags)
- ArXiv: Unlimited (free Python package)

## Security Rules (Never Violate)
- All secrets in `.env` only
- `detect-secrets` runs on every commit
- Logger redacts any `*_KEY`, `*_TOKEN` values
- No external content inserted raw into LLM prompts
- `state/weeks/` and `logs/*.jsonl` are gitignored

## Architecture Decisions
- State machine persists to `state/current_week.json`
- Each week's output in `state/weeks/WeekXX_YYYY/`
- Agents are idempotent — safe to re-run any step
- Telegram inline buttons for human-in-the-loop decisions

---
