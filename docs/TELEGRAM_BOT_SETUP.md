# Telegram Bot Setup Guide

This guide walks you through creating your Telegram bot and linking it to the system.
**Time required: ~5 minutes.**

---

## Step 1: Create a Bot with BotFather

1. Open Telegram on your phone or desktop
2. Search for **@BotFather** (the official Telegram bot creation service — blue checkmark)
3. Start a chat and send: `/newbot`
4. BotFather will ask for:
   - **A name** for your bot (e.g., `My Content Ideation Bot`)
   - **A username** — must end in `bot` (e.g., `mycontentideation_bot`)
5. BotFather will reply with your **bot token**, which looks like:
   ```
   1234567890:ABCdefGHIjklMNOpqrSTUvwxYZ123456789
   ```
6. Copy this token — you'll need it in a moment

---

## Step 2: Save the Bot Token

Open your `.env` file and set:

```
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrSTUvwxYZ123456789
```

> [!CAUTION]
> Never share your bot token or commit it to version control. It gives full control over your bot.

---

## Step 3: Get Your Chat ID

1. Send **any message** to your new bot on Telegram (you must message it first)
2. Open this URL in your browser (replace `YOUR_TOKEN` with your actual token):
   ```
   https://api.telegram.org/botYOUR_TOKEN/getUpdates
   ```
3. Look for `"chat": {"id": XXXXXXXXX}` in the response
4. That number is your **Chat ID** (can be negative for group chats)

---

## Step 4: Save the Chat ID

In your `.env` file:

```
TELEGRAM_CHAT_ID=123456789
```

---

## Step 5: Verify It Works

```bash
python -c "
import asyncio
from telegram import Bot
from config.settings import settings

async def test():
    bot = Bot(settings.telegram_bot_token)
    await bot.send_message(settings.telegram_chat_id, '✅ Telegram connected successfully!')

asyncio.run(test())
"
```

If you receive a message in Telegram, you're all set!

---

## Available Bot Commands

Once the system is running, your bot responds to:

| Command | Action |
|---|---|
| `/run` | Trigger the full pipeline immediately |
| `/status` | Check current pipeline stage |
| `/research` | Run only Agent 1 (Research) |
| `/help` | Show available commands |

---

## Troubleshooting

| Issue | Solution |
|---|---|
| `Unauthorized` error | Check that the token in `.env` matches BotFather's token exactly |
| No `getUpdates` results | Make sure you sent a message to the bot first |
| Chat ID is negative | That's normal for group chats — use the negative number as-is |
| Bot doesn't respond | Ensure the system is running (`make run`) |
