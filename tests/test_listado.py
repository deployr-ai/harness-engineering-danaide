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


def crear(api, headers, **cambios):
    respuesta = api.post("/tickets", json={**CUERPO, **cambios}, headers=headers)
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


def test_r8_los_filtros_se_cumplen_todos(cliente):
    headers = encabezado(cliente)
    coincide = crear(
        cliente,
        headers,
        **{"prioridad": "alta", "categoria": "software", "cliente": "Cliente Norte"},
    )
    crear(
        cliente,
        headers,
        **{"prioridad": "alta", "categoria": "hardware", "cliente": "Cliente Norte"},
    )
    crear(
        cliente,
        headers,
        **{"prioridad": "baja", "categoria": "software", "cliente": "Cliente Norte"},
    )
    respuesta = cliente.get(
        "/tickets",
        params={
            "prioridad": "alta",
            "categoria": "software",
            "cliente": "Cliente Norte",
        },
        headers=headers,
    )
    assert respuesta.status_code == 200
    assert respuesta.json() == [coincide]


def test_r8_sin_coincidencias_devuelve_lista_vacia(cliente):
    headers = encabezado(cliente)
    crear(cliente, headers)
    respuesta = cliente.get("/tickets", params={"prioridad": "baja"}, headers=headers)
    assert respuesta.status_code == 200
    assert respuesta.json() == []


def test_r9_prioridad_y_categoria_coinciden_exacto(cliente):
    headers = encabezado(cliente)
    ticket = crear(cliente, headers, prioridad="alta", categoria="software")
    por_prioridad = cliente.get("/tickets", params={"prioridad": "alta"}, headers=headers)
    por_categoria = cliente.get("/tickets", params={"categoria": "software"}, headers=headers)
    otra_prioridad = cliente.get("/tickets", params={"prioridad": "media"}, headers=headers)
    otra_categoria = cliente.get("/tickets", params={"categoria": "hardware"}, headers=headers)
    assert por_prioridad.status_code == 200
    assert por_categoria.status_code == 200
    assert ticket in por_prioridad.json()
    assert ticket in por_categoria.json()
    assert ticket not in otra_prioridad.json()
    assert ticket not in otra_categoria.json()


def test_r7_el_listado_sale_por_id_ascendente(cliente):
    headers = encabezado(cliente)
    primero = crear(cliente, headers)
    segundo = crear(cliente, headers, titulo="Sin acceso")

    respuesta = cliente.get("/tickets", headers=headers)
    assert respuesta.status_code == 200
    ids = [ticket["id"] for ticket in respuesta.json()]
    assert ids == sorted([primero["id"], segundo["id"]])
