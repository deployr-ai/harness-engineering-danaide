"""R1 — Cuando se solicita crear un ticket de soporte, el sistema deberá crear ese ticket.

Contrato provisorio D8 (pendiente de confirmación de Martín):
- `titulo` es obligatorio y no vacío.
- `descripcion` es opcional.
"""

from uuid import UUID

from fastapi.testclient import TestClient

from mesa_de_ayuda.app import create_app


def _client() -> TestClient:
    return TestClient(create_app())


def test_r1_crea_ticket_y_devuelve_201_con_id():
    client = _client()

    response = client.post(
        "/tickets",
        json={"titulo": "Impresora sin tinta", "descripcion": "Piso 2"},
    )

    assert response.status_code == 201
    body = response.json()
    assert UUID(body["id"])
    assert body["titulo"] == "Impresora sin tinta"
    assert body["descripcion"] == "Piso 2"


def test_r1_rechaza_creacion_sin_campos_obligatorios():
    client = _client()

    response = client.post("/tickets", json={"descripcion": "Sin título"})

    assert response.status_code == 422


def test_r1_rechaza_titulo_vacio():
    client = _client()

    response = client.post("/tickets", json={"titulo": ""})

    assert response.status_code == 422


def test_r1_rechazo_no_persiste_ticket():
    # Diferido desde T2: solo se comprueba con el listado de R3.
    client = _client()

    assert client.post("/tickets", json={"descripcion": "sin título"}).status_code == 422
    assert client.get("/tickets").json() == []
