# API Keys Guide

Quick reference for getting all required API keys.

---

## 1. Google Gemini API Key

**Used for:** LLM reasoning, content generation, scoring, embeddings
**Free tier:** 60 requests/min, 1500 requests/day
**Monthly usage:** ~40 calls

**Steps:**
1. Go to [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)
2. Sign in with your Google account
3. Click **Create API Key**
4. Copy the key (starts with `AIza...`)
5. Add to `.env`: `GEMINI_API_KEY=AIza...`

---

## 2. Tavily API Key

**Used for:** Web search across all sources
**Free tier:** 1000 calls/month (we use ~46/month)
**Monthly usage:** 4 queries × 4 weeks = 16 (+ ~30 buffer for testing)

**Steps:**
1. Go to [tavily.com](https://tavily.com)
2. Click **Get Started** → Sign up with GitHub or email
3. Go to your dashboard → **API Keys**
4. Copy the key (starts with `tvly-...`)
5. Add to `.env`: `TAVILY_API_KEY=tvly-...`

---

## 3. Telegram Bot Token + Chat ID

**Used for:** Notifications, idea selection, pipeline control
**Free tier:** Completely free, no limits

**Follow the full guide:** [docs/TELEGRAM_BOT_SETUP.md](TELEGRAM_BOT_SETUP.md)

**Quick version:**
1. Message [@BotFather](https://t.me/BotFather) → `/newbot`
2. Copy token → `TELEGRAM_BOT_TOKEN=...`
3. Message your bot, then visit `api.telegram.org/bot<TOKEN>/getUpdates`
4. Copy chat id → `TELEGRAM_CHAT_ID=...`

---

## 4. Google Drive Folder ID

**Used for:** Saving weekly outputs to your Drive
**Free tier:** 15GB free storage, Drive API free

**Follow the full guide:** [docs/GOOGLE_DRIVE_SETUP.md](GOOGLE_DRIVE_SETUP.md)

**Quick version:**
1. Create a folder in Drive named `ContentIdeasAgent/WeeklyBrief`
2. Copy the folder ID from the URL
3. Add to `.env`: `GDRIVE_FOLDER_ID=1ABC...`
4. Enable Drive API in Google Cloud Console
5. Create an **OAuth client ID (Desktop app)** and save as `credentials.json` in the project root

---

## Total Cost

| Key | Monthly Cost |
|---|---|
| Gemini API | **\$0** (free tier) |
| Tavily | **\$0** (free tier, using ~46/1000) |
| Telegram | **\$0** |
| Google Drive | **\$0** (free tier) |
| **Total** | **\$0/month** |
