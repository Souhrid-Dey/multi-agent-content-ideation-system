.PHONY: setup run test lint clean docker-build docker-run help

PYTHON := python
PIP := pip
VENV := .venv

help:
	@echo "Multi-Agent Content Ideation System — Available Commands:"
	@echo ""
	@echo "  make setup        Install dependencies and configure environment"
	@echo "  make run          Start the full pipeline (Telegram bot + scheduler)"
	@echo "  make research     Run Agent 1 (Research) only"
	@echo "  make create       Run Agent 2 (Content Creator) only"
	@echo "  make video        Run Agent 3 (Video Generator) only"
	@echo "  make test         Run all tests"
	@echo "  make lint         Run code quality checks"
	@echo "  make clean        Remove generated files and caches"
	@echo "  make docker-build Build Docker image"
	@echo "  make docker-run   Run with Docker Compose"
	@echo ""

setup:
	$(PYTHON) -m venv $(VENV)
	$(VENV)/Scripts/pip install --upgrade pip
	$(VENV)/Scripts/pip install -r requirements.txt
	$(VENV)/Scripts/pre-commit install
	@if not exist .env (copy .env.example .env && echo "Created .env — please fill in your API keys.")
	@echo "Setup complete. Edit .env with your API keys before running."

run:
	$(VENV)/Scripts/python -m src.main

research:
	$(VENV)/Scripts/python -m src.main --agent research

create:
	$(VENV)/Scripts/python -m src.main --agent content

video:
	$(VENV)/Scripts/python -m src.main --agent video

status:
	$(VENV)/Scripts/python -m src.main --status

test:
	$(VENV)/Scripts/pytest tests/ -v --tb=short

test-coverage:
	$(VENV)/Scripts/pytest tests/ --cov=src --cov-report=html -v

lint:
	$(VENV)/Scripts/ruff check src/ tests/
	$(VENV)/Scripts/black --check src/ tests/

format:
	$(VENV)/Scripts/black src/ tests/
	$(VENV)/Scripts/ruff check --fix src/ tests/

clean:
	if exist __pycache__ rmdir /s /q __pycache__
	if exist .pytest_cache rmdir /s /q .pytest_cache
	if exist htmlcov rmdir /s /q htmlcov
	if exist .coverage del .coverage

docker-build:
	docker build -t multi-agent-content-ideation-system .

docker-run:
	docker-compose up -d
