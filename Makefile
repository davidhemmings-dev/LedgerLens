.PHONY: format check mypy linter

check:
	uv run ruff check --fix

format:
	uv run ruff format

typecheck:
	uv run mypy src tests

linter: check format typecheck