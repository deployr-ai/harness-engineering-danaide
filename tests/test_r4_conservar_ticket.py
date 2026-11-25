"""R4 — Mientras un ticket de soporte esté creado, el sistema deberá conservarlo
de modo que una consulta que lo alcance pueda devolverlo.

Alcance de MDA-1 (D1): conservar durante la ejecución del proceso. No incluye reinicios.
"""

from fastapi.testclient import TestClient

from mesa_de_ayuda.app import create_app


def _client() -> TestClient:
    return TestClient(create_app())


def test_r4_ticket_creado_se_puede_consultar_despues():
    client = _client()
    creado = client.post("/tickets", json={"titulo": "Correo caído"}).json()

    # Consulta posterior, en otra request.
    response = client.get(f"/tickets/{creado['id']}")

    assert response.status_code == 200
    assert response.json() == creado


def test_r4_ticket_creado_aparece_en_listado():
    client = _client()
    creado = client.post("/tickets", json={"titulo": "VPN lenta"}).json()

    response = client.get("/tickets")

    assert response.status_code == 200
    assert creado["id"] in [ticket["id"] for ticket in response.json()]
