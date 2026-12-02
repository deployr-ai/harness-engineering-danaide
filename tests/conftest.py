import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.semilla import cargar


@pytest.fixture
def cliente():
    with TestClient(app) as cliente_http:
        cargar()
        yield cliente_http
