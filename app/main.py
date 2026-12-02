"""Minimal FastAPI application and database readiness check for MDA-1."""

import os

import psycopg
from fastapi import FastAPI, HTTPException

app = FastAPI(title="Mesa de Ayuda")


@app.get("/health/live")
def liveness() -> dict[str, str]:
    """Report that the API process can handle requests."""
    return {"status": "ok"}


@app.get("/health/ready")
def readiness() -> dict[str, str]:
    """Report readiness only when the configured PostgreSQL database responds."""
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise HTTPException(
            status_code=503,
            detail={"code": "database_unavailable"},
        )

    try:
        with psycopg.connect(database_url, connect_timeout=2) as connection:
            connection.execute("SELECT 1")
    except psycopg.Error:
        raise HTTPException(
            status_code=503,
            detail={"code": "database_unavailable"},
        ) from None

    return {"status": "ready"}
