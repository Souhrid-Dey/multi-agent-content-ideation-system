#!/bin/bash
# ============================================================
# Multi-Agent Content Ideation System — Linux/Mac Setup Script
# Run once after cloning the repo
# Usage: bash scripts/setup.sh
# ============================================================

set -e

echo "=== Multi-Agent Content Ideation System Setup ==="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 not found. Please install Python 3.11+"
    exit 1
fi
echo "✓ Python found: $(python3 --version)"

# Check ffmpeg
if ! command -v ffmpeg &> /dev/null; then
    echo "WARNING: ffmpeg not found. Required for video generation."
    echo "  macOS:  brew install ffmpeg"
    echo "  Ubuntu: sudo apt-get install ffmpeg"
else
    echo "✓ ffmpeg found"
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv .venv
echo "✓ Virtual environment created"

# Install dependencies
echo "Installing dependencies..."
./.venv/bin/pip install --upgrade pip --quiet
./.venv/bin/pip install -r requirements.txt --quiet
echo "✓ Dependencies installed"

# Create .env if not exists
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo ""
    echo "✓ Created .env from template"
    echo ""
    echo "ACTION REQUIRED: Open .env and fill in your API keys:"
    echo "  1. GEMINI_API_KEY    → https://aistudio.google.com/app/apikey"
    echo "  2. TAVILY_API_KEY    → https://tavily.com"
    echo "  3. TELEGRAM_BOT_TOKEN & TELEGRAM_CHAT_ID → see docs/TELEGRAM_BOT_SETUP.md"
    echo "  4. GDRIVE_FOLDER_ID  → see docs/GOOGLE_DRIVE_SETUP.md"
else
    echo "✓ .env already exists"
fi

# Install pre-commit hooks
echo ""
echo "Installing pre-commit hooks (security)..."
./.venv/bin/pre-commit install
echo "✓ Pre-commit hooks installed"

echo ""
echo "=== Setup Complete ==="
echo "Next: Fill in .env, then run: python -m src.main"
