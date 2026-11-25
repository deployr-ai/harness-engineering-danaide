"""R2 — Cuando se solicita obtener un ticket de soporte, el sistema deberá devolver ese ticket.

D4: un ticket inexistente o con ID de formato inválido devuelve 404.
"""

from uuid import uuid4

from fastapi.testclient import TestClient

from mesa_de_ayuda.app import create_app


def _client() -> TestClient:
    return TestClient(create_app())


def test_r2_devuelve_ticket_existente():
    client = _client()
    creado = client.post(
        "/tickets",
        json={"titulo": "Teclado roto", "descripcion": "Tecla E"},
    ).json()

    response = client.get(f"/tickets/{creado['id']}")

    assert response.status_code == 200
    assert response.json() == creado


def test_r2_id_inexistente_devuelve_404():
    client = _client()
    creado = client.post("/tickets", json={"titulo": "Mouse"}).json()

    # Control positivo: el ID válido sí se resuelve, así el 404 no pasa por ausencia de ruta.
    assert client.get(f"/tickets/{creado['id']}").status_code == 200
    assert client.get(f"/tickets/{uuid4()}").status_code == 404


def test_r2_id_con_formato_invalido_devuelve_404():
    client = _client()
    creado = client.post("/tickets", json={"titulo": "Mouse"}).json()

    assert client.get(f"/tickets/{creado['id']}").status_code == 200
    assert client.get("/tickets/abc").status_code == 404
