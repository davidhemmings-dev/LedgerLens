.PHONY: format check typecheck linter db

check:
	uv run ruff check --fix

format:
	uv run ruff format

typecheck:
	uv run mypy src tests

linter: check format typecheck

db: 
	docker compose up -d