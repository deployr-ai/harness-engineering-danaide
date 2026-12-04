FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt ./requirements.txt
RUN python -m pip install --no-cache-dir --disable-pip-version-check \
    -r requirements.txt

COPY app ./app
COPY alembic.ini ./alembic.ini
COPY migrations ./migrations

FROM base AS runtime

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

FROM base AS test

COPY requirements-dev.txt ./requirements-dev.txt
COPY pytest.ini ./pytest.ini
RUN python -m pip install --no-cache-dir --disable-pip-version-check \
    -r requirements-dev.txt

COPY tests ./tests
COPY compose.yaml ./compose.yaml
CMD ["pytest", "-q", "tests"]
