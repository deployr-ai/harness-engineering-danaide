import os
from pathlib import Path
import subprocess
import sys

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.engine import Engine

from app.main import app
from app.models import Identity, Session


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SYNTHETIC_PASSWORDS = {
    "MDA_SEED_PASSWORD_CLIENT_10001": "synthetic-client-10001-password",
    "MDA_SEED_PASSWORD_CLIENT_10002": "synthetic-client-10002-password",
    "MDA_SEED_PASSWORD_SUPPORT": "synthetic-support-password",
    "MDA_SEED_PASSWORD_OPERATIONS": "synthetic-operations-password",
}


@pytest.fixture
def seeded_auth_engine(isolated_engine: Engine) -> Engine:
    seed_environment = os.environ.copy()
    seed_environment.update(SYNTHETIC_PASSWORDS)
    _run_seed(seed_environment)
    return isolated_engine


@pytest.fixture
def auth_context(seeded_auth_engine: Engine, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv("MDA_SESSION_TTL_SECONDS", raising=False)
    with TestClient(app) as client:
        yield client, seeded_auth_engine


def test_r1_login_authenticates_seeded_roles_and_binds_client(
    auth_context: tuple[TestClient, Engine],
) -> None:
    client, engine = auth_context
    accounts = (
        (
            "cliente-10001",
            SYNTHETIC_PASSWORDS["MDA_SEED_PASSWORD_CLIENT_10001"],
            "client",
            10001,
        ),
        (
            "cliente-10002",
            SYNTHETIC_PASSWORDS["MDA_SEED_PASSWORD_CLIENT_10002"],
            "client",
            10002,
        ),
        (
            "soporte-demo",
            SYNTHETIC_PASSWORDS["MDA_SEED_PASSWORD_SUPPORT"],
            "support",
            None,
        ),
        (
            "operaciones-demo",
            SYNTHETIC_PASSWORDS["MDA_SEED_PASSWORD_OPERATIONS"],
            "operations",
            None,
        ),
    )
    access_tokens: set[str] = set()

    for position, (username, password, expected_role, expected_client_id) in enumerate(
        accounts,
        start=1,
    ):
        response = client.post(
            "/auth/login",
            json={"username": username, "password": password},
        )

        assert response.status_code == 200
        payload = response.json()
        access_token = payload["access_token"]
        assert isinstance(access_token, str) and access_token
        assert access_token != password
        assert access_token not in access_tokens
        access_tokens.add(access_token)
        assert payload["token_type"] == "Bearer"
        assert payload["expires_in"] == 3600

        with engine.connect() as connection:
            session = connection.execute(
                select(
                    Session.token_hash,
                    Session.created_at,
                    Session.expires_at,
                    Identity.role,
                    Identity.client_id,
                )
                .join(Identity, Session.identity_id == Identity.id)
                .order_by(Session.id.desc())
                .limit(1)
            ).mappings().one()
            session_count = connection.scalar(
                select(func.count()).select_from(Session)
            )

        assert session_count == position
        assert session["role"] == expected_role
        assert session["client_id"] == expected_client_id
        assert session["token_hash"] != access_token
        assert len(session["token_hash"]) == 64
        assert session["created_at"].tzinfo is not None
        assert session["expires_at"].tzinfo is not None
        assert abs(
            (session["expires_at"] - session["created_at"]).total_seconds() - 3600
        ) <= 5

    assert len(access_tokens) == len(accounts)


def test_r2_unknown_username_and_wrong_password_return_identical_errors(
    auth_context: tuple[TestClient, Engine],
) -> None:
    client, engine = auth_context
    unknown_username = client.post(
        "/auth/login",
        json={"username": "no-existe", "password": "synthetic-invalid-password"},
    )
    wrong_password = client.post(
        "/auth/login",
        json={
            "username": "cliente-10001",
            "password": "synthetic-invalid-password",
        },
    )

    assert unknown_username.status_code == 401
    assert wrong_password.status_code == 401
    assert unknown_username.json() == wrong_password.json()
    with engine.connect() as connection:
        assert connection.scalar(select(func.count()).select_from(Session)) == 0


def test_login_validation_error_does_not_echo_password() -> None:
    password_marker = "SYNTHETIC_LOGIN_PASSWORD_MARKER_42"

    response = TestClient(app).post(
        "/auth/login",
        json={
            "username": "cliente-10001",
            "password": {"marker": password_marker},
        },
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "password"]
    assert password_marker not in response.text


def test_login_validation_does_not_echo_submitted_values() -> None:
    submitted_username = "synthetic-validation-marker"

    with TestClient(app) as client:
        response = client.post("/auth/login", json={"username": submitted_username})

    assert response.status_code == 422
    assert "password" in response.text
    assert submitted_username not in response.text, "Validation echoed submitted input"


@pytest.mark.parametrize("ttl", ["0", "not-a-number", "86400000000000"])
def test_startup_rejects_invalid_session_ttl(ttl: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MDA_SESSION_TTL_SECONDS", ttl)

    with pytest.raises(RuntimeError, match="MDA_SESSION_TTL_SECONDS"):
        with TestClient(app):
            pass


def test_login_uses_session_ttl_configured_at_startup(
    seeded_auth_engine: Engine, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("MDA_SESSION_TTL_SECONDS", "90")

    with TestClient(app) as client:
        monkeypatch.setenv("MDA_SESSION_TTL_SECONDS", "600")
        response = client.post(
            "/auth/login",
            json={
                "username": "cliente-10001",
                "password": SYNTHETIC_PASSWORDS["MDA_SEED_PASSWORD_CLIENT_10001"],
            },
        )

    assert response.status_code == 200
    assert response.json()["expires_in"] == 90
    with seeded_auth_engine.connect() as connection:
        created_at, expires_at = connection.execute(
            select(Session.created_at, Session.expires_at)
        ).one()
    assert abs((expires_at - created_at).total_seconds() - 90) <= 5


def _run_seed(environment: dict[str, str]) -> None:
    result = subprocess.run(
        [sys.executable, "-m", "app.seed"],
        cwd=PROJECT_ROOT,
        env=environment,
        capture_output=True,
        check=False,
        text=True,
    )
    assert result.returncode == 0, (
        f"Seed command exited {result.returncode}.\n"
        f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
    )
