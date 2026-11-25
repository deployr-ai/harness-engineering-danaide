"""R5 — El sistema deberá atender la obtención de un ticket y el listado de tickets
como dos consultas distintas.

Se verifica desde afuera: cada consulta responde por su propia ruta y con su propia forma,
y ninguna depende de la otra.
"""

from uuid import uuid4

from fastapi.testclient import TestClient

from mesa_de_ayuda.app import create_app


def _client() -> TestClient:
    return TestClient(create_app())


def test_r5_obtener_ticket_es_consulta_separada_de_listar():
    client = _client()
    creado = client.post("/tickets", json={"titulo": "Monitor"}).json()

    obtener = client.get(f"/tickets/{creado['id']}")
    listar = client.get("/tickets")

    # Obtener devuelve un objeto; listar devuelve una colección. Son respuestas distintas.
    assert obtener.status_code == 200
    assert isinstance(obtener.json(), dict)
    assert listar.status_code == 200
    assert isinstance(listar.json(), list)


def test_r5_listar_no_reemplaza_obtener():
    client = _client()
    a = client.post("/tickets", json={"titulo": "Mouse"}).json()
    b = client.post("/tickets", json={"titulo": "Teclado"}).json()

    # Con varios tickets en el listado, obtener sigue resolviendo a uno solo.
    response = client.get(f"/tickets/{b['id']}")

    assert response.status_code == 200
    assert response.json()["id"] == b["id"]
    assert response.json()["id"] != a["id"]
    # Un ID que no existe sigue dando 404 aunque el listado tenga tickets.
    assert client.get(f"/tickets/{uuid4()}").status_code == 404
