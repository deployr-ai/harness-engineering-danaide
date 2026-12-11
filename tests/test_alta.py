CUERPO = {
    "titulo": "Corte de red",
    "cliente": "Cliente Sintetico",
    "descripcion": "Sin enlace",
    "prioridad": "alta",
    "categoria": "software",
}

PRIORIDADES = ("baja", "media", "alta", "urgente")
CATEGORIAS = ("acceso", "hardware", "software", "conectividad")


def encabezado(cliente):
    respuesta = cliente.post(
        "/sesion",
        json={"usuario": "agente", "contrasena": "agente-sintetico"},
    )
    assert respuesta.status_code == 200
    token = respuesta.json()["token"]
    return {"Authorization": f"Bearer {token}"}


def test_r1_un_agente_crea_un_ticket_abierto_en_nivel_1(cliente):
    respuesta = cliente.post("/tickets", json=CUERPO, headers=encabezado(cliente))
    assert respuesta.status_code == 201
    ticket = respuesta.json()
    assert set(ticket) == {
        "id",
        "titulo",
        "cliente",
        "descripcion",
        "prioridad",
        "categoria",
        "estado",
        "nivel",
    }
    assert ticket["titulo"] == CUERPO["titulo"]
    assert ticket["cliente"] == CUERPO["cliente"]
    assert ticket["descripcion"] == CUERPO["descripcion"]
    assert ticket["prioridad"] == CUERPO["prioridad"]
    assert ticket["categoria"] == CUERPO["categoria"]
    assert ticket["estado"] == "abierto"
    assert type(ticket["nivel"]) is int
    assert ticket["nivel"] == 1


def test_r1_acepta_cada_prioridad_y_cada_categoria(cliente):
    headers = encabezado(cliente)
    for prioridad in PRIORIDADES:
        respuesta = cliente.post(
            "/tickets",
            json={**CUERPO, "prioridad": prioridad},
            headers=headers,
        )
        assert respuesta.status_code == 201, prioridad
        assert respuesta.json()["prioridad"] == prioridad
    for categoria in CATEGORIAS:
        respuesta = cliente.post(
            "/tickets",
            json={**CUERPO, "categoria": categoria},
            headers=headers,
        )
        assert respuesta.status_code == 201, categoria
        assert respuesta.json()["categoria"] == categoria


def test_r1_el_identificador_es_entero_y_crece(cliente):
    headers = encabezado(cliente)
    primera = cliente.post("/tickets", json=CUERPO, headers=headers)
    segunda = cliente.post("/tickets", json=CUERPO, headers=headers)
    assert primera.status_code == 201
    assert segunda.status_code == 201
    primero = primera.json()["id"]
    segundo = segunda.json()["id"]
    assert type(primero) is int
    assert type(segundo) is int
    assert segundo > primero
