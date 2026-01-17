.PHONY: venv sync test lint format security

venv:
	uv venv

sync:
	uv sync --extra dev

test:
	uv run pytest

lint:
	uv run ruff check .

format:
	uv run black .

security:
	uv run bandit -r runtime
