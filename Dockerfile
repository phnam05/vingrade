# Build: install the locked dependencies, without the development tools.
FROM python:3.12-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --locked --no-dev --no-install-project
COPY src ./src
RUN uv sync --locked --no-dev --no-editable

# Run: only Python and the installed app, as a user without special rights.
FROM python:3.12-slim
RUN useradd --create-home --uid 1000 vingrade
COPY --from=build /app/.venv /app/.venv
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
USER vingrade
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=20s \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"]
# Update the tables, then start. No access log: it would contain the secret part of password links.
CMD ["sh", "-c", "vingrade migrate && exec uvicorn vingrade.web.app:app --host 0.0.0.0 --port ${PORT:-8000} --no-access-log"]
