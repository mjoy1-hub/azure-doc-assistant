FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:0.6.7 /uv /bin/uv

WORKDIR /app

# Dependencies change rarely, so they get their own cached layer.
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-cache

COPY main.py ./

# The pipeline passes the commit in, so /health can say what is running.
ARG GIT_SHA=local
ENV GIT_SHA=$GIT_SHA

RUN useradd --no-create-home appuser
USER appuser

EXPOSE 8000
CMD ["/app/.venv/bin/uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
