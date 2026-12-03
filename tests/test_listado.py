CUERPO = {
    "titulo": "Corte de red",
    "cliente": "Cliente Sintetico",
    "descripcion": "Sin enlace",
    "prioridad": "alta",
    "categoria": "software",
}


def encabezado(cliente):
    respuesta = cliente.post(
        "/sesion",
        json={"usuario": "agente", "contrasena": "agente-sintetico"},
    )
    assert respuesta.status_code == 200
    token = respuesta.json()["token"]
    return {"Authorization": f"Bearer {token}"}


def crear(cliente, headers, **cambios):
    respuesta = cliente.post("/tickets", json={**CUERPO, **cambios}, headers=headers)
    assert respuesta.status_code == 201
    return respuesta.json()


def test_r7_lista_todos_los_tickets(cliente):
    headers = encabezado(cliente)
    vacio = cliente.get("/tickets", headers=headers)
    assert vacio.status_code == 200
    assert vacio.json() == []

    primero = crear(cliente, headers)
    segundo = crear(cliente, headers, titulo="Sin acceso", categoria="acceso")

    respuesta = cliente.get("/tickets", headers=headers)
    assert respuesta.status_code == 200
    tickets = respuesta.json()
    assert type(tickets) is list
    assert len(tickets) == 2
    assert primero in tickets
    assert segundo in tickets


def test_r7_el_listado_sale_por_id_ascendente(cliente):
    headers = encabezado(cliente)
    primero = crear(cliente, headers)
    segundo = crear(cliente, headers, titulo="Sin acceso")

    respuesta = cliente.get("/tickets", headers=headers)
    assert respuesta.status_code == 200
    ids = [ticket["id"] for ticket in respuesta.json()]
    assert ids == sorted([primero["id"], segundo["id"]])
