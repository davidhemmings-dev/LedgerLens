FROM python:3.11-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /bin/uv

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

COPY pyproject.toml uv.lock .python-version README.md ./
RUN uv sync --frozen --no-dev --no-install-project


COPY src ./src
RUN uv sync --frozen --no-dev

FROM python:3.11-slim AS runtime

RUN addgroup --system app && adduser --system --ingroup app app

WORKDIR /app

COPY --from=builder --chown=app:app /app/.venv /app/.venv
COPY --from=builder --chown=app:app /app/src /app/src

ENV PATH="/app/.venv/bin:$PATH"

USER app

EXPOSE 8000

CMD ["sh", "-c", "exec uvicorn ledgerlens.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
