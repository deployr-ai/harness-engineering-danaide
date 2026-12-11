import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.db import engine
from app.main import app
from app.modelos import Ticket
from app.semilla import cargar


@pytest.fixture
def cliente():
    with TestClient(app) as cliente_http:
        cargar()
        with Session(engine) as sesion:
            sesion.execute(delete(Ticket))
            sesion.commit()
        yield cliente_http
