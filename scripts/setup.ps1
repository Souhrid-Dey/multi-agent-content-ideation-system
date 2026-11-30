# ============================================================
# Multi-Agent Content Ideation System — Windows Setup Script
# Run once after cloning the repo
# Usage: .\scripts\setup.ps1
# ============================================================

Write-Host "=== Multi-Agent Content Ideation System Setup ===" -ForegroundColor Cyan
Write-Host ""

# Check Python version
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Python not found. Please install Python 3.11+ from https://python.org" -ForegroundColor Red
    exit 1
}
Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green

# Check ffmpeg (required for video generation)
$ffmpegCheck = ffmpeg -version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "WARNING: ffmpeg not found. Required for video generation." -ForegroundColor Yellow
    Write-Host "  Install via: winget install ffmpeg" -ForegroundColor Yellow
    Write-Host "  Or download from: https://ffmpeg.org/download.html" -ForegroundColor Yellow
}
else {
    Write-Host "✓ ffmpeg found" -ForegroundColor Green
}

# Create virtual environment
Write-Host ""
Write-Host "Creating virtual environment..." -ForegroundColor Cyan
python -m venv .venv
if ($LASTEXITCODE -ne 0) { Write-Host "ERROR: Failed to create venv" -ForegroundColor Red; exit 1 }
Write-Host "✓ Virtual environment created" -ForegroundColor Green

# Install dependencies
Write-Host "Installing dependencies..." -ForegroundColor Cyan
.\.venv\Scripts\pip install --upgrade pip --quiet
.\.venv\Scripts\pip install -r requirements.txt --quiet
if ($LASTEXITCODE -ne 0) { Write-Host "ERROR: Failed to install dependencies" -ForegroundColor Red; exit 1 }
Write-Host "✓ Dependencies installed" -ForegroundColor Green

# Create .env if not exists
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host ""
    Write-Host "✓ Created .env from template" -ForegroundColor Green
    Write-Host ""
    Write-Host "ACTION REQUIRED: Open .env and fill in your API keys:" -ForegroundColor Yellow
    Write-Host "  1. GEMINI_API_KEY    → https://aistudio.google.com/app/apikey" -ForegroundColor White
    Write-Host "  2. TAVILY_API_KEY    → https://tavily.com" -ForegroundColor White
    Write-Host "  3. TELEGRAM_BOT_TOKEN & TELEGRAM_CHAT_ID → see docs/TELEGRAM_BOT_SETUP.md" -ForegroundColor White
    Write-Host "  4. GDRIVE_FOLDER_ID  → see docs/GOOGLE_DRIVE_SETUP.md" -ForegroundColor White
}
else {
    Write-Host "✓ .env already exists" -ForegroundColor Green
}

# Install pre-commit hooks
Write-Host ""
Write-Host "Installing pre-commit hooks (security)..." -ForegroundColor Cyan
.\.venv\Scripts\pre-commit install
Write-Host "✓ Pre-commit hooks installed" -ForegroundColor Green

Write-Host ""
Write-Host "=== Setup Complete ===" -ForegroundColor Green
Write-Host "Next: Fill in .env, then run: .\.venv\Scripts\python -m src.main" -ForegroundColor Cyan
