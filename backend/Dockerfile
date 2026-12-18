# Room Booker API image (U5): used only by docker compose on the mob laptop and by CI.
# Local development stays `make backend` (no Docker for development).
FROM python:3.12-slim

# tzdata so TZ from .env (for example Europe/London) resolves to local office time (D9).
RUN apt-get update \
    && apt-get install -y --no-install-recommends tzdata \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY pyproject.toml ./
COPY roombooker/ ./roombooker/
COPY scripts/ ./scripts/

# Exact pins from pyproject.toml plus the postgres extra (psycopg) for DATABASE_URL.
RUN pip install --no-cache-dir '.[postgres]'

# Non-root (D4).
RUN useradd --create-home --uid 10001 app
USER app

EXPOSE 8000

# uvicorn's access log is off: the API writes its own one line per request (as in the Makefile).
CMD ["uvicorn", "roombooker.api:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
