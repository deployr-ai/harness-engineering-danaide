"""R3 — Cuando se solicita listar los tickets de soporte, el sistema deberá devolver el listado de tickets de soporte.

D5: sin tickets, el listado es 200 con lista vacía.
D7: el orden es por fecha de creación ascendente.
"""

from fastapi.testclient import TestClient

from mesa_de_ayuda.app import create_app


def _client() -> TestClient:
    return TestClient(create_app())


def test_r3_lista_vacia_devuelve_200_con_lista_vacia():
    client = _client()

    response = client.get("/tickets")

    assert response.status_code == 200
    assert response.json() == []


def test_r3_lista_todos_los_tickets_creados():
    client = _client()
    a = client.post("/tickets", json={"titulo": "A"}).json()
    b = client.post("/tickets", json={"titulo": "B"}).json()

    response = client.get("/tickets")

    assert response.status_code == 200
    ids = {ticket["id"] for ticket in response.json()}
    assert ids == {a["id"], b["id"]}


def test_r3_lista_tickets_en_orden_de_creacion():
    client = _client()
    creados = [client.post("/tickets", json={"titulo": t}).json() for t in ("A", "B", "C")]

    response = client.get("/tickets")

    assert response.status_code == 200
    assert [ticket["id"] for ticket in response.json()] == [t["id"] for t in creados]
